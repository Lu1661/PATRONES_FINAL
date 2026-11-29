from datetime import date

from aplicacion.dominio.seguridad.proxy_reportes import ProxyReportes, ServicioReportesReal


class ServicioReportes:
    def __init__(self, repositorio):
        self.repositorio = repositorio

    def generar_para(self, usuario, fecha_desde, fecha_hasta):
        try:
            desde, hasta = date.fromisoformat(fecha_desde), date.fromisoformat(fecha_hasta)
        except (ValueError, TypeError):
            raise ValueError("Selecciona fechas válidas para el reporte.") from None
        if desde > hasta:
            raise ValueError("La fecha inicial no puede ser posterior a la fecha final.")
        return ProxyReportes(None, usuario, fabrica=lambda: ServicioReportesReal(self.repositorio)).generar(fecha_desde, fecha_hasta)

    def indicadores_inicio(self):
        return self.repositorio.indicadores_inicio()

