from decimal import Decimal, InvalidOperation
import unicodedata


FILTROS_PEDIDOS = ("numero", "cliente", "producto", "total", "total_op", "estado")
FILTROS_INVENTARIO = ("codigo", "producto", "stock", "stock_op", "minimo", "minimo_op", "estado")


def _texto(valor):
    return "".join(c for c in unicodedata.normalize("NFD", str(valor or "")) if not unicodedata.combining(c)).casefold().strip()


def _comparacion(filtros, campo, etiqueta):
    valor = str(filtros.get(campo, "")).strip()
    if not valor:
        return lambda _: True
    operador = filtros.get(campo + "_op", "igual") or "igual"
    if operador not in {"igual", "mayor", "menor"}:
        raise ValueError(f"Selecciona una comparación válida para {etiqueta}.")
    try:
        numero = Decimal(valor)
    except InvalidOperation:
        raise ValueError(f"Ingresa un valor numérico válido para {etiqueta}.") from None
    if not numero.is_finite() or numero < 0:
        raise ValueError(f"Ingresa un valor numérico válido para {etiqueta}.")
    if campo in {"stock", "minimo"} and numero != numero.to_integral_value():
        raise ValueError(f"Ingresa un número entero para {etiqueta}.")
    if operador == "mayor":
        return lambda actual: Decimal(str(actual)) > numero
    if operador == "menor":
        return lambda actual: Decimal(str(actual)) < numero
    return lambda actual: Decimal(str(actual)) == numero


def estado_inventario(producto):
    if producto["stock"] == 0:
        return "sin_stock"
    return "bajo" if producto["stock"] < producto["stock_minimo"] else "disponible"


def filtrar_pedidos(pedidos, filtros):
    estado = filtros.get("estado", "")
    if estado not in {"", "Creado", "Procesado", "Cancelado"}:
        raise ValueError("Selecciona un estado de pedido válido.")
    total = _comparacion(filtros, "total", "Total")
    numero, cliente, producto = (_texto(filtros.get(c, "")) for c in ("numero", "cliente", "producto"))
    return [p for p in pedidos if
            numero in _texto(p["numero_pedido"]) and cliente in _texto(p["cliente"]) and
            producto in _texto(str(p.get("producto_codigo", "")) + " " + p["producto"]) and
            total(p["total"]) and (not estado or p["estado"] == estado)]


def filtrar_inventario(productos, filtros):
    estado = filtros.get("estado", "")
    if estado not in {"", "disponible", "bajo", "sin_stock"}:
        raise ValueError("Selecciona un estado de inventario válido.")
    stock = _comparacion(filtros, "stock", "Stock")
    minimo = _comparacion(filtros, "minimo", "Mínimo")
    codigo, nombre = (_texto(filtros.get(c, "")) for c in ("codigo", "producto"))
    return [p for p in productos if codigo in _texto(p["codigo"]) and nombre in _texto(p["nombre"]) and
            stock(p["stock"]) and minimo(p["stock_minimo"]) and
            (not estado or estado_inventario(p) == estado)]
