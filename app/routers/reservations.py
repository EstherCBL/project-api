from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database import get_db
from app.models.reservation import Reservation
from app.models.room import Room
from app.models.user import User
from app.schemas.reservation import ReservationCreate, ReservationOut

router = APIRouter(prefix="/reservations", tags=["Reservations"])


@router.post("", response_model=ReservationOut, status_code=201)
def create_reservation(
    reservation_in: ReservationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # 1. Verifica se a sala existe
    room = db.get(Room, reservation_in.room_id)
    if not room:
        raise HTTPException(404, "Sala não encontrada.")

    # 2. Verifica se há conflito de horário na mesma sala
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
        raise HTTPException(409, "Já existe uma reserva para esta sala neste horário.")

    # 3. Cria e salva a reserva vinculada ao usuário autenticado
    reservation = Reservation(
        **reservation_in.model_dump(),
        user_id=current_user.id,
    )
    db.add(reservation)
    db.commit()
    db.refresh(reservation)
    return reservation