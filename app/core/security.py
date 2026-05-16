import bcrypt
from datetime import datetime, timedelta, timezone
from typing import Any, Optional
from jose import JWTError, jwt

from app.core.config import settings


def hash_password(password: str) -> str:
	salt = bcrypt.gensalt(rounds=12)
	hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
	return hashed.decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
	return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def create_access_token(*, subject: str, expires_minutes: Optional[int] = None) -> str:
	if expires_minutes is None:
		expires_minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES

	now = datetime.now(timezone.utc)
	expire = now + timedelta(minutes=expires_minutes)

	to_encode: dict[str, Any] = {
		"sub": subject,
		"iat": int(now.timestamp()),
		"exp": int(expire.timestamp()),
	}

	return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str) -> dict[str, Any]:
	try:
		payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
		return payload
	except JWTError as exc:
		raise ValueError("Invalid token") from exc