SALA = {"name": "Lab 1", "capacity": 30, "location": "Bloco A"}


def criar_sala(client, headers, **dados):
    r = client.post("/api/rooms", json={**SALA, **dados}, headers=headers)
    assert r.status_code == 201
    return r.json()


def test_criar_sala(client, admin_headers):
    r = client.post("/api/rooms", json=SALA, headers=admin_headers)
    assert r.status_code == 201
    body = r.json()
    assert body["id"] > 0
    assert body["name"] == "Lab 1"
    assert body["capacity"] == 30
    assert body["location"] == "Bloco A"


def test_criar_sala_sem_token(client):
    r = client.post("/api/rooms", json=SALA)
    assert r.status_code == 401


def test_listar_salas(client, admin_headers):
    criar_sala(client, admin_headers)
    criar_sala(client, admin_headers, name="Sala 201")
    r = client.get("/api/rooms")
    assert r.status_code == 200
    body = r.json()
    assert len(body["items"]) == 2
    assert body["total"] == 2
    assert body["page"] == 1


def test_buscar_sala_por_id(client, admin_headers):
    sala = criar_sala(client, admin_headers)
    r = client.get(f"/api/rooms/{sala['id']}")
    assert r.status_code == 200
    assert r.json() == sala


def test_buscar_sala_inexistente(client):
    r = client.get("/api/rooms/999")
    assert r.status_code == 404
    assert r.json() == {"status": 404, "message": "Sala não encontrada."}


def test_editar_capacidade(client, admin_headers):
    sala = criar_sala(client, admin_headers)
    r = client.put(f"/api/rooms/{sala['id']}", json={**SALA, "capacity": 50}, headers=admin_headers)
    assert r.status_code == 200
    assert r.json()["capacity"] == 50


def test_apagar_sala(client, admin_headers):
    sala = criar_sala(client, admin_headers)
    r = client.delete(f"/api/rooms/{sala['id']}", headers=admin_headers)
    assert r.status_code == 204
    r = client.get("/api/rooms")
    ids = [s["id"] for s in r.json()["items"]]
    assert sala["id"] not in ids


def test_editar_sala_inexistente(client, admin_headers):
    r = client.put("/api/rooms/999", json=SALA, headers=admin_headers)
    assert r.status_code == 404
    assert r.json() == {"status": 404, "message": "Sala não encontrada."}


def test_apagar_sala_inexistente(client, admin_headers):
    r = client.delete("/api/rooms/999", headers=admin_headers)
    assert r.status_code == 404
    assert r.json() == {"status": 404, "message": "Sala não encontrada."}


def test_capacidade_zero(client, admin_headers):
    r = client.post("/api/rooms", json={**SALA, "capacity": 0}, headers=admin_headers)
    assert r.status_code == 422
    fields = [e["field"] for e in r.json()["errors"]]
    assert "capacity" in fields
