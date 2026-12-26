import os
from datetime import timedelta


class Config:
    """Configuracao centralizada da aplicacao Flask em producao e testes."""

    TESTING = os.environ.get("FLASK_TESTING", "0") == "1"
    SECRET_KEY = os.environ.get("FLASK_SECRET_KEY", "")

    if not SECRET_KEY or SECRET_KEY == "sua-chave-secreta-aqui":
        if TESTING:
            SECRET_KEY = "test-only-ephemeral-secret-key"
        else:
            raise RuntimeError(
                "FLASK_SECRET_KEY nao definida ou insegura. Defina em .env antes de iniciar."
            )

    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///database.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "0") == "1"
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)

    MAX_CONTENT_LENGTH = 256 * 1024  # 256 KiB limite de payload
    WTF_CSRF_ENABLED = os.environ.get("CSRF_ENABLED", "1") == "1"
