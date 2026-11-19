import os


class ConfiguracionEntorno:
    """Centraliza la lectura de variables necesarias para iniciar el sistema."""

    SECRET_KEY = os.getenv("SECRET_KEY", "techsolutions-clave-local-2026")
    MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
    MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
    MYSQL_BASE_DATOS = os.getenv("MYSQL_BASE_DATOS", "")
    MYSQL_USUARIO = os.getenv("MYSQL_USUARIO", "")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")

