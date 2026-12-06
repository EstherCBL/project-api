from datetime import datetime, timedelta

from app.core.security import hash_password
from app.models.reservation import Reservation
from app.models.room import Room
from app.models.user import User

def test_list_my_reservations_requires_auth(client):
    r = client.get("/api/reservations/me")
    assert r.status_code == 401

def test_list_my_reservations_returns_only_own_reservations(client, Session, user_headers):
    now = datetime(2026, 12, 10, 10, 0)
    with Session() as db:
        user = db.query(User).filter_by(email="user@teste.com").first()
        other = User(name="Outro", email="outro@teste.com", password_hash=hash_password("123456"), role="user")
        room = Room(name="Sala A", capacity=10, location="Bloco 1")
        db.add_all([other, room])
        db.commit()
        db.refresh(other)
        db.refresh(room)

        db.add_all([
            Reservation(room_id=room.id, user_id=user.id, start=now, end=now + timedelta(hours=1), reason="Reunião 1"),
            Reservation(room_id=room.id, user_id=other.id, start=now + timedelta(hours=2), end=now + timedelta(hours=3), reason="Reunião Outro"),
        ])
        db.commit()

    r = client.get("/api/reservations/me", headers=user_headers)
    assert r.status_code == 200
    body = r.json()
    assert body["total"] == 1
    assert len(body["items"]) == 1
    assert body["items"][0]["reason"] == "Reunião 1"