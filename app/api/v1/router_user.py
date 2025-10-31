from datetime import datetime

from fastapi import Depends, HTTPException, APIRouter
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from app.api.deps.auth import get_current_user
from app.core.security import hash_password, verify_password, create_access_token
from app.db.database import get_db
from app.db.users import User
from app.schemas.users import CreateUser, UpdateUser, UserResponse

router = APIRouter(
    prefix="/user",  # Prefijo para todas las rutas en este archivo
    tags=["User"]  # Agrupa esto en la documentación de Swagger/OpenAPI
)


@router.post(
    "/create",
    response_model=UserResponse,
    summary="Register a new user",
    response_description="The newly created user profile",
)
async def create_user(user: CreateUser, db: AsyncSession = Depends(get_db)):
    """Register a new user ensuring the email is unique and securely stored."""
    normalized_email = str(user.email)
    normalized_username = user.username
    # Check if user exists using async query
    stmt = select(User).where(User.email == normalized_email)
    result = await db.execute(stmt)
    db_user = result.scalar_one_or_none()

    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Hash password
    hashed_password = hash_password(user.password)

    # Create user
    db_user = User(
        username=normalized_username,
        email=normalized_email,
        password=hashed_password
    )
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user


@router.post(
    "/login",
    summary="Authenticate a user",
    response_description="Access token and authenticated user details",
)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    """Validate user credentials and return an access token on success."""
    stmt = select(User).where(User.email == form_data.username)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    if not verify_password(form_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    user.last_login_at = datetime.utcnow()
    db.add(user)
    await db.commit()
    await db.refresh(user)

    access_token = create_access_token(subject=str(user.email))

    user_response = UserResponse(
        email=user.email,
        username=user.username,
        id=user.id,
        last_login_at=user.last_login_at,
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user_response
    }


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user profile",
    response_description="Details for the authenticated user",
)
async def get_current_user_info(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Return the authenticated user's profile."""
    return current_user


@router.patch(
    "/me",
    response_model=UserResponse,
    summary="Update current user profile",
    response_description="Updated user details",
)
async def update_current_user(
        payload: UpdateUser,
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
):
    """Update optional user attributes such as username, email, or password."""
    updates_applied = False

    if payload.username is not None:
        stmt = select(User).where(
            User.username == payload.username,
            User.id != current_user.id
        )
        result = await db.execute(stmt)
        if result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Username already taken")

        current_user.username = payload.username
        updates_applied = True

    if payload.password is not None:
        current_user.password = hash_password(payload.password)
        updates_applied = True

    if payload.email is not None:
        new_email = str(payload.email)
        stmt = select(User).where(
            User.email == new_email,
            User.id != current_user.id
        )
        result = await db.execute(stmt)
        if result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Email already registered")

        current_user.email = new_email
        updates_applied = True

    if not updates_applied:
        return current_user

    db.add(current_user)
    await db.commit()
    await db.refresh(current_user)

    return current_user


@router.delete(
    "/me",
    status_code=204,
    summary="Delete the current user",
    response_description="User successfully deleted",
)
async def delete_current_user(
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
):
    """Remove the authenticated user account."""
    await db.delete(current_user)
    await db.commit()
    return None
