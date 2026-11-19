from decimal import Decimal

from aplicacion.dominio.catalogo.iterador_catalogo import CatalogoProductos


class ServicioProductos:
    def __init__(self, repositorio):
        self.repositorio = repositorio

    def catalogo(self, texto, pagina, por_pagina=8):
        productos = self.repositorio.listar(texto)
        return CatalogoProductos(productos).obtener_pagina(pagina, por_pagina)

    def listar_todos(self):
        return list(CatalogoProductos(self.repositorio.listar()))

    def crear(self, datos):
        requeridos = ["codigo", "nombre", "descripcion", "categoria"]
        if any(not str(datos.get(campo, "")).strip() for campo in requeridos):
            raise ValueError("Complete los datos obligatorios del producto.")

        datos = dict(datos)
        datos["codigo"] = datos["codigo"].strip().upper()
        datos["precio_base"] = Decimal(str(datos["precio_base"]))
        datos["stock"] = int(datos["stock"])
        datos["stock_minimo"] = int(datos["stock_minimo"])
        if datos["precio_base"] <= 0 or datos["stock"] < 0 or datos["stock_minimo"] < 0:
            raise ValueError("Precio y cantidades deben contener valores válidos.")
        return self.repositorio.guardar(datos)

    def actualizar_inventario(self, id_producto, stock, stock_minimo):
        stock = int(stock)
        stock_minimo = int(stock_minimo)
        if stock < 0 or stock_minimo < 0:
            raise ValueError("El stock no puede ser negativo.")
        self.repositorio.actualizar_stock(id_producto, stock)
        self.repositorio.actualizar_stock_minimo(id_producto, stock_minimo)

