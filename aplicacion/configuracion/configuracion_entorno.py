import os
from datetime import timedelta


class ConfiguracionEntorno:
    """Centraliza la lectura de variables necesarias para iniciar el sistema."""

    APP_ENV = os.getenv("APP_ENV", "development").lower()
    SECRET_KEY = os.getenv("SECRET_KEY", "techsolutions-clave-local-2026")
    MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
    MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
    MYSQL_BASE_DATOS = os.getenv("MYSQL_BASE_DATOS", "")
    MYSQL_USUARIO = os.getenv("MYSQL_USUARIO", "")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = APP_ENV == "production"
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)
    MAX_CONTENT_LENGTH = 1024 * 1024
    MAX_INTENTOS_LOGIN = 3
    BLOQUEO_LOGIN_SEGUNDOS = 600

