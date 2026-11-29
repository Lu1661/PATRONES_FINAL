from decimal import Decimal

from aplicacion.dominio.catalogo.iterador_catalogo import CatalogoProductos
from aplicacion.dominio.inventario.alertas_stock import AlertaPorRol, ProductoObservable
from aplicacion.persistencia.conexion.conexion_mysql import ConexionMySQL


class ServicioProductos:
    def __init__(self, repositorio, notificaciones=None):
        self.repositorio = repositorio
        self.notificaciones = notificaciones

    def catalogo(self, texto, pagina, por_pagina=10):
        productos = self.repositorio.listar(texto)
        return CatalogoProductos(productos).obtener_pagina(pagina, por_pagina)

    def listar_todos(self):
        return list(CatalogoProductos(self.repositorio.listar()))

    def listar_categorias(self):
        return self.repositorio.listar_categorias()

    def crear_categoria(self, nombre):
        nombre = " ".join(str(nombre or "").split())
        if not nombre or len(nombre) > 60:
            raise ValueError("Ingresa una categoría de entre 1 y 60 caracteres.")
        return self.repositorio.guardar_categoria(nombre)

    def crear(self, datos):
        requeridos = ["codigo", "nombre", "descripcion", "categoria"]
        if any(not str(datos.get(campo, "")).strip() for campo in requeridos):
            raise ValueError("Complete los datos obligatorios del producto.")

        datos = dict(datos)
        datos["codigo"] = datos["codigo"].strip().upper()
        for campo, limite in [("codigo", 25), ("nombre", 120), ("descripcion", 255), ("categoria", 60)]:
            datos[campo] = datos[campo].strip()
            if len(datos[campo]) > limite:
                raise ValueError(f"El campo {campo} admite hasta {limite} caracteres.")
        datos["precio_base"] = Decimal(str(datos["precio_base"]))
        datos["stock"] = int(datos["stock"])
        datos["stock_minimo"] = int(datos["stock_minimo"])
        if (not datos["precio_base"].is_finite() or not Decimal("0.01") <= datos["precio_base"] <= Decimal("9999999999.99")
                or not 0 <= datos["stock"] <= 4294967295 or not 0 <= datos["stock_minimo"] <= 4294967295):
            raise ValueError("Precio y cantidades deben contener valores válidos.")
        categorias = self.listar_categorias()
        categoria = next((item["nombre"] for item in categorias if item["nombre"].casefold() == datos["categoria"].casefold()), None)
        if not categoria:
            raise ValueError("Selecciona una categoría de la lista o agrégala primero.")
        datos["categoria"] = categoria
        return self.repositorio.guardar(datos)

    def actualizar_inventario(self, id_producto, stock, stock_minimo):
        stock = int(stock)
        stock_minimo = int(stock_minimo)
        if not 0 <= stock <= 4294967295 or not 0 <= stock_minimo <= 4294967295:
            raise ValueError("El stock y el mínimo deben ser cantidades válidas, sin valores negativos.")
        conexion = ConexionMySQL.obtener()
        try:
            anterior = self.repositorio.obtener(id_producto, conexion, bloquear=True)
            if not anterior:
                raise ValueError("Producto no encontrado.")
            self.repositorio.actualizar_inventario(id_producto, stock, stock_minimo, conexion)
            if self.notificaciones and (stock != anterior["stock"] or stock_minimo != anterior["stock_minimo"]):
                actual = {**anterior, "stock": stock, "stock_minimo": stock_minimo}
                observable = ProductoObservable()
                for rol in ("Gerente", "Compras"):
                    observable.agregar_observador(AlertaPorRol(rol, self.notificaciones))
                observable.verificar(actual, conexion)
            conexion.commit()
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

