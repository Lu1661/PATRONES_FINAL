import uuid
from abc import ABC, abstractmethod


class ProcesadorPago(ABC):
    """Interfaz común utilizada por el módulo de pedidos."""

    @abstractmethod
    def procesar(self, monto, descripcion):
        raise NotImplementedError


class ServicioPayPal:
    def cobrar_en_paypal(self, importe, concepto):
        return {"id": f"PP-{uuid.uuid4().hex[:10].upper()}", "resultado": "APROBADO"}


class ServicioYape:
    def enviar_cobro_yape(self, soles, detalle):
        return f"YP-{uuid.uuid4().hex[:10].upper()}"


class ServicioPlin:
    def transferir_por_plin(self, cantidad, mensaje):
        return (True, f"PL-{uuid.uuid4().hex[:10].upper()}")


class AdaptadorPayPal(ProcesadorPago):
    def __init__(self, servicio=None):
        self.servicio = servicio or ServicioPayPal()

    def procesar(self, monto, descripcion):
        respuesta = self.servicio.cobrar_en_paypal(monto, descripcion)
        return {"referencia": respuesta["id"], "estado": respuesta["resultado"]}


class AdaptadorYape(ProcesadorPago):
    def __init__(self, servicio=None):
        self.servicio = servicio or ServicioYape()

    def procesar(self, monto, descripcion):
        referencia = self.servicio.enviar_cobro_yape(monto, descripcion)
        return {"referencia": referencia, "estado": "APROBADO"}


class AdaptadorPlin(ProcesadorPago):
    def __init__(self, servicio=None):
        self.servicio = servicio or ServicioPlin()

    def procesar(self, monto, descripcion):
        aprobado, referencia = self.servicio.transferir_por_plin(monto, descripcion)
        return {"referencia": referencia, "estado": "APROBADO" if aprobado else "RECHAZADO"}


class ServicioPagoRegistrado:
    """Mismo entorno de demostración de los proveedores incluidos inicialmente."""
    def autorizar(self, codigo, importe, concepto):
        return {"operacion": f"{codigo}-{uuid.uuid4().hex[:10].upper()}", "aprobado": True}


class AdaptadorPasarelaRegistrada(ProcesadorPago):
    def __init__(self, codigo, servicio=None):
        self.codigo = codigo
        self.servicio = servicio or ServicioPagoRegistrado()

    def procesar(self, monto, descripcion):
        respuesta = self.servicio.autorizar(self.codigo, monto, descripcion)
        return {"referencia": respuesta["operacion"], "estado": "APROBADO" if respuesta["aprobado"] else "RECHAZADO"}


def crear_adaptador(codigo, registrada=False):
    adaptadores = {
        "PAYPAL": AdaptadorPayPal,
        "YAPE": AdaptadorYape,
        "PLIN": AdaptadorPlin,
    }
    clase = adaptadores.get(codigo)
    if not clase:
        if registrada:
            return AdaptadorPasarelaRegistrada(codigo)
        raise ValueError("La pasarela seleccionada no está disponible.")
    return clase()

