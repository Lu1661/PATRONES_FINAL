import pytest

from pruebas.soporte.mysql_temporal import preparar


@pytest.fixture(scope="module")
def app_mysql():
    from aplicacion.persistencia.conexion.conexion_mysql import ConexionMySQL

    original = ConexionMySQL.obtener
    conexion = preparar()
    try:
        from aplicacion.crear_aplicacion import crear_aplicacion

        aplicacion = crear_aplicacion({"TESTING": True})
        yield aplicacion
    finally:
        ConexionMySQL.obtener = staticmethod(original)
        conexion.close()
