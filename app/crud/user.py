from app.auth_utils import get_password_hash, verify_password
from app.models.user import User


def get_user_by_id(db, user_id: int):
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_username(db, username: str):
    return db.query(User).filter(User.username == username).first()


def authenticate_user(db, username: str, password: str):
    user = get_user_by_username(db, username)
    if user and verify_password(password, user.password_hash):
        return user
    return None


def create_user(db, username: str, password: str, group: str):
    password_hash = get_password_hash(password)
    user = User(username=username, password_hash=password_hash, group=group)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def update_user(db, user: User, password: str | None = None, group: str | None = None):
    if password is not None:
        user.password_hash = get_password_hash(password)
    if group is not None:
        user.group = group
    db.commit()
    db.refresh(user)
    return user


def delete_user(db, user: User):
    db.delete(user)
    db.commit()
    return True
