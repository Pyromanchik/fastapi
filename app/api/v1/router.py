from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import Annotated

from app.auth_utils import create_access_token
from app.crud.advertisement import (
    create_advertisement,
    get_advertisement_by_id,
    search_advertisements,
    update_advertisement,
    delete_advertisement,
)
from app.crud.user import (
    get_user_by_id,
    get_user_by_username,
    authenticate_user,
    create_user,
    update_user,
    delete_user,
)
from app.dependencies import get_db, get_current_user, require_admin
from app.models.user import User
from app.schemas.advertisement import (
    AdvertisementCreate,
    AdvertisementUpdate,
    AdvertisementResponse,
)
from app.schemas.user import (
    LoginRequest,
    LoginResponse,
    UserCreate,
    UserUpdate,
    UserResponse,
)


def _check_first_user(db):
    """If no users exist, allow creating an admin without auth."""
    count = db.query(User).count()
    return count == 0

router = APIRouter()


# ==================== AUTH ====================

@router.post("/login", response_model=LoginResponse, status_code=200)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = authenticate_user(db, data.username, data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )
    access_token = create_access_token({"sub": user.username})
    return LoginResponse(access_token=access_token)


# ==================== USERS ====================

@router.post("/user", response_model=UserResponse, status_code=201)
def create_new_user(
    data: UserCreate,
    db: Session = Depends(get_db),
    current_user: Annotated[User | None, Depends(get_current_user)] = None,
):
    existing = get_user_by_username(db, data.username)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists",
        )
    # Non-auth or non-admin users can only create 'user' accounts
    group = data.group
    if current_user is None or current_user.group != "admin":
        # Check if this is the very first user
        is_first = db.query(User).count() == 0
        if is_first:
            group = "admin"
        else:
            group = "user"
    return create_user(db, data.username, data.password, group)


@router.get("/user/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return user


@router.patch("/user/{user_id}", response_model=UserResponse)
def update_existing_user(
    user_id: int,
    data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: Annotated[User | None, Depends(get_current_user)] = None,
):
    if current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    # Non-admin can only update themselves
    if current_user.group != "admin" and current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    update_data = data.model_dump(exclude_unset=True)
    if not update_data:
        return user
    return update_user(db, user, **update_data)


@router.delete("/user/{user_id}", status_code=204)
def delete_existing_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: Annotated[User | None, Depends(get_current_user)] = None,
):
    if current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    # Non-admin can only delete themselves
    if current_user.group != "admin" and current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    delete_user(db, user)
    return None


# ==================== ADS ====================

@router.post("/advertisement", response_model=AdvertisementResponse, status_code=201)
def create_adv(
    data: AdvertisementCreate,
    db: Session = Depends(get_db),
    current_user: Annotated[User | None, Depends(get_current_user)] = None,
):
    if current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )
    advertisement = create_advertisement(db, data)
    advertisement.author = current_user.username
    db.commit()
    db.refresh(advertisement)
    return advertisement


@router.get("/advertisement/{advertisement_id}", response_model=AdvertisementResponse)
def get_adv(advertisement_id: int, db: Session = Depends(get_db)):
    advertisement = get_advertisement_by_id(db, advertisement_id)
    if not advertisement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Advertisement not found",
        )
    return advertisement


@router.get("/advertisement", response_model=list[AdvertisementResponse])
def search(
    title: str | None = Query(None),
    author: str | None = Query(None),
    description: str | None = Query(None),
    min_price: float | None = Query(None),
    max_price: float | None = Query(None),
    created_at: str | None = Query(None),
    db: Session = Depends(get_db),
):
    return search_advertisements(
        db, title, author, description, min_price, max_price, created_at
    )


@router.patch("/advertisement/{advertisement_id}", response_model=AdvertisementResponse)
def patch_adv(
    advertisement_id: int,
    data: AdvertisementUpdate,
    db: Session = Depends(get_db),
    current_user: Annotated[User | None, Depends(get_current_user)] = None,
):
    if current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )
    advertisement = get_advertisement_by_id(db, advertisement_id)
    if not advertisement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Advertisement not found",
        )
    # Non-admin can only update their own ads
    if current_user.group != "admin" and advertisement.author != current_user.username:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    return update_advertisement(db, advertisement, data)


@router.delete("/advertisement/{advertisement_id}", status_code=204)
def delete_adv(
    advertisement_id: int,
    db: Session = Depends(get_db),
    current_user: Annotated[User | None, Depends(get_current_user)] = None,
):
    if current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )
    advertisement = get_advertisement_by_id(db, advertisement_id)
    if not advertisement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Advertisement not found",
        )
    # Non-admin can only delete their own ads
    if current_user.group != "admin" and advertisement.author != current_user.username:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    delete_advertisement(db, advertisement)
    return None
