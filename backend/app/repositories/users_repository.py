from sqlalchemy import func, select

from app.database.models.users import Role, User
from app.repositories.loading import TENANT_WITH_APPLICATIONS, profile_options


class UsersRepository:
    def __init__(self, session):
        self.session = session

    def create(self, user: User) -> User:
        self.session.add(user)
        self.session.flush()
        return user

    def get(self, user_id: int) -> User | None:
        return self.session.get(User, user_id)

    def get_profile(self, user_id: int, role: Role) -> User | None:
        cached = self.session.get(User, user_id)
        if cached is not None:
            self.session.expire(cached)
        stmt = select(User).where(User.id == user_id).options(*profile_options(role))
        return self.session.scalar(stmt)

    def get_by_email(self, email: str) -> User | None:
        return self.session.scalar(select(User).where(func.lower(User.email) == email.strip().lower()))

    def list_all(self, limit=50, offset=0) -> list[User]:
        stmt = select(User).order_by(User.id).limit(limit).offset(offset)
        return list(self.session.scalars(stmt))

    def list_by_role(self, role: Role, limit=50, offset=0) -> list[User]:
        stmt = select(User).where(User.role == role).order_by(User.id).limit(limit).offset(offset)
        if role == Role.TENANT:
            stmt = stmt.options(*TENANT_WITH_APPLICATIONS)
        return list(self.session.scalars(stmt))

    def update(self, user: User, **fields) -> User:
        for key, value in fields.items():
            setattr(user, key, value)
        self.session.flush()
        return user

    def delete(self, user: User) -> None:
        self.session.delete(user)
        self.session.flush()
