"""
Auth API — login and current user.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.schemas.auth import TokenResponse, UserOut, UserCreate
from app.core.security import verify_password, hash_password, create_access_token
from app.core.dependencies import get_current_user, require_role
from app.core.enums import UserRole

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
):
    """Authenticate user and return JWT token."""
    # Be permissive about accidental surrounding whitespace in the username
    username = form_data.username.strip() if form_data.username else form_data.username

    result = await db.execute(
        select(User).where(User.username == username)
    )
    user = result.scalar_one_or_none()

    print(f"[AUTH] Login attempt for username: '{form_data.username}' (trimmed: '{username}')")
    is_verified = False
    if user:
        is_verified = verify_password(form_data.password, user.password_hash)
        print(f"[AUTH] User found. Password verification result: {is_verified}")
    else:
        print("[AUTH] User not found")

    if not user or not is_verified:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token(
        data={"sub": str(user.id), "role": user.role, "depot_id": user.depot_id}
    )
    return TokenResponse(access_token=token)


@router.get("/me", response_model=UserOut)
async def get_me(current_user: User = Depends(get_current_user)):
    """Return the currently authenticated user."""
    return current_user
