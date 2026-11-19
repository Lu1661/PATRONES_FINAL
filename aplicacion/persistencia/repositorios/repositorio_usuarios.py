from aplicacion.persistencia.conexion.conexion_mysql import ConexionMySQL


class RepositorioUsuarios:
    def obtener_por_usuario(self, nombre_usuario):
        conexion = ConexionMySQL.obtener()
        cursor = conexion.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT * FROM usuarios WHERE nombre_usuario=%s AND activo=TRUE",
                (nombre_usuario,),
            )
            return cursor.fetchone()
        finally:
            cursor.close()
            conexion.close()

    def crear_si_no_existe(self, nombre_usuario, password_hash, nombre_completo, rol):
        conexion = ConexionMySQL.obtener()
        cursor = conexion.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO usuarios (nombre_usuario, password_hash, nombre_completo, rol)
                VALUES (%s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE nombre_completo=VALUES(nombre_completo), rol=VALUES(rol)
                """,
                (nombre_usuario, password_hash, nombre_completo, rol),
            )
            conexion.commit()
        finally:
            cursor.close()
            conexion.close()

