# secure-api-lab

Mini E-commerce API (Vulnerable Lab)

## Description

`secure-api-lab` is a small FastAPI-based example application that models users, products, and orders. It is intentionally written as a learning/lab project demonstrating common web API behaviors and several security weaknesses (documented below) so you can practice finding and fixing vulnerabilities.

The API implements simple authentication, product management (read-only for the lab), and basic ordering flows. A seeding script populates sample users (including an admin) and products so you can exercise the endpoints quickly.

## Tech stack

- Python (3.10+ recommended)
- FastAPI
- Uvicorn (ASGI server)
- SQLAlchemy (ORM)
- SQLite (local database file: `app.db`)
- passlib (bcrypt) and python-jose for password hashing and JWTs

## Notable endpoints

- `GET /health` — health check
- `POST /auth/register` — register a new user
- `POST /auth/login` — log in and receive an access token
- `POST /orders` — create an order (authenticated)
- `GET /orders` — list orders for the authenticated user
- `GET /orders/{order_id}` — fetch any order by id (vulnerable BOLA example)
- `GET /admin/users` — returns all users (intentionally missing role check)

See the source for request/response schemas in [app/schemas.py](app/schemas.py) and route implementations in [app/main.py](app/main.py).

## Security notes (important)

This repository is intentionally insecure for educational purposes. Issues you can explore:

- BOLA (Broken Object Level Authorization): `GET /orders/{order_id}` does not check ownership.
- Missing admin-role check on `GET /admin/users` which exposes all users.
- Weak defaults in `app/security.py`: hard-coded `SECRET_KEY`, long token lifetime, single token type.
- No migrations — the code calls `Base.metadata.create_all()` directly.

Do not use these defaults in production. Use secure secret management, short-lived tokens with refresh flows, proper role checks, and a migration tool (Alembic).

## File structure

- [app/main.py](app/main.py) — FastAPI app and route handlers
- [app/db.py](app/db.py) — SQLAlchemy engine, session, and Base
- [app/models.py](app/models.py) — ORM models: `User`, `Product`, `Order`, `OrderItem`
- [app/schemas.py](app/schemas.py) — Pydantic request/response schemas
- [app/security.py](app/security.py) — password hashing and JWT helpers (lab-safe defaults)
- [scripts/seeds.py](scripts/seeds.py) — seed script to create users, products, and orders

- `requirements.txt` — pinned Python package versions for the project
- `run.sh` — convenience script to create a venv, install deps, seed DB and run the app (Unix)
- `run.ps1` — PowerShell helper to create a venv, install deps, optionally seed DB, and run the app (Windows)
- `notebooks/walkthrough.ipynb` — example Jupyter walkthrough that demonstrates the BOLA and admin-list vulnerabilities

## Local setup (quick)

1. Create and activate a virtual environment (Windows PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

On WSL / Linux / macOS:

```bash
python -m venv .venv
source .venv/bin/activate
```

2. Install dependencies (if not using the helper scripts):

```bash
pip install -r requirements.txt
```

3. Seed the database (creates `app.db` in repo root):

```bash
python scripts/seeds.py
```

Helper scripts (optional)

- Unix / WSL / macOS: make `run.sh` executable and run it to create a venv, install dependencies, seed the DB and start the server:

```bash
chmod +x run.sh
./run.sh
```

- Windows PowerShell: run the helper (adds deps and starts the server). To seed the DB before running, pass the `-Seed` switch:

```powershell
.\run.ps1 -Seed
```

4. Run the app locally (development):

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

5. Open the interactive docs:

 - Swagger UI: `http://127.0.0.1:8000/docs`
 - ReDoc: `http://127.0.0.1:8000/redoc`

## Example seeded accounts

The seed script prints credentials after running. Default seeded users include:

- admin@shop.com / AdminPass123!
- alice@shop.com / Password123!
- bob@shop.com / Password123!

Use `/auth/login` to obtain a bearer token for authenticated requests.

## Development notes & suggestions

- Add a `requirements.txt` or `pyproject.toml` to lock dependencies.
- Replace the `SECRET_KEY` in `app/security.py` and consider loading it from env vars.
- Reduce `ACCESS_TOKEN_EXPIRE_DAYS` and implement refresh tokens.
- Add role checks (e.g., require `role == 'admin'`) where appropriate.
- Use Alembic for schema migrations instead of `create_all()`.

## Where to look in code

- Authentication and token helpers: [app/security.py](app/security.py)
- Route handlers and documented vulnerabilities: [app/main.py](app/main.py)
- Data models: [app/models.py](app/models.py)
- Seed data and example accounts: [scripts/seeds.py](scripts/seeds.py)

---

If you want, I can:

- add a `requirements.txt` with pinned versions,
- add a small `run.sh`/`run.ps1` wrapper, or
- create a short walkthrough notebook that exercises the vulnerable endpoints.

Tell me which of those you'd like next.
