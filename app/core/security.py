import base64
from datetime import datetime, timezone, timedelta
from passlib.context import CryptContext
from cryptography.fernet import Fernet
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from authlib.integrations.starlette_client import OAuth
from app.core.config import config, FERNET_KEY, ACCESS_TOKEN_EXPIRE_MINUTES, SECRET_KEY, ALGORITHM

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/user/login")

pwd_context = CryptContext(
    schemes=["argon2"],
    deprecated="auto"
)

oauth = OAuth(config)

cipher_suite = Fernet(FERNET_KEY)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def hash_password(plain: str) -> str:
    return pwd_context.hash(plain)


def encrypt_token(token: str) -> str:
    encrypted = cipher_suite.encrypt(token.encode())
    return base64.b64encode(encrypted).decode()


def create_access_token(subject: str, expires_minutes: int | None = None) -> str:
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=expires_minutes or ACCESS_TOKEN_EXPIRE_MINUTES
    )
    to_encode = {"sub": subject, "exp": expire}
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> str | None:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload.get("sub")
    except JWTError:
        return None


def decrypt_token(token: str) -> str:
    """Decrypt a string from base64 format"""
    encrypted = base64.b64decode(token.encode())
    decrypted = cipher_suite.decrypt(encrypted)
    return decrypted.decode()
