from datetime import datetime

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.database import get_db
from app.models.reservation import Reservation
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/token", auto_error=False)


def get_current_user(token: str | None = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    headers = {"WWW-Authenticate": "Bearer"}
    if not token:
        raise HTTPException(401, "Faça login para acessar esta rota.", headers=headers)

    try:
        user_id = int(decode_access_token(token)["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise HTTPException(401, "Token inválido ou expirado.", headers=headers)

    user = db.get(User, user_id)
    if not user:
        raise HTTPException(401, "Token inválido ou expirado.", headers=headers)
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "admin":
        raise HTTPException(403, "Acesso restrito a administradores.")
    return user


def reserva_do_dono_ou_admin(
    reservation_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Reservation:
    reservation = db.get(Reservation, reservation_id)
    if not reservation:
        raise HTTPException(404, "Reserva não encontrada.")
    if user.role == "admin":
        return reservation
    if reservation.user_id != user.id:
        raise HTTPException(403, "Só o dono da reserva ou um admin pode cancelá-la.")
    # depois que a reserva começa, o dono não cancela mais: só um admin
    if reservation.start <= datetime.now():
        raise HTTPException(403, "Só um admin pode cancelar uma reserva que já começou.")
    return reservation
