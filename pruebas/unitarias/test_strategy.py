from decimal import Decimal

from aplicacion.dominio.precios.estrategias import PrecioConDescuento, PrecioDinamico, PrecioEstandar


def test_strategy_calcula_tres_politicas_de_precio():
    assert PrecioEstandar().calcular(100) == Decimal("100.00")
    assert PrecioConDescuento(10).calcular(100) == Decimal("90.00")
    assert PrecioDinamico(1.2).calcular(100) == Decimal("120.00")

