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

    def obtener_estado_intento(self, clave_intento):
        conexion = ConexionMySQL.obtener()
        cursor = conexion.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT intentos,
                       GREATEST(TIMESTAMPDIFF(SECOND, UTC_TIMESTAMP(), bloqueado_hasta), 0) AS segundos_bloqueo
                FROM intentos_login
                WHERE clave_intento=%s
                """,
                (clave_intento,),
            )
            return cursor.fetchone()
        finally:
            cursor.close()
            conexion.close()

    def registrar_fallo(self, clave_intento, max_intentos, bloqueo_segundos):
        conexion = ConexionMySQL.obtener()
        cursor = conexion.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT intentos, bloqueado_hasta FROM intentos_login WHERE clave_intento=%s FOR UPDATE",
                (clave_intento,),
            )
            estado = cursor.fetchone()
            if estado and estado["bloqueado_hasta"]:
                cursor.execute(
                    "SELECT GREATEST(TIMESTAMPDIFF(SECOND, UTC_TIMESTAMP(), %s), 0) AS segundos",
                    (estado["bloqueado_hasta"],),
                )
                segundos = cursor.fetchone()["segundos"]
                if segundos > 0:
                    conexion.commit()
                    return 0, segundos

            intentos = (estado["intentos"] if estado else 0) + 1
            if intentos >= max_intentos:
                cursor.execute(
                    """
                    INSERT INTO intentos_login (clave_intento, intentos, bloqueado_hasta)
                    VALUES (%s, 0, UTC_TIMESTAMP() + INTERVAL %s SECOND)
                    ON DUPLICATE KEY UPDATE intentos=0,
                        bloqueado_hasta=UTC_TIMESTAMP() + INTERVAL %s SECOND,
                        fecha_actualizacion=UTC_TIMESTAMP()
                    """,
                    (clave_intento, bloqueo_segundos, bloqueo_segundos),
                )
                conexion.commit()
                return 0, bloqueo_segundos

            cursor.execute(
                """
                INSERT INTO intentos_login (clave_intento, intentos, bloqueado_hasta)
                VALUES (%s, %s, NULL)
                ON DUPLICATE KEY UPDATE intentos=VALUES(intentos), bloqueado_hasta=NULL,
                    fecha_actualizacion=UTC_TIMESTAMP()
                """,
                (clave_intento, intentos),
            )
            conexion.commit()
            return max_intentos - intentos, 0
        except Exception:
            conexion.rollback()
            raise
        finally:
            cursor.close()
            conexion.close()

    def limpiar_intentos(self, clave_intento):
        conexion = ConexionMySQL.obtener()
        cursor = conexion.cursor()
        try:
            cursor.execute("DELETE FROM intentos_login WHERE clave_intento=%s", (clave_intento,))
            conexion.commit()
        finally:
            cursor.close()
            conexion.close()

