from aplicacion.persistencia.conexion.conexion_mysql import ConexionMySQL


class RepositorioReportes:
    def resumen(self, fecha_desde, fecha_hasta):
        conexion = ConexionMySQL.obtener()
        cursor = conexion.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT COUNT(*) AS cantidad_pedidos,
                       COALESCE(SUM(CASE WHEN estado='Procesado' THEN total ELSE 0 END), 0) AS ventas,
                       COALESCE(SUM(CASE WHEN estado='Procesado' THEN subtotal-total ELSE 0 END), 0) AS descuentos,
                       SUM(estado='Cancelado') AS cancelados
                FROM pedidos
                WHERE DATE(fecha_creacion) BETWEEN %s AND %s
                """,
                (fecha_desde, fecha_hasta),
            )
            return cursor.fetchone()
        finally:
            cursor.close()
            conexion.close()

    def detalle(self, fecha_desde, fecha_hasta):
        conexion = ConexionMySQL.obtener()
        cursor = conexion.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT pe.numero_pedido, pe.cliente, pr.codigo, pr.nombre AS producto,
                       pe.cantidad, pe.total, pe.estado, pe.pasarela_codigo,
                       pe.fecha_creacion
                FROM pedidos pe
                JOIN productos pr USING (id_producto)
                WHERE DATE(pe.fecha_creacion) BETWEEN %s AND %s
                ORDER BY pe.fecha_creacion DESC
                """,
                (fecha_desde, fecha_hasta),
            )
            return cursor.fetchall()
        finally:
            cursor.close()
            conexion.close()

    def indicadores_inicio(self):
        conexion = ConexionMySQL.obtener()
        cursor = conexion.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT
                    (SELECT COUNT(*) FROM productos WHERE activo=TRUE) AS productos,
                    (SELECT COUNT(*) FROM productos WHERE stock < stock_minimo AND activo=TRUE) AS stock_bajo,
                    (SELECT COUNT(*) FROM pedidos) AS pedidos,
                    (SELECT COALESCE(SUM(total),0) FROM pedidos WHERE estado='Procesado') AS ventas
                """
            )
            return cursor.fetchone()
        finally:
            cursor.close()
            conexion.close()

