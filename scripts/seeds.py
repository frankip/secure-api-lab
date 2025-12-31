from sqlalchemy.orm import Session
from app.db import SessionLocal, Base, engine
from app import models
from app.security import hash_password

Base.metadata.create_all(bind=engine)

PRODUCTS = [
    ("Wireless Mouse", "Ergonomic wireless mouse", 150000, 50),
    ("Mechanical Keyboard", "Blue switches mechanical keyboard", 850000, 25),
    ("USB-C Hub", "7-in-1 USB-C hub", 320000, 40),
    ("Laptop Stand", "Adjustable aluminum stand", 250000, 30),
    ("External SSD 1TB", "Fast portable SSD", 1450000, 15),
    ("Noise Cancelling Headphones", "Over-ear ANC headphones", 2900000, 10),
    ("Webcam 1080p", "Full HD webcam", 700000, 20),
    ("Router", "Dual-band Wi-Fi router", 410000, 18),
]


def get_or_create_user(db: Session, email: str, password: str, role: str):
    u = db.query(models.User).filter(models.User.email == email).first()
    if u:
        return u
    u = models.User(email=email, password_hash=hash_password(password), role=role)
    db.add(u)
    db.commit()
    db.refresh(u)
    return u


def seed():
    db = SessionLocal()

    admin = get_or_create_user(db, "admin@shop.com", "AdminPass123!", "admin")
    alice = get_or_create_user(db, "alice@shop.com", "Password123!", "user")
    bob = get_or_create_user(db, "bob@shop.com", "Password123!", "user")

    # Products
    existing = db.query(models.Product).count()
    if existing == 0:
        for name, desc, price, stock in PRODUCTS:
            db.add(models.Product(name=name, description=desc, price=price, stock=stock, is_active=True))
        db.commit()

    products = db.query(models.Product).all()
    p = {prod.name: prod for prod in products}

    # Helper to create orders quickly
    def create_order(buyer_id: int, items: list[tuple[models.Product, int]]):
        order = models.Order(buyer_id=buyer_id, status="pending", total_amount=0)
        db.add(order)
        db.flush()

        total = 0
        for prod, qty in items:
            unit_price = prod.price
            line_total = unit_price * qty
            total += line_total
            prod.stock -= qty

            db.add(models.OrderItem(
                order_id=order.id,
                product_id=prod.id,
                quantity=qty,
                unit_price=unit_price,
                line_total=line_total
            ))
        order.total_amount = total
        db.commit()
        return order.id

    # Only seed orders if none exist
    if db.query(models.Order).count() == 0:
        # Alice orders
        create_order(alice.id, [(p["Wireless Mouse"], 2), (p["USB-C Hub"], 1)])
        create_order(alice.id, [(p["External SSD 1TB"], 1), (p["Laptop Stand"], 1)])

        # Bob orders
        create_order(bob.id, [(p["Mechanical Keyboard"], 1), (p["Webcam 1080p"], 1)])
        create_order(bob.id, [(p["Router"], 1), (p["Wireless Mouse"], 1)])

    print("Seed complete:")
    print(" admin@shop.com / AdminPass123!")
    print(" alice@shop.com / Password123!")
    print(" bob@shop.com   / Password123!")

    db.close()


if __name__ == "__main__":
    seed()
