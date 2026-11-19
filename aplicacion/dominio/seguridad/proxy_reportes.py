class ServicioReportesReal:
    def __init__(self, repositorio):
        self.repositorio = repositorio

    def generar(self, fecha_desde, fecha_hasta):
        return {
            "resumen": self.repositorio.resumen(fecha_desde, fecha_hasta),
            "detalle": self.repositorio.detalle(fecha_desde, fecha_hasta),
        }


class ProxyReportes:
    ROLES_PERMITIDOS = {"Gerente", "Contador"}

    def __init__(self, servicio_real, usuario):
        self.servicio_real = servicio_real
        self.usuario = usuario

    def generar(self, fecha_desde, fecha_hasta):
        if not self.usuario or self.usuario.get("rol") not in self.ROLES_PERMITIDOS:
            raise PermissionError("Solo los roles Gerente y Contador pueden acceder al reporte completo.")
        return self.servicio_real.generar(fecha_desde, fecha_hasta)

