from aplicacion.dominio.seguridad.proxy_reportes import ProxyReportes, ServicioReportesReal


class ServicioReportes:
    def __init__(self, repositorio):
        self.repositorio = repositorio

    def generar_para(self, usuario, fecha_desde, fecha_hasta):
        real = ServicioReportesReal(self.repositorio)
        return ProxyReportes(real, usuario).generar(fecha_desde, fecha_hasta)

    def indicadores_inicio(self):
        return self.repositorio.indicadores_inicio()

