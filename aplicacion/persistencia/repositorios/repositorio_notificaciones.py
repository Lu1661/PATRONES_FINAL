from aplicacion.persistencia.conexion.conexion_mysql import ConexionMySQL


class RepositorioNotificaciones:
    def listar_stock_bajo(self, rol):
        if rol not in {"Administrador", "Gerente", "Compras"}:
            raise PermissionError("No tiene acceso a las alertas de inventario.")
        conexion = ConexionMySQL.obtener()
        cursor = conexion.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT p.id_producto, p.codigo, p.nombre AS producto,
                       p.stock, p.stock_minimo, MAX(n.fecha_creacion) AS fecha_creacion
                FROM productos p
                LEFT JOIN notificaciones n ON n.id_producto=p.id_producto
                    AND (%s='Administrador' OR n.rol_destino=%s)
                WHERE p.activo=TRUE AND p.stock < p.stock_minimo
                GROUP BY p.id_producto, p.codigo, p.nombre, p.stock, p.stock_minimo
                ORDER BY p.stock, p.nombre, p.id_producto
                """,
                (rol, rol),
            )
            return cursor.fetchall()
        finally:
            cursor.close()
            conexion.close()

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

