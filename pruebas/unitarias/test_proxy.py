import pytest

from aplicacion.dominio.seguridad.proxy_reportes import ProxyReportes


class ReporteFalso:
    def generar(self, fecha_desde, fecha_hasta):
        return {"periodo": (fecha_desde, fecha_hasta)}


def test_proxy_permite_gerente_y_bloquea_vendedor():
    permitido = ProxyReportes(ReporteFalso(), {"rol": "Gerente"})
    assert permitido.generar("2026-01-01", "2026-12-31")["periodo"][0] == "2026-01-01"

    bloqueado = ProxyReportes(ReporteFalso(), {"rol": "Vendedor"})
    with pytest.raises(PermissionError):
        bloqueado.generar("2026-01-01", "2026-12-31")

