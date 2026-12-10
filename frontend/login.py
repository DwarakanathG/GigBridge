
from dataclasses import dataclass

from api_client import login_user, register_user


@dataclass
class UserSession:
    id: int
    name: str
    email: str
    role: str


def login(email: str, password: str) -> UserSession:
    if not email or not password:
        raise ValueError("Email and password are required.")

    user_data = login_user(email, password)

    return UserSession(
        id=user_data["id"],
        name=user_data["name"],
        email=user_data["email"],
        role=user_data["role"]
    )


def register(name: str, email: str, password: str, role: str) -> UserSession:
    if not all([name.strip(), email.strip(), password, role]):
        raise ValueError("All fields are required.")

    user_data = register_user(name, email, password, role)

    return UserSession(
        id=user_data["id"],
        name=user_data["name"],
        email=user_data["email"],
        role=user_data["role"]
    )
