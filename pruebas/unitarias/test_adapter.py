from aplicacion.dominio.pagos.pasarelas import crear_adaptador


def test_adapter_unifica_las_tres_pasarelas():
    for codigo in ("PAYPAL", "YAPE", "PLIN"):
        respuesta = crear_adaptador(codigo).procesar(100, "PED-000001")
        assert respuesta["estado"] == "APROBADO"
        assert respuesta["referencia"]

