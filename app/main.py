from typing import List
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from .db import Base, engine, get_db
from . import models, schemas
from .security import hash_password, verify_password, create_access_token, decode_token

app = FastAPI(title="Mini E-commerce API (Vulnerable Lab)")

# Create tables (fine for lab; in production use migrations)
Base.metadata.create_all(bind=engine)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)) -> models.User:
    try:
        email = decode_token(token)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    user = db.query(models.User).filter(models.User.email == email).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user


@app.get("/health")
def health():
    return {"ok": True}


# ---------- AUTH (VULNERABLE) ----------

@app.post("/auth/register", response_model=schemas.UserOut)
def register(payload: schemas.RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = models.User(
        email=payload.email,
        password_hash=hash_password(payload.password),
        role="user",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/auth/login", response_model=schemas.TokenResponse)
def login(payload: schemas.LoginRequest, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == payload.email).first()
    # Intentionally leaky-ish behavior for the lab (still generic message though)
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token(subject=user.email)
    return schemas.TokenResponse(access_token=token)


# ---------- ORDERS (BOLA VULNERABILITY) ----------

@app.post("/orders", response_model=schemas.OrderOut)
def create_order(
    payload: schemas.OrderCreateRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    # Simple stock & pricing computation
    order = models.Order(buyer_id=current_user.id, status="pending", total_amount=0)
    db.add(order)
    db.flush()  # get order.id

    total = 0
    out_items = []

    for item in payload.items:
        product = db.query(models.Product).filter(models.Product.id == item.product_id).first()
        if not product or not product.is_active:
            raise HTTPException(status_code=400, detail=f"Invalid product_id: {item.product_id}")
        if product.stock < item.quantity:
            raise HTTPException(status_code=400, detail=f"Insufficient stock for product_id: {item.product_id}")

        unit_price = product.price
        line_total = unit_price * item.quantity
        total += line_total

        # reduce stock (simplified)
        product.stock -= item.quantity

        oi = models.OrderItem(
            order_id=order.id,
            product_id=product.id,
            quantity=item.quantity,
            unit_price=unit_price,
            line_total=line_total,
        )
        db.add(oi)
        out_items.append(oi)

    order.total_amount = total
    db.commit()
    db.refresh(order)

    # attach items (they’re already in relationship after refresh in most cases; keeping simple)
    order.items = db.query(models.OrderItem).filter(models.OrderItem.order_id == order.id).all()
    return order


@app.get("/orders", response_model=List[schemas.OrderOut])
def list_my_orders(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    # This one is NOT vulnerable (shows only your orders)
    orders = db.query(models.Order).filter(models.Order.buyer_id == current_user.id).all()
    for o in orders:
        o.items = db.query(models.OrderItem).filter(models.OrderItem.order_id == o.id).all()
    return orders


@app.get("/orders/{order_id}", response_model=schemas.OrderOut)
def get_order_by_id(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """
    BOLA VULNERABILITY:
    Any authenticated user can read any order if they know/guess the ID.
    (No check that order.buyer_id == current_user.id)
    """
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    order.items = db.query(models.OrderItem).filter(models.OrderItem.order_id == order.id).all()
    return order


# Optional extra vuln you mentioned earlier:
@app.get("/admin/users", response_model=List[schemas.UserOut])
def list_users_vulnerable(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """
    VULNERABILITY: Missing admin role check.
    """
    return db.query(models.User).all()
