from datetime import datetime, timedelta

from app.core.security import hash_password
from app.models.reservation import Reservation
from app.models.room import Room
from app.models.user import User

def _create_user(db, email: str, name: str = "Usuário", role: str = "user") -> User:
    user = User(name=name, email=email, password_hash=hash_password("123456"), role=role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def _create_room(db, name: str = "Sala A", capacity: int = 10, location: str = "Bloco 1") -> Room:
    room = Room(name=name, capacity=capacity, location=location)
    db.add(room)
    db.commit()
    db.refresh(room)
    return room

def _create_reservation(db, room_id: int, user_id: int, start: datetime, reason: str = "Reunião") -> Reservation:
    reservation = Reservation(
        room_id=room_id,
        user_id=user_id,
        start=start,
        end=start + timedelta(hours=1),
        reason=reason,
    )
    db.add(reservation)
    db.commit()
    db.refresh(reservation)
    return reservation

def test_list_my_reservations_requires_auth(client):
    r = client.get("/api/reservations/me")
    assert r.status_code == 401

def test_list_my_reservations_returns_only_own_reservations(client, Session, user_headers):
    start = datetime(2026, 12, 10, 10, 0)
    with Session() as db:
        user = db.query(User).filter_by(email="user@teste.com").first()
        other = _create_user(db, email="outro@teste.com", name="Outro")
        room = _create_room(db)

        _create_reservation(db, room.id, user.id, start, reason="Reunião 1")
        _create_reservation(db, room.id, other.id, start + timedelta(hours=2), reason="Reunião Outro")

    r = client.get("/api/reservations/me", headers=user_headers)
    assert r.status_code == 200
    body = r.json()
    assert body["total"] == 1
    assert len(body["items"]) == 1
    assert body["items"][0]["reason"] == "Reunião 1"

def test_cancel_reservation(client, Session, user_headers):
    start = datetime(2026, 12, 10, 14, 0)
    with Session() as db:
        user = db.query(User).filter_by(email="user@teste.com").first()
        room = _create_room(db, name="Sala B", capacity=8, location="Bloco 2")
        reservation = _create_reservation(db, room.id, user.id, start, reason="Daily")
        reservation_id = reservation.id

    r = client.delete(f"/api/reservations/{reservation_id}", headers=user_headers)
    assert r.status_code == 204

def test_cancel_nonexistent_reservation_returns_404(client, user_headers):
    r = client.delete("/api/reservations/9999", headers=user_headers)
    assert r.status_code == 404