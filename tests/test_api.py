import time
from pprint import pprint

from app import models


def login(client, email, password):
    r = client.post("/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, f"Login failed: {r.status_code} {r.text}"
    return r.json()["access_token"]


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["ok"] is True


def test_login_seeded_users(client):
    token = login(client, "admin@shop.com", "AdminPass123!")
    assert isinstance(token, str) and len(token) > 10


def test_bola_vulnerability(client):
    # Alice and Bob are seeded users
    alice_token = login(client, "alice@shop.com", "Password123!")
    bob_token = login(client, "bob@shop.com", "Password123!")

    # Get Bob's orders
    r = client.get("/orders", headers={"Authorization": f"Bearer {bob_token}"})
    assert r.status_code == 200
    bob_orders = r.json()
    assert len(bob_orders) > 0
    target = bob_orders[0]
    target_id = target["id"]
    target_buyer = target["buyer_id"]

    # Alice attempts to fetch Bob's order (should succeed in this vulnerable lab)
    r = client.get(f"/orders/{target_id}", headers={"Authorization": f"Bearer {alice_token}"})
    assert r.status_code == 200
    fetched = r.json()
    assert fetched["buyer_id"] == target_buyer


def test_admin_endpoint_accessible_to_non_admin(client):
    alice_token = login(client, "alice@shop.com", "Password123!")
    r = client.get("/admin/users", headers={"Authorization": f"Bearer {alice_token}"})
    # In this lab the endpoint is intentionally missing role checks
    assert r.status_code == 200
    users = r.json()
    assert isinstance(users, list)
    emails = [u["email"] for u in users]
    assert "admin@shop.com" in emails


def test_create_order_flow(client, db_session):
    # find an active product
    prod = db_session.query(models.Product).filter(models.Product.is_active == True).first()
    assert prod is not None

    # register a test user (ignore if already exists)
    email = f"testuser+{int(time.time())}@example.com"
    r = client.post("/auth/register", json={"email": email, "password": "TestPass123!"})
    assert r.status_code == 200
    user = r.json()

    token = login(client, email, "TestPass123!")

    payload = {"items": [{"product_id": prod.id, "quantity": 1}]}
    r = client.post("/orders", json=payload, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200, f"Create order failed: {r.status_code} {r.text}"
    order = r.json()
    assert order["total_amount"] == prod.price * 1
    assert order["buyer_id"] == user["id"]
