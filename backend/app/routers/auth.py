"""Authentication router for user registration and login.

Reference: spec.md Section 4.1 (Auth Endpoints), ADR-003 (HTTP-Only Cookies).
Task: T018-T020 (Phase 3: Scenario A - Authentication)
"""

from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.auth import Token, UserLogin, UserRegister, UserResponse
from app.services.auth import AuthService
from app.utils.security import create_access_token
from config import settings

router = APIRouter()


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register new user",
    description="Create a new user account with email and password.",
)
async def register(
    user_data: UserRegister,
    session: AsyncSession = Depends(get_session),
) -> UserResponse:
    """Register a new user.

    Args:
        user_data: User registration data (email, password).
        session: Database session.

    Returns:
        UserResponse: Created user information.

    Raises:
        HTTPException: 409 if email already exists.
                      400 if validation fails.
    """
    try:
        user = await AuthService.register_user(
            session=session,
            email=user_data.email,
            password=user_data.password,
        )
        return UserResponse.model_validate(user)

    except ValueError as e:
        if "already registered" in str(e).lower():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered",
            ) from None
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from None


@router.post(
    "/login",
    response_model=Token,
    status_code=status.HTTP_200_OK,
    summary="Login user",
    description="Authenticate user and set HTTP-Only cookie with JWT token.",
)
async def login(
    response: Response,
    credentials: UserLogin,
    session: AsyncSession = Depends(get_session),
) -> Token:
    """Authenticate user and set HTTP-Only cookie with JWT.

    Args:
        response: FastAPI response object (for setting cookie).
        credentials: User login credentials (email, password).
        session: Database session.

    Returns:
        Token: JWT token information.

    Raises:
        HTTPException: 401 if credentials invalid.

    Reference: ADR-003 (HTTP-Only Cookie configuration)
    """
    # Authenticate user
    user = await AuthService.authenticate_user(
        session=session,
        email=credentials.email,
        password=credentials.password,
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # Create JWT token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=access_token_expires,
    )

    # Set HTTP-Only cookie
    # Reference: ADR-003 (XSS protection via HTTP-Only cookies)
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,  # Prevent JavaScript access (XSS protection)
        secure=settings.ENVIRONMENT == "production",  # HTTPS only in production
        samesite="lax",  # CSRF protection
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,  # Seconds
        path="/",
    )

    return Token(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post(
    "/logout",
    status_code=status.HTTP_200_OK,
    summary="Logout user",
    description="Clear authentication cookie.",
)
async def logout(response: Response) -> dict[str, str]:
    """Logout user by clearing HTTP-Only cookie.

    Args:
        response: FastAPI response object.

    Returns:
        dict: Success message.
    """
    # Clear cookie by setting max_age=0
    response.set_cookie(
        key="access_token",
        value="",
        httponly=True,
        secure=settings.ENVIRONMENT == "production",
        samesite="lax",
        max_age=0,  # Immediately expire
        path="/",
    )

    return {"message": "Successfully logged out"}


@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current user",
    description="Retrieve the authenticated user's profile.",
)
async def get_me(
    current_user: User = Depends(get_current_user),
) -> UserResponse:
    """Get current authenticated user profile.

    Args:
        current_user: Authenticated user from HTTP-Only cookie.

    Returns:
        UserResponse: Current user information.

    Raises:
        HTTPException: 401 if not authenticated.

    Reference: spec.md Section 4.1 (GET /api/v1/auth/me)
    """
    return UserResponse.model_validate(current_user)
