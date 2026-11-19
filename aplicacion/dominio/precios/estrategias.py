from abc import ABC, abstractmethod
from decimal import Decimal, ROUND_HALF_UP


def redondear(valor):
    return Decimal(str(valor)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


class EstrategiaPrecio(ABC):
    @abstractmethod
    def calcular(self, precio_base):
        raise NotImplementedError


class PrecioEstandar(EstrategiaPrecio):
    def calcular(self, precio_base):
        return redondear(precio_base)


class PrecioConDescuento(EstrategiaPrecio):
    def __init__(self, porcentaje):
        self.porcentaje = Decimal(str(porcentaje))

    def calcular(self, precio_base):
        factor = Decimal("1") - self.porcentaje / Decimal("100")
        return redondear(Decimal(str(precio_base)) * factor)


class PrecioDinamico(EstrategiaPrecio):
    def __init__(self, factor):
        self.factor = Decimal(str(factor))

    def calcular(self, precio_base):
        return redondear(Decimal(str(precio_base)) * self.factor)


def crear_estrategia(configuracion):
    codigo = configuracion["estrategia"]
    if codigo == "descuento":
        return PrecioConDescuento(configuracion["porcentaje_descuento"])
    if codigo == "dinamico":
        return PrecioDinamico(configuracion["factor_dinamico"])
    return PrecioEstandar()

