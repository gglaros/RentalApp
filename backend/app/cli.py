import click
from werkzeug.security import generate_password_hash

from app.config import settings
from app.database.db.session import get_session
from app.database.models.users import Role, User
from app.repositories.revoked_tokens_repository import RevokedTokensRepository
from app.repositories.users_repository import UsersRepository


def register_cli(app):
    @app.cli.command("create-admin")
    @click.argument("email")
    @click.password_option(help="Ο κωδικός (θα σου ζητηθεί αν δεν τον δώσεις).")
    def create_admin(email, password):
        email = email.strip().lower()
        if len(password) < 8:
            raise click.ClickException("Password must be at least 8 characters.")

        session = get_session()
        if UsersRepository(session).get_by_email(email):
            raise click.ClickException(f"A user with email {email} already exists.")

        session.add(
            User(
                email=email,
                password_hash=generate_password_hash(password),
                role=Role.ADMIN,
                first_name="Admin",
            )
        )
        session.commit()
        click.echo(f"Admin {email} created.")

    @app.cli.command("prune-tokens")
    def prune_tokens():
        session = get_session()
        removed = RevokedTokensRepository(session).prune_expired()
        session.commit()
        click.echo(f"Removed {removed} expired revoked tokens.")

    @app.cli.command("db-upgrade")
    def db_upgrade():
        from app.migrate import upgrade_database

        upgrade_database()
        click.echo("Database schema is up to date.")

    @app.cli.command("seed-demo")
    @click.option("--yes", is_flag=True, help="Do not ask for confirmation (for cron).")
    def seed_demo(yes):
        if not settings.DEMO_MODE:
            raise click.ClickException("Refusing to run: DEMO_MODE is off. This command deletes ALL data.")
        if not yes:
            click.confirm(
                "This deletes ALL users, properties and photos and loads demo data. Continue?", abort=True
            )

        from app.demo.seed import seed

        summary = seed(settings.UPLOAD_FOLDER, settings.DEMO_PASSWORD)
        click.echo("Demo data loaded: " + ", ".join(f"{v} {k}" for k, v in summary.items()))
