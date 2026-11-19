from aplicacion.persistencia.conexion.conexion_mysql import ConexionMySQL


class RepositorioProductos:
    def listar(self, texto=""):
        conexion = ConexionMySQL.obtener()
        cursor = conexion.cursor(dictionary=True)
        try:
            patron = f"%{texto.strip()}%"
            cursor.execute(
                """
                SELECT * FROM productos
                WHERE activo=TRUE AND (codigo LIKE %s OR nombre LIKE %s OR categoria LIKE %s)
                ORDER BY nombre
                """,
                (patron, patron, patron),
            )
            return cursor.fetchall()
        finally:
            cursor.close()
            conexion.close()

    def obtener(self, id_producto, conexion=None, bloquear=False):
        propia = conexion is None
        conexion = conexion or ConexionMySQL.obtener()
        cursor = conexion.cursor(dictionary=True)
        try:
            consulta = "SELECT * FROM productos WHERE id_producto=%s"
            if bloquear:
                consulta += " FOR UPDATE"
            cursor.execute(consulta, (id_producto,))
            return cursor.fetchone()
        finally:
            cursor.close()
            if propia:
                conexion.close()

    def guardar(self, datos):
        conexion = ConexionMySQL.obtener()
        cursor = conexion.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO productos
                    (codigo, nombre, descripcion, categoria, precio_base, stock, stock_minimo)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    datos["codigo"], datos["nombre"], datos["descripcion"],
                    datos["categoria"], datos["precio_base"], datos["stock"],
                    datos["stock_minimo"],
                ),
            )
            conexion.commit()
            return cursor.lastrowid
        finally:
            cursor.close()
            conexion.close()

    def actualizar_stock_minimo(self, id_producto, stock_minimo):
        conexion = ConexionMySQL.obtener()
        cursor = conexion.cursor()
        try:
            cursor.execute(
                "UPDATE productos SET stock_minimo=%s WHERE id_producto=%s",
                (stock_minimo, id_producto),
            )
            conexion.commit()
        finally:
            cursor.close()
            conexion.close()

    def actualizar_stock(self, id_producto, stock):
        conexion = ConexionMySQL.obtener()
        cursor = conexion.cursor()
        try:
            cursor.execute("UPDATE productos SET stock=%s WHERE id_producto=%s", (stock, id_producto))
            conexion.commit()
        finally:
            cursor.close()
            conexion.close()

