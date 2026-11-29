import json
from uuid import uuid4

from aplicacion.persistencia.conexion.conexion_mysql import ConexionMySQL


class RepositorioPedidos:
    def listar(self):
        conexion = ConexionMySQL.obtener()
        cursor = conexion.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT pe.*, pr.codigo AS producto_codigo, pr.nombre AS producto,
                       u.nombre_usuario
                FROM pedidos pe
                JOIN productos pr USING (id_producto)
                JOIN usuarios u ON u.id_usuario=pe.creado_por
                ORDER BY pe.fecha_creacion DESC, pe.id_pedido DESC
                """
            )
            return cursor.fetchall()
        finally:
            cursor.close()
            conexion.close()

    def obtener(self, id_pedido, conexion=None, bloquear=False):
        propia = conexion is None
        conexion = conexion or ConexionMySQL.obtener()
        cursor = conexion.cursor(dictionary=True)
        try:
            consulta = "SELECT * FROM pedidos WHERE id_pedido=%s"
            if bloquear:
                consulta += " FOR UPDATE"
            cursor.execute(consulta, (id_pedido,))
            return cursor.fetchone()
        finally:
            cursor.close()
            if propia:
                conexion.close()

    def crear(self, datos, id_usuario):
        conexion = ConexionMySQL.obtener()
        cursor = conexion.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO pedidos
                    (numero_pedido, cliente, id_producto, cantidad, precio_unitario,
                     subtotal, descuento_porcentaje, total, estado, pasarela_codigo, creado_por)
                VALUES (%s, %s, %s, %s, %s, %s, 0, %s, 'Creado', %s, %s)
                """,
                (
                    f"TMP-{uuid4().hex[:16]}", datos["cliente"], datos["id_producto"],
                    datos["cantidad"], datos["precio_unitario"], datos["subtotal"],
                    datos["subtotal"], datos["pasarela_codigo"], id_usuario,
                ),
            )
            id_pedido = cursor.lastrowid
            cursor.execute(
                "UPDATE pedidos SET numero_pedido=%s WHERE id_pedido=%s",
                (f"PED-{id_pedido:06d}", id_pedido),
            )
            self.registrar_historial(id_pedido, "CREAR", "Pedido creado", id_usuario, conexion)
            conexion.commit()
            return id_pedido
        except Exception:
            conexion.rollback()
            raise
        finally:
            cursor.close()
            conexion.close()

    def siguiente_numero(self):
        conexion = ConexionMySQL.obtener()
        cursor = conexion.cursor()
        try:
            cursor.execute("SELECT COALESCE(MAX(id_pedido), 0) + 1 FROM pedidos")
            siguiente = int(cursor.fetchone()[0])
            return f"PED-{siguiente:06d}"
        finally:
            cursor.close()
            conexion.close()

    def registrar_historial(self, id_pedido, accion, descripcion, id_usuario, conexion):
        cursor = conexion.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO historial_comandos (id_pedido, accion, descripcion, ejecutado_por)
                VALUES (%s, %s, %s, %s)
                """,
                (id_pedido, accion, descripcion, id_usuario),
            )
        finally:
            cursor.close()

    def guardar_memento(self, id_pedido, estado, accion_origen, conexion):
        cursor = conexion.cursor()
        try:
            cursor.execute(
                "INSERT INTO mementos_pedido (id_pedido, estado_json, accion_origen) VALUES (%s, %s, %s)",
                (id_pedido, json.dumps(estado, default=str), accion_origen),
            )
        finally:
            cursor.close()

    def ultimo_memento(self, id_pedido, conexion):
        cursor = conexion.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT * FROM mementos_pedido
                WHERE id_pedido=%s AND restaurado=FALSE
                ORDER BY id_memento DESC LIMIT 1 FOR UPDATE
                """,
                (id_pedido,),
            )
            return cursor.fetchone()
        finally:
            cursor.close()

    def historial(self, id_pedido):
        conexion = ConexionMySQL.obtener()
        cursor = conexion.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT h.*, u.nombre_usuario
                FROM historial_comandos h
                JOIN usuarios u ON u.id_usuario=h.ejecutado_por
                WHERE h.id_pedido=%s
                ORDER BY h.fecha_ejecucion DESC, h.id_historial DESC
                """,
                (id_pedido,),
            )
            return cursor.fetchall()
        finally:
            cursor.close()
            conexion.close()

