from decimal import Decimal


class ServicioConfiguracion:
    def __init__(self, repositorio):
        self.repositorio = repositorio

    def obtener(self):
        return {
            "pasarelas": self.repositorio.listar_pasarelas(),
            "precios": self.repositorio.obtener_precio(),
        }

    def cambiar_pasarela(self, codigo, habilitada):
        if codigo not in {"PAYPAL", "YAPE", "PLIN"}:
            raise ValueError("Pasarela no válida.")
        self.repositorio.cambiar_pasarela(codigo, habilitada)

    def guardar_estrategia(self, estrategia, porcentaje, factor):
        if estrategia not in {"estandar", "descuento", "dinamico"}:
            raise ValueError("Estrategia no válida.")
        porcentaje = Decimal(str(porcentaje))
        factor = Decimal(str(factor))
        if porcentaje < 0 or porcentaje > 100:
            raise ValueError("El porcentaje debe encontrarse entre 0 y 100.")
        if factor <= 0:
            raise ValueError("El factor dinámico debe ser mayor que cero.")
        self.repositorio.guardar_precio(estrategia, porcentaje, factor)

