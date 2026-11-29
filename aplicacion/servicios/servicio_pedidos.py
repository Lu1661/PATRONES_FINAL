import json
from decimal import Decimal, ROUND_HALF_UP

from aplicacion.dominio.inventario.alertas_stock import AlertaPorRol, ProductoObservable
from aplicacion.dominio.pagos.pasarelas import crear_adaptador
from aplicacion.dominio.pedidos.memento_pedido import MementoPedido
from aplicacion.dominio.precios.estrategias import crear_estrategia
from aplicacion.persistencia.conexion.conexion_mysql import ConexionMySQL


def moneda(valor):
    return Decimal(str(valor)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


class ServicioPedidos:
    def __init__(
        self,
        repositorio_pedidos,
        repositorio_productos,
        repositorio_configuracion,
        repositorio_notificaciones,
    ):
        self.pedidos = repositorio_pedidos
        self.productos = repositorio_productos
        self.configuracion = repositorio_configuracion
        self.notificaciones = repositorio_notificaciones

    def listar(self):
        return self.pedidos.listar()

    def obtener(self, id_pedido):
        return self.pedidos.obtener(id_pedido)

    def historial(self, id_pedido):
        return self.pedidos.historial(id_pedido)

    def crear(self, datos, id_usuario):
        producto = self.productos.obtener(int(datos["id_producto"]))
        if not producto:
            raise ValueError("Producto no encontrado.")

        pasarela = self.configuracion.obtener_pasarela(datos["pasarela_codigo"])
        if not pasarela or not pasarela["habilitada"]:
            raise ValueError("La pasarela seleccionada se encuentra deshabilitada.")

        cantidad = int(datos["cantidad"])
        if cantidad <= 0 or cantidad > 4294967295:
            raise ValueError("La cantidad debe ser mayor que cero.")
        if cantidad > int(producto["stock"]):
            raise ValueError(
                f"No existe stock suficiente para crear el pedido. "
                f"Disponible: {producto['stock']}; solicitado: {cantidad}."
            )

        estrategia = crear_estrategia(self.configuracion.obtener_precio())
        precio = estrategia.calcular(producto["precio_base"])
        subtotal = moneda(precio * cantidad)
        if precio <= 0 or subtotal > Decimal("9999999999.99"):
            raise ValueError("La política de precios o la cantidad producen un importe no válido. Revise la configuración.")
        pedido = {
            "cliente": datos["cliente"].strip(),
            "id_producto": producto["id_producto"],
            "cantidad": cantidad,
            "precio_unitario": precio,
            "subtotal": subtotal,
            "pasarela_codigo": datos["pasarela_codigo"],
        }
        if not pedido["cliente"]:
            raise ValueError("Ingrese el nombre del cliente.")
        if len(pedido["cliente"]) > 120:
            raise ValueError("El nombre del cliente admite hasta 120 caracteres.")
        return self.pedidos.crear(pedido, id_usuario)

    def _guardar_estado(self, pedido, producto, accion, conexion, variacion_stock=0):
        memento = MementoPedido(dict(pedido), int(producto["stock"]))
        estado = memento.como_diccionario()
        estado["variacion_stock"] = variacion_stock
        self.pedidos.guardar_memento(pedido["id_pedido"], estado, accion, conexion)

    def procesar(self, id_pedido, id_usuario):
        conexion = ConexionMySQL.obtener()
        try:
            pedido = self.pedidos.obtener(id_pedido, conexion, bloquear=True)
            if not pedido or pedido["estado"] != "Creado":
                raise ValueError("Solo se puede procesar un pedido creado.")
            producto = self.productos.obtener(pedido["id_producto"], conexion, bloquear=True)
            if producto["stock"] < pedido["cantidad"]:
                raise ValueError("No existe stock suficiente para procesar el pedido.")

            cursor = conexion.cursor(dictionary=True)
            cursor.execute(
                "SELECT * FROM pasarelas_pago WHERE codigo=%s FOR UPDATE",
                (pedido["pasarela_codigo"],),
            )
            pasarela = cursor.fetchone()
            cursor.close()
            if not pasarela or not pasarela["habilitada"]:
                raise ValueError("La pasarela de pago se encuentra deshabilitada.")

            self._guardar_estado(pedido, producto, "PROCESAR", conexion, -int(pedido["cantidad"]))
            respuesta = crear_adaptador(pedido["pasarela_codigo"], registrada=True).procesar(
                pedido["total"], pedido["numero_pedido"]
            )
            if respuesta["estado"] != "APROBADO":
                raise ValueError("El pago fue rechazado.")

            nuevo_stock = int(producto["stock"]) - int(pedido["cantidad"])
            cursor = conexion.cursor()
            cursor.execute(
                "UPDATE productos SET stock=%s WHERE id_producto=%s",
                (nuevo_stock, producto["id_producto"]),
            )
            cursor.execute("UPDATE pedidos SET estado='Procesado' WHERE id_pedido=%s", (id_pedido,))
            cursor.execute(
                """
                INSERT INTO pagos (id_pedido, pasarela_codigo, referencia, estado, monto)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    id_pedido, pedido["pasarela_codigo"], respuesta["referencia"],
                    respuesta["estado"], pedido["total"],
                ),
            )
            cursor.close()
            self.pedidos.registrar_historial(
                id_pedido, "PROCESAR", "Pedido procesado y pago aprobado", id_usuario, conexion
            )

            producto_actual = dict(producto)
            producto_actual["stock"] = nuevo_stock
            observable = ProductoObservable()
            observable.agregar_observador(AlertaPorRol("Gerente", self.notificaciones))
            observable.agregar_observador(AlertaPorRol("Compras", self.notificaciones))
            observable.verificar(producto_actual, conexion)
            conexion.commit()
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def aplicar_descuento(self, id_pedido, id_usuario, porcentaje):
        porcentaje = Decimal(str(porcentaje))
        if not porcentaje.is_finite() or porcentaje < 0 or porcentaje > 100:
            raise ValueError("El descuento debe encontrarse entre 0 y 100.")
        conexion = ConexionMySQL.obtener()
        try:
            pedido = self.pedidos.obtener(id_pedido, conexion, bloquear=True)
            if not pedido or pedido["estado"] != "Creado":
                raise ValueError("El descuento solo se aplica a pedidos creados.")
            producto = self.productos.obtener(pedido["id_producto"], conexion, bloquear=True)
            self._guardar_estado(pedido, producto, "APLICAR_DESCUENTO", conexion)
            total = moneda(Decimal(str(pedido["subtotal"])) * (Decimal("1") - porcentaje / 100))
            cursor = conexion.cursor()
            cursor.execute(
                "UPDATE pedidos SET descuento_porcentaje=%s, total=%s WHERE id_pedido=%s",
                (porcentaje, total, id_pedido),
            )
            cursor.close()
            self.pedidos.registrar_historial(
                id_pedido,
                "APLICAR_DESCUENTO",
                f"Descuento de {porcentaje}% aplicado",
                id_usuario,
                conexion,
            )
            conexion.commit()
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def cancelar(self, id_pedido, id_usuario):
        conexion = ConexionMySQL.obtener()
        try:
            pedido = self.pedidos.obtener(id_pedido, conexion, bloquear=True)
            if not pedido or pedido["estado"] == "Cancelado":
                raise ValueError("El pedido ya está cancelado o no existe.")
            if pedido["estado"] == "Procesado":
                raise ValueError("El pedido ya fue procesado y pagado; no se puede cancelar.")
            producto = self.productos.obtener(pedido["id_producto"], conexion, bloquear=True)
            self._guardar_estado(pedido, producto, "CANCELAR", conexion)
            cursor = conexion.cursor()
            cursor.execute("UPDATE pedidos SET estado='Cancelado' WHERE id_pedido=%s", (id_pedido,))
            cursor.close()
            self.pedidos.registrar_historial(
                id_pedido, "CANCELAR", "Pedido cancelado", id_usuario, conexion
            )
            conexion.commit()
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def deshacer(self, id_pedido, id_usuario):
        conexion = ConexionMySQL.obtener()
        try:
            pedido = self.pedidos.obtener(id_pedido, conexion, bloquear=True)
            if not pedido:
                raise ValueError("Pedido no encontrado.")
            if pedido["estado"] == "Procesado":
                raise ValueError("El pedido ya fue procesado y pagado; no se pueden deshacer sus cambios.")
            producto = self.productos.obtener(pedido["id_producto"], conexion, bloquear=True)
            registro = self.pedidos.ultimo_memento(id_pedido, conexion)
            if not registro:
                raise ValueError("No existe un estado anterior disponible.")

            estado = registro["estado_json"]
            if isinstance(estado, str):
                estado = json.loads(estado)
            anterior = estado["pedido"]
            variacion = estado.get("variacion_stock")
            if variacion is None:
                # Compatibilidad con los mementos guardados antes de esta revisión.
                variacion = 0
                if registro["accion_origen"] == "PROCESAR":
                    variacion = -int(anterior["cantidad"])
                elif registro["accion_origen"] == "CANCELAR" and anterior["estado"] == "Procesado":
                    variacion = int(anterior["cantidad"])
            stock_restaurado = int(producto["stock"]) - int(variacion)
            if not 0 <= stock_restaurado <= 4294967295:
                raise ValueError("No se puede deshacer: el stock cambió en otras operaciones y no alcanza para restaurar este pedido.")
            cursor = conexion.cursor()
            cursor.execute(
                """
                UPDATE pedidos
                SET descuento_porcentaje=%s, total=%s, estado=%s, pasarela_codigo=%s
                WHERE id_pedido=%s
                """,
                (
                    anterior["descuento_porcentaje"], anterior["total"],
                    anterior["estado"], anterior["pasarela_codigo"], id_pedido,
                ),
            )
            cursor.execute(
                "UPDATE productos SET stock=%s WHERE id_producto=%s",
                (stock_restaurado, pedido["id_producto"]),
            )
            if anterior["estado"] == "Procesado":
                cursor.execute("UPDATE pagos SET estado='APROBADO' WHERE id_pedido=%s", (id_pedido,))
            else:
                cursor.execute("DELETE FROM pagos WHERE id_pedido=%s", (id_pedido,))
            cursor.execute(
                "UPDATE mementos_pedido SET restaurado=TRUE WHERE id_memento=%s",
                (registro["id_memento"],),
            )
            cursor.close()
            self.pedidos.registrar_historial(
                id_pedido,
                "DESHACER",
                f"Se restauró el estado anterior a {registro['accion_origen']}",
                id_usuario,
                conexion,
            )
            conexion.commit()
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

