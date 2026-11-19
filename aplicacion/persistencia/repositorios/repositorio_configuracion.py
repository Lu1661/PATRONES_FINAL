from aplicacion.persistencia.conexion.conexion_mysql import ConexionMySQL


class RepositorioConfiguracion:
    def listar_pasarelas(self, solo_habilitadas=False):
        conexion = ConexionMySQL.obtener()
        cursor = conexion.cursor(dictionary=True)
        try:
            consulta = "SELECT * FROM pasarelas_pago"
            if solo_habilitadas:
                consulta += " WHERE habilitada=TRUE"
            consulta += " ORDER BY nombre"
            cursor.execute(consulta)
            return cursor.fetchall()
        finally:
            cursor.close()
            conexion.close()

    def obtener_pasarela(self, codigo):
        conexion = ConexionMySQL.obtener()
        cursor = conexion.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM pasarelas_pago WHERE codigo=%s", (codigo,))
            return cursor.fetchone()
        finally:
            cursor.close()
            conexion.close()

    def cambiar_pasarela(self, codigo, habilitada):
        conexion = ConexionMySQL.obtener()
        cursor = conexion.cursor()
        try:
            cursor.execute(
                "UPDATE pasarelas_pago SET habilitada=%s WHERE codigo=%s",
                (habilitada, codigo),
            )
            conexion.commit()
        finally:
            cursor.close()
            conexion.close()

    def obtener_precio(self):
        conexion = ConexionMySQL.obtener()
        cursor = conexion.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM configuracion_precios WHERE id_configuracion=1")
            return cursor.fetchone()
        finally:
            cursor.close()
            conexion.close()

    def guardar_precio(self, estrategia, porcentaje, factor):
        conexion = ConexionMySQL.obtener()
        cursor = conexion.cursor()
        try:
            cursor.execute(
                """
                UPDATE configuracion_precios
                SET estrategia=%s, porcentaje_descuento=%s, factor_dinamico=%s
                WHERE id_configuracion=1
                """,
                (estrategia, porcentaje, factor),
            )
            conexion.commit()
        finally:
            cursor.close()
            conexion.close()

