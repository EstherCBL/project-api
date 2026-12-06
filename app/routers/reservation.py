from fastapi import APIRouter, HTTPException
from sqlalchemy.orm import Session

from app.models.reservation import Reservation

router = APIRouter(prefix="/reservations", tags=["Reservations"])

def buscar_reserva(db: Session, reservation_id: int) -> Reservation:
    reservation = db.get(Reservation, reservation_id)
    if not reservation:
        raise HTTPException(404, "Reserva não encontrada.")
    return reservation