import os

from flask import Flask, send_from_directory
from flask_cors import CORS
from werkzeug.middleware.proxy_fix import ProxyFix

from app.api.errors import register_error_handlers
from app.api.health import bp as health_bp
from app.api.v1.admin_routes import bp as admin_bp
from app.api.v1.owner_routes import bp as owners_bp
from app.api.v1.ownerApplication_routes import bp as ownerApps_bp
from app.api.v1.properties_routes import bp as properties_bp
from app.api.v1.tenant_routes import bp as tenants_bp
from app.api.v1.users_routes import bp as users_bp
from app.cli import register_cli
from app.config import settings
from app.database.db.base import Base
from app.database.db.engine import engine
from app.database.db.session import remove_scoped_session
from app.extensions import init_limiter
from app.logging_config import configure_logging
from app.security_headers import register_security_headers

IMAGE_CACHE_SECONDS = 7 * 24 * 3600


def create_app() -> Flask:
    app = Flask(__name__)
    app.json.sort_keys = False
    configure_logging(app)

    app.config["SECRET_KEY"] = settings.SECRET_KEY
    app.config["MAX_CONTENT_LENGTH"] = settings.MAX_CONTENT_LENGTH
    app.config["PROPERTY_UPLOAD_FOLDER"] = settings.UPLOAD_FOLDER
    os.makedirs(settings.UPLOAD_FOLDER, exist_ok=True)

    CORS(app, origins=settings.CORS_ORIGINS)

    if settings.PROXY_COUNT:
        n = settings.PROXY_COUNT
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=n, x_proto=n, x_host=n)

    if settings.AUTO_CREATE_TABLES:
        Base.metadata.create_all(bind=engine)

    register_error_handlers(app)
    init_limiter(app)
    register_security_headers(app)
    register_cli(app)

    @app.route("/uploads/properties/<filename>")
    def uploaded_property_image(filename):
        return send_from_directory(settings.UPLOAD_FOLDER, filename, max_age=IMAGE_CACHE_SECONDS)

    app.register_blueprint(health_bp)
    app.register_blueprint(users_bp, url_prefix="/api/v1/users")
    app.register_blueprint(properties_bp, url_prefix="/api/v1/properties")
    app.register_blueprint(owners_bp, url_prefix="/api/v1/owners")
    app.register_blueprint(ownerApps_bp, url_prefix="/api/v1/ownerApps")
    app.register_blueprint(tenants_bp, url_prefix="/api/v1/tenants")
    app.register_blueprint(admin_bp, url_prefix="/api/v1/admin")

    @app.teardown_appcontext
    def cleanup(_):
        remove_scoped_session()

    return app
