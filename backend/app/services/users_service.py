import logging

from werkzeug.security import generate_password_hash

from app.common.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.config import settings
from app.database.db.session import get_session
from app.database.models.users import Role, User
from app.demo.accounts import is_demo_account
from app.repositories.users_repository import UsersRepository

logger = logging.getLogger(__name__)

_EDITABLE_FIELDS = {"email", "first_name", "last_name", "phone"}


class UsersService:
    def __init__(self):
        self.users = UsersRepository(get_session())

    def sign_up(
        self, *, email: str, password: str, role: str, first_name=None, last_name=None, phone=None
    ) -> User:
        if self.users.get_by_email(email):
            raise ConflictError("Email already registered")

        user = User(
            email=email,
            password_hash=generate_password_hash(password),
            role=Role[role.upper()],
            first_name=first_name,
            last_name=last_name,
            phone=phone,
        )
        self.users.create(user)
        logger.info("New %s account %s", user.role.value, user.id)
        return user

    def get(self, user_id: int) -> User:
        user = self.users.get(user_id)
        if not user:
            raise NotFoundError("User not found")
        return user

    def get_profile(self, user: User) -> User:
        return self.users.get_profile(user.id, user.role)

    def list_all(self, limit=50, offset=0) -> list[User]:
        return self.users.list_all(limit=limit, offset=offset)

    def list_by_role(self, role: Role, limit=50, offset=0) -> list[User]:
        return self.users.list_by_role(role, limit=limit, offset=offset)

    def update(self, actor: User, user_id: int, **fields) -> User:
        user = self.get(user_id)
        if user.id != actor.id:
            raise ForbiddenError("You can only update your own profile")

        changes = {k: v for k, v in fields.items() if k in _EDITABLE_FIELDS and v is not None}
        if settings.DEMO_MODE and is_demo_account(user):
            if fields.get("password") or (changes.get("email") and changes["email"] != user.email):
                raise ForbiddenError("Changing the email or password of demo accounts is disabled")
        if (
            changes.get("email")
            and changes["email"] != user.email
            and self.users.get_by_email(changes["email"])
        ):
            raise ConflictError("Email already in use.")

        password = fields.get("password")
        if password:
            changes["password_hash"] = generate_password_hash(password)

        return self.users.update(user, **changes)

    def delete(self, actor: User, user_id: int) -> User:
        user = self.get(user_id)
        if user.id != actor.id and actor.role != Role.ADMIN:
            raise ForbiddenError("You can only delete your own account")
        if settings.DEMO_MODE and is_demo_account(user):
            raise ForbiddenError("Demo accounts cannot be deleted")

        self.users.delete(user)
        logger.info("User %s deleted account %s", actor.id, user.id)
        return user
