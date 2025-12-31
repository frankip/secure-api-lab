from datetime import datetime, timedelta
from jose import jwt, JWTError
from passlib.context import CryptContext

# VULNERABLE CHOICES (for the lab):
# - long-lived access token
# - single token type, no refresh flow
SECRET_KEY = "CHANGE_ME_IN_REAL_LIFE"  # intentionally simple for lab
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_DAYS = 7  # intentionally too long

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return pwd_context.verify(password, password_hash)


def create_access_token(subject: str) -> str:
    expire = datetime.utcnow() + timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)
    to_encode = {"sub": subject, "exp": expire}
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> str:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        sub = payload.get("sub")
        if not sub:
            raise ValueError("Missing subject")
        return sub
    except (JWTError, ValueError) as e:
        raise ValueError("Invalid token") from e
