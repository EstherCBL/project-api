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
    start = datetime.now() + timedelta(days=1)
    with Session() as db:
        user = db.query(User).filter_by(email="user@teste.com").first()
        room = _create_room(db, name="Sala B", capacity=8, location="Bloco 2")
        reservation = _create_reservation(db, room.id, user.id, start, reason="Daily")
        reservation_id = reservation.id

    r = client.delete(f"/api/reservations/{reservation_id}", headers=user_headers)
    assert r.status_code == 204

def test_cancel_reservation_requires_auth(client):
    r = client.delete("/api/reservations/1")
    assert r.status_code == 401

def test_cancel_nonexistent_reservation_returns_404(client, user_headers):
    r = client.delete("/api/reservations/9999", headers=user_headers)
    assert r.status_code == 404


def test_cancel_reservation_of_other_user_returns_403(client, Session, user_headers):
    with Session() as db:
        other = _create_user(db, email="outro@teste.com", name="Outro")
        room = _create_room(db)
        reservation_id = _create_reservation(db, room.id, other.id, datetime.now() + timedelta(days=1)).id

    r = client.delete(f"/api/reservations/{reservation_id}", headers=user_headers)
    assert r.status_code == 403

    # a reserva continua lá
    with Session() as db:
        assert db.get(Reservation, reservation_id) is not None


def test_user_cannot_cancel_reservation_already_started(client, Session, user_headers):
    with Session() as db:
        user = db.query(User).filter_by(email="user@teste.com").first()
        room = _create_room(db)
        reservation_id = _create_reservation(db, room.id, user.id, datetime.now() - timedelta(minutes=30)).id

    r = client.delete(f"/api/reservations/{reservation_id}", headers=user_headers)
    assert r.status_code == 403
    assert r.json()["message"] == "Só um admin pode cancelar uma reserva que já começou."


def test_user_cannot_cancel_past_reservation(client, Session, user_headers):
    with Session() as db:
        user = db.query(User).filter_by(email="user@teste.com").first()
        room = _create_room(db)
        reservation_id = _create_reservation(db, room.id, user.id, datetime.now() - timedelta(days=1)).id

    r = client.delete(f"/api/reservations/{reservation_id}", headers=user_headers)
    assert r.status_code == 403


def test_admin_cancels_reservation_already_started(client, Session, admin_headers):
    with Session() as db:
        other = _create_user(db, email="outro@teste.com", name="Outro")
        room = _create_room(db)
        reservation_id = _create_reservation(db, room.id, other.id, datetime.now() - timedelta(minutes=30)).id

    r = client.delete(f"/api/reservations/{reservation_id}", headers=admin_headers)
    assert r.status_code == 204


def test_admin_cancels_reservation_of_other_user(client, Session, admin_headers):
    with Session() as db:
        other = _create_user(db, email="outro@teste.com", name="Outro")
        room = _create_room(db)
        reservation_id = _create_reservation(db, room.id, other.id, datetime(2026, 12, 10, 9, 0)).id

    r = client.delete(f"/api/reservations/{reservation_id}", headers=admin_headers)
    assert r.status_code == 204


AMANHA = (datetime.now() + timedelta(days=1)).replace(hour=10, minute=0, second=0, microsecond=0)


def _nova_reserva(room_id, start, horas=1):
    return {"room_id": room_id, "start": start.isoformat(), "end": (start + timedelta(hours=horas)).isoformat(), "reason": "Aula"}


def test_create_reservation(client, Session, user_headers):
    with Session() as db:
        room_id = _create_room(db).id

    r = client.post("/api/reservations", json=_nova_reserva(room_id, AMANHA), headers=user_headers)
    assert r.status_code == 201
    assert r.json()["room_id"] == room_id


def test_create_conflicting_reservation_returns_409(client, Session, user_headers):
    with Session() as db:
        room_id = _create_room(db).id

    client.post("/api/reservations", json=_nova_reserva(room_id, AMANHA, horas=2), headers=user_headers)
    r = client.post("/api/reservations", json=_nova_reserva(room_id, AMANHA + timedelta(hours=1)), headers=user_headers)
    assert r.status_code == 409

    # começar exatamente quando a outra termina não é conflito
    r = client.post("/api/reservations", json=_nova_reserva(room_id, AMANHA + timedelta(hours=2)), headers=user_headers)
    assert r.status_code == 201


def test_create_reservation_end_before_start_returns_422(client, Session, user_headers):
    with Session() as db:
        room_id = _create_room(db).id

    r = client.post("/api/reservations", json=_nova_reserva(room_id, AMANHA, horas=-1), headers=user_headers)
    assert r.status_code == 422
    assert r.json()["status"] == 422


def test_create_reservation_in_the_past_returns_422(client, Session, user_headers):
    with Session() as db:
        room_id = _create_room(db).id

    r = client.post("/api/reservations", json=_nova_reserva(room_id, datetime.now() - timedelta(days=1)), headers=user_headers)
    assert r.status_code == 422


def test_create_reservation_for_missing_room_returns_404(client, user_headers):
    r = client.post("/api/reservations", json=_nova_reserva(999, AMANHA), headers=user_headers)
    assert r.status_code == 404