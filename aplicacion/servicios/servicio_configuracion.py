from decimal import Decimal
import re


class ServicioConfiguracion:
    def __init__(self, repositorio):
        self.repositorio = repositorio

    def obtener(self):
        return {
            "pasarelas": self.repositorio.listar_pasarelas(),
            "precios": self.repositorio.obtener_precio(),
        }

    def cambiar_pasarela(self, codigo, habilitada):
        if not self.repositorio.obtener_pasarela(codigo):
            raise ValueError("Pasarela no válida.")
        self.repositorio.cambiar_pasarela(codigo, habilitada)

    def crear_pasarela(self, codigo, nombre, habilitada=True):
        codigo = str(codigo or "").strip().upper()
        nombre = " ".join(str(nombre or "").split())
        if not re.fullmatch(r"[A-Z][A-Z0-9_-]{1,19}", codigo):
            raise ValueError("El código debe tener de 2 a 20 caracteres: letras, números, guion o guion bajo; debe empezar con una letra.")
        if not nombre or len(nombre) > 60:
            raise ValueError("El nombre debe tener entre 1 y 60 caracteres.")
        self.repositorio.crear_pasarela(codigo, nombre, habilitada)
        return codigo

    def guardar_estrategia(self, estrategia, porcentaje, factor):
        if estrategia not in {"estandar", "descuento", "dinamico"}:
            raise ValueError("Estrategia no válida.")
        porcentaje = Decimal(str(porcentaje))
        factor = Decimal(str(factor))
        if not porcentaje.is_finite() or porcentaje < 0 or porcentaje > 100:
            raise ValueError("El porcentaje debe encontrarse entre 0 y 100.")
        if not factor.is_finite() or not Decimal("0.001") <= factor <= Decimal("999.999"):
            raise ValueError("El factor dinámico debe estar entre 0.001 y 999.999.")
        self.repositorio.guardar_precio(estrategia, porcentaje, factor)

