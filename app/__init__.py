import hmac
import re
import secrets

from dotenv import load_dotenv
from flask import Flask, abort, render_template, request, session
from flask_login import LoginManager
from markupsafe import escape
from sqlalchemy import event
from sqlalchemy.engine import Engine

from app.config import Config
from app.service.database import db, migrate

# Importacao dos blueprints
from app.controller.admin_controller import admin_bp
from app.controller.auth_controller import auth_bp
from app.controller.contest_controller import contest_bp
from app.controller.problem_controller import problem_bp
from app.controller.ranking_controller import ranking_bp
from app.controller.submission_controller import submission_bp
from app.controller.test_case_controller import test_case_bp

_FORM_POST_RE = re.compile(
    r"(<form\b[^>]*\bmethod\s*=\s*(['\"]?)post\2[^>]*>)",
    re.IGNORECASE,
)


@event.listens_for(Engine, "connect")
def _configure_sqlite_pragmas(dbapi_connection, connection_record):
    """Ativa WAL e busy_timeout no SQLite para suportar workers paralelos."""
    module_name = type(dbapi_connection).__module__
    if "sqlite3" in module_name:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL;")
        cursor.execute("PRAGMA synchronous=NORMAL;")
        cursor.execute("PRAGMA busy_timeout=5000;")
        cursor.execute("PRAGMA foreign_keys=ON;")
        cursor.close()


def get_csrf_token() -> str:
    """Retorna ou gera o token CSRF armazenado na sessao do usuario."""
    token = session.get("_csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


def create_app(config_override: dict | None = None):
    load_dotenv()

    app = Flask(__name__)
    app.config.from_object(Config)
    if config_override:
        app.config.update(config_override)

    app.jinja_env.globals["csrf_token"] = get_csrf_token

    # Inicializacao das extensoes
    db.init_app(app)
    migrate.init_app(app, db)

    # Importacao dos modelos para o SQLAlchemy reconhece-los
    from app.models import contest, problem, submission, user  # noqa: F401

    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Por favor, faca login para acessar esta pagina."
    login_manager.login_message_category = "info"

    from app.models.user import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    @app.before_request
    def _csrf_protect():
        if not app.config.get("WTF_CSRF_ENABLED", True):
            return
        if request.method in ("POST", "PUT", "PATCH", "DELETE"):
            expected = session.get("_csrf_token")
            provided = request.form.get("csrf_token") or request.headers.get(
                "X-CSRFToken"
            )
            if (
                not expected
                or not provided
                or not hmac.compare_digest(str(expected), str(provided))
            ):
                abort(400, description="CSRF token invalido ou ausente.")

    @app.after_request
    def _security_headers_and_csrf_inject(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault(
            "Referrer-Policy", "strict-origin-when-cross-origin"
        )

        if (
            app.config.get("WTF_CSRF_ENABLED", True)
            and response.status_code == 200
            and response.content_type
            and response.content_type.startswith("text/html")
            and not response.direct_passthrough
        ):
            body = response.get_data(as_text=True)
            if _FORM_POST_RE.search(body):
                token = escape(get_csrf_token())
                hidden_input = (
                    f'<input type="hidden" name="csrf_token" value="{token}">'
                )

                def _inject(match):
                    return f"{match.group(1)}\n{hidden_input}"

                if 'name="csrf_token"' not in body and "name='csrf_token'" not in body:
                    response.set_data(_FORM_POST_RE.sub(_inject, body))

        return response

    # Registro dos Blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(problem_bp)
    app.register_blueprint(test_case_bp)
    app.register_blueprint(submission_bp)
    app.register_blueprint(ranking_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(contest_bp)

    @app.route("/")
    def home():
        return render_template("home.html")

    # Garante que as tabelas sejam criadas automaticamente ao subir o app
    with app.app_context():
        db.create_all()

    return app
