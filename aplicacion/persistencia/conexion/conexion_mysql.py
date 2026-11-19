import mysql.connector

from aplicacion.configuracion.configuracion_entorno import ConfiguracionEntorno


class ConexionMySQL:
    """Crea conexiones cortas y controladas para cada operación."""

    @staticmethod
    def obtener():
        if not ConfiguracionEntorno.MYSQL_BASE_DATOS:
            raise RuntimeError("La conexión MySQL no está configurada.")

        return mysql.connector.connect(
            host=ConfiguracionEntorno.MYSQL_HOST,
            port=ConfiguracionEntorno.MYSQL_PORT,
            database=ConfiguracionEntorno.MYSQL_BASE_DATOS,
            user=ConfiguracionEntorno.MYSQL_USUARIO,
            password=ConfiguracionEntorno.MYSQL_PASSWORD,
            autocommit=False,
        )

