from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database import get_db
from app.models.reservation import Reservation
from app.models.user import User
from app.schemas.reservation import ReservationPage

router = APIRouter(prefix="/reservations", tags=["Reservations"])

def buscar_reserva(db: Session, reservation_id: int) -> Reservation:
    reservation = db.get(Reservation, reservation_id)
    if not reservation:
        raise HTTPException(404, "Reserva não encontrada.")
    return reservation

@router.get("/me", response_model=ReservationPage)
def list_my_reservations(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Reservation).filter(Reservation.user_id == current_user.id)
    total = query.count()
    items = query.order_by(Reservation.start.asc()).offset((page - 1) * size).limit(size).all()
    return {"items": items, "total": total, "page": page, "size": size}

    @router.delete("/{reservation_id}", status_code=204)
def cancel_reservation(
    reservation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reservation = buscar_reserva(db, reservation_id)
    db.delete(reservation)
    db.commit()