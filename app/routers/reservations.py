from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, reserva_do_dono_ou_admin
from app.database import get_db
from app.models.reservation import Reservation
from app.models.room import Room
from app.models.user import User
from app.schemas.reservation import ReservationCreate, ReservationOut, ReservationPage

router = APIRouter(prefix="/reservations", tags=["Reservations"])


@router.post("", response_model=ReservationOut, status_code=201)
def create_reservation(
    reservation_in: ReservationCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if not db.get(Room, reservation_in.room_id):
        raise HTTPException(404, "Sala não encontrada.")

    # dois horários se sobrepõem quando um começa antes do outro terminar, nos dois sentidos
    conflito = (
        db.query(Reservation)
        .filter(
            Reservation.room_id == reservation_in.room_id,
            Reservation.start < reservation_in.end,
            Reservation.end > reservation_in.start,
        )
        .first()
    )
    if conflito:
        raise HTTPException(409, "A sala já está reservada nesse horário.")

    reservation = Reservation(**reservation_in.model_dump(), user_id=user.id)
    db.add(reservation)
    db.commit()
    db.refresh(reservation)
    return reservation


@router.get("/me", response_model=ReservationPage)
def list_my_reservations(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = db.query(Reservation).filter(Reservation.user_id == user.id)
    total = query.count()
    items = query.order_by(Reservation.start).offset((page - 1) * size).limit(size).all()
    return {"items": items, "total": total, "page": page, "size": size}


@router.delete("/{reservation_id}", status_code=204)
def cancel_reservation(
    reservation: Reservation = Depends(reserva_do_dono_ou_admin),
    db: Session = Depends(get_db),
):
    db.delete(reservation)
    db.commit()
