"""
JWT authentication and authorization.
"""
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import HTTPException, Security, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from config import settings


# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# HTTP Bearer token scheme
security = HTTPBearer()


class TokenData(BaseModel):
    """Token payload data."""
    user_id: str
    email: Optional[str] = None
    roles: list[str] = []


class User(BaseModel):
    """User model."""
    user_id: str
    email: str
    full_name: Optional[str] = None
    disabled: bool = False
    roles: list[str] = []


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify password against hash.

    Args:
        plain_password: Plain text password
        hashed_password: Hashed password

    Returns:
        True if password matches
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    Hash a password.

    Args:
        password: Plain text password

    Returns:
        Hashed password
    """
    return pwd_context.hash(password)


def create_access_token(
    data: dict,
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create JWT access token.

    Args:
        data: Data to encode in token
        expires_delta: Token expiration time

    Returns:
        JWT token string
    """
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.access_token_expire_minutes
        )

    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(
        to_encode,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm
    )

    return encoded_jwt


def decode_access_token(token: str) -> TokenData:
    """
    Decode and verify JWT token.

    Args:
        token: JWT token

    Returns:
        Token data

    Raises:
        HTTPException if token is invalid
    """
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm]
        )

        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=401,
                detail="Could not validate credentials"
            )

        return TokenData(
            user_id=user_id,
            email=payload.get("email"),
            roles=payload.get("roles", [])
        )

    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Could not validate credentials"
        )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Security(security)
) -> TokenData:
    """
    Dependency to get current authenticated user.

    Args:
        credentials: HTTP authorization credentials

    Returns:
        Current user token data
    """
    token = credentials.credentials
    return decode_access_token(token)


async def require_role(required_role: str):
    """
    Dependency factory to require specific role.

    Args:
        required_role: Required role name

    Returns:
        Dependency function
    """
    async def role_checker(
        token_data: TokenData = Depends(get_current_user)
    ) -> TokenData:
        if required_role not in token_data.roles:
            raise HTTPException(
                status_code=403,
                detail=f"Role '{required_role}' required"
            )
        return token_data

    return role_checker


class RateLimiter:
    """Simple rate limiter using Redis."""

    def __init__(self):
        """Initialize rate limiter."""
        from cache.redis_cache import redis_cache
        self.cache = redis_cache
        self.limit = settings.rate_limit_per_minute

    def check_rate_limit(self, user_id: str) -> bool:
        """
        Check if user is within rate limit.

        Args:
            user_id: User identifier

        Returns:
            True if within limit

        Raises:
            HTTPException if rate limit exceeded
        """
        key = f"rate_limit:{user_id}"
        current = self.cache.client.incr(key)

        if current == 1:
            # First request, set expiry
            self.cache.client.expire(key, 60)

        if current > self.limit:
            raise HTTPException(
                status_code=429,
                detail="Rate limit exceeded. Please try again later."
            )

        return True


# Global rate limiter instance
rate_limiter = RateLimiter()
