from aplicacion.persistencia.conexion.conexion_mysql import ConexionMySQL


class RepositorioNotificaciones:
    def crear(self, id_producto, rol_destino, mensaje, conexion=None):
        propia = conexion is None
        conexion = conexion or ConexionMySQL.obtener()
        cursor = conexion.cursor()
        try:
            cursor.execute(
                "INSERT INTO notificaciones (id_producto, rol_destino, mensaje) VALUES (%s, %s, %s)",
                (id_producto, rol_destino, mensaje),
            )
            if propia:
                conexion.commit()
        finally:
            cursor.close()
            if propia:
                conexion.close()

    def listar_por_rol(self, rol):
        conexion = ConexionMySQL.obtener()
        cursor = conexion.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT n.*, p.codigo, p.nombre AS producto
                FROM notificaciones n
                JOIN productos p USING (id_producto)
                WHERE (%s='Administrador' OR n.rol_destino=%s)
                ORDER BY n.fecha_creacion DESC, n.id_notificacion DESC
                """,
                (rol, rol),
            )
            return cursor.fetchall()
        finally:
            cursor.close()
            conexion.close()

