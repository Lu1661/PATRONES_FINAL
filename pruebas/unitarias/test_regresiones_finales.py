from unittest.mock import Mock

import pytest

from aplicacion.dominio.catalogo.iterador_catalogo import CatalogoProductos
from aplicacion.dominio.pedidos.comandos_pedido import ComandoCrearPedido, InvocadorPedidos
from aplicacion.dominio.seguridad.proxy_reportes import ProxyReportes


def test_proxy_no_construye_reporte_para_usuario_rechazado():
    fabrica = Mock()
    proxy = ProxyReportes(None, {"rol": "Vendedor"}, fabrica=fabrica)
    with pytest.raises(PermissionError):
        proxy.generar("2026-01-01", "2026-12-31")
    fabrica.assert_not_called()


def test_proxy_construye_reporte_al_primer_acceso_autorizado():
    real = Mock()
    real.generar.return_value = {"resumen": {"ventas": 100}}
    fabrica = Mock(return_value=real)
    proxy = ProxyReportes(None, {"rol": "Contador"}, fabrica=fabrica)
    fabrica.assert_not_called()
    assert proxy.generar("2026-01-01", "2026-12-31")["resumen"]["ventas"] == 100
    proxy.generar("2026-01-01", "2026-12-31")
    fabrica.assert_called_once_with()
    assert real.generar.call_count == 2  # Consulta datos actuales; no guarda resultados en caché.


def test_creacion_de_pedido_usa_comando_y_devuelve_identificador():
    servicio = Mock()
    servicio.crear.return_value = 42
    datos = {"cliente": "Ana", "id_producto": 1, "cantidad": 2, "pasarela_codigo": "YAPE"}
    comando = ComandoCrearPedido(servicio, datos, 3)
    assert InvocadorPedidos().ejecutar(comando) == 42
    servicio.crear.assert_called_once_with(datos, 3)
    assert comando.id_pedido == 42


def test_catalogo_normaliza_pagina_sin_perder_ultimo_producto():
    resultado = CatalogoProductos(list(range(9))).obtener_pagina(999, 8)
    assert resultado["pagina"] == 2
    assert resultado["elementos"] == [8]
