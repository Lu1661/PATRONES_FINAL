import re
from decimal import Decimal

import pytest

from pruebas.integracion.test_revision_final import login, pedido, post, producto


@pytest.fixture(scope="module")
def app(app_mysql):
    app_mysql.config.update(TESTING=False, PROPAGATE_EXCEPTIONS=True)
    servicios = app_mysql.extensions["servicios"]
    servicios["productos"].crear_categoria("Pruebas")
    id_producto = producto(app_mysql, "QA-PAGINACION", stock=100)
    ordenes = [pedido(app_mysql, id_producto, 1) for _ in range(23)]
    for porcentaje in range(25):
        servicios["pedidos"].aplicar_descuento(ordenes[0], 1, porcentaje)
    for numero in range(65):
        servicios["notificaciones"].crear(id_producto, "Gerente", f"Aviso de revisión {numero:03d}")
        servicios["productos"].crear(dict(codigo=f"QA-AVISO-{numero:03d}", nombre=f"Equipo por reponer {numero:03d}", descripcion="Equipo temporal de oficina", categoria="Pruebas", precio_base=20, stock=1, stock_minimo=5))
    for numero in range(12):
        servicios["configuracion"].crear_pasarela(f"QA_PAGO_{numero:02d}", f"Pasarela de revisión {numero:02d}")
    app_mysql.config["PEDIDO_REVISION"] = ordenes[0]
    yield app_mysql


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.mark.parametrize("ruta", ["/catalogo", "/inventario", "/pedidos", "/configuracion"])
def test_listados_muestran_diez_y_permiten_segunda_pagina(client, ruta):
    login(client)
    primera = client.get(ruta)
    segunda = client.get(ruta, query_string={"pagina": 2})
    assert primera.status_code == segunda.status_code == 200
    assert "Página 1 de" in primera.text and "Página 2 de" in segunda.text
    if ruta == "/catalogo":
        assert primera.text.count("<article>") == segunda.text.count("<article>") == 10
    elif ruta == "/configuracion":
        assert primera.text.count('class="fila-configuracion"') == 10
        assert 0 < segunda.text.count('class="fila-configuracion"') <= 10
    else:
        assert primera.text.count("<tr>") - 1 == segunda.text.count("<tr>") - 1 == 10
    if ruta == "/inventario":
        codigos = lambda html: re.findall(r"<td><b>([^<]+)</b></td>", html)
        assert not set(codigos(primera.text)) & set(codigos(segunda.text))


def test_alertas_accesibles_mas_alla_de_cincuenta(app, client):
    login(client, "gerente", "TechSolutions#Ger26!")
    assert len(app.extensions["servicios"]["notificaciones"].listar_por_rol("Gerente")) >= 65
    primera = client.get("/alertas")
    activas = app.extensions["servicios"]["notificaciones"].listar_stock_bajo("Gerente")
    assert len(activas) >= 65
    ultima = client.get(f"/alertas?pagina={(len(activas) + 9) // 10}")
    assert primera.text.count('<article class="') == 10
    assert 0 < ultima.text.count('<article class="') <= 10
    assert activas[-1]["codigo"] in ultima.text


def test_historial_pedido_paginado_conserva_identificador(app, client):
    login(client)
    id_pedido = app.config["PEDIDO_REVISION"]
    respuesta = client.get(f"/pedidos/{id_pedido}?pagina=2")
    assert respuesta.text.count("<article>") == 10
    assert f'/pedidos/{id_pedido}?pagina=3' in respuesta.text
    assert "Página 2 de 3" in respuesta.text


def test_reportes_paginan_detalle_y_conservan_totales_y_fechas(app, client):
    login(client, "gerente", "TechSolutions#Ger26!")
    completo = app.extensions["servicios"]["reportes"].generar_para({"rol": "Gerente"}, "2000-01-01", "2100-01-01")
    assert len(completo["detalle"]) > 20
    for pagina in (1, 2):
        respuesta = client.get("/reportes", query_string={"desde": "2000-01-01", "hasta": "2100-01-01", "pagina": pagina})
        assert respuesta.text.count("<tr>") - 1 == 10
        assert f'<strong>{completo["resumen"]["cantidad_pedidos"]}</strong>' in respuesta.text
        assert f'S/ {completo["resumen"]["ventas"]:.2f}' in respuesta.text
        assert "desde=2000-01-01" in respuesta.text and "hasta=2100-01-01" in respuesta.text


def test_busqueda_catalogo_paginada_conserva_ampersand(client):
    login(client)
    respuesta = client.get("/catalogo?buscar=A%26B&pagina=999")
    assert respuesta.status_code == 200
    assert "No se encontraron productos." in respuesta.text
    assert 'value="A&amp;B"' in respuesta.text


def test_nueva_pasarela_se_registra_y_procesa_pago(app, client):
    login(client)
    respuesta = post(client, "/configuracion", {"accion": "nueva_pasarela", "codigo": "mercado_qa", "nombre": "Mercado de revisión", "habilitada": "1"})
    assert respuesta.status_code == 200 and "Pasarela de pago agregada." in respuesta.text
    assert 'value="MERCADO_QA"' in client.get("/pedidos").text
    id_producto = producto(app, "QA-NUEVA-PASARELA", stock=20)
    id_pedido = pedido(app, id_producto, 2, "MERCADO_QA")
    servicio = app.extensions["servicios"]["pedidos"]
    servicio.procesar(id_pedido, 1)
    assert servicio.obtener(id_pedido)["estado"] == "Procesado"
    assert servicio.productos.obtener(id_producto)["stock"] == 18
    from aplicacion.persistencia.conexion.conexion_mysql import ConexionMySQL
    cursor = ConexionMySQL.obtener().cursor(dictionary=True)
    cursor.execute("SELECT estado,referencia FROM pagos WHERE id_pedido=%s", (id_pedido,))
    pago = cursor.fetchone(); cursor.close()
    assert pago["estado"] == "APROBADO" and pago["referencia"].startswith("MERCADO_QA-")


def test_nueva_pasarela_desactivada_impide_procesamiento(app):
    servicio = app.extensions["servicios"]["configuracion"]
    servicio.crear_pasarela("BLOQUEO_QA", "Pago para revisión de bloqueo")
    id_producto = producto(app, "QA-PASARELA-BAJA", stock=20)
    id_pedido = pedido(app, id_producto, 2, "BLOQUEO_QA")
    servicio.cambiar_pasarela("BLOQUEO_QA", False)
    with pytest.raises(ValueError, match="deshabilitada"):
        app.extensions["servicios"]["pedidos"].procesar(id_pedido, 1)
    assert app.extensions["servicios"]["pedidos"].obtener(id_pedido)["estado"] == "Creado"
    assert app.extensions["servicios"]["productos"].repositorio.obtener(id_producto)["stock"] == 20


def test_pasarelas_rechazan_duplicados_y_datos_invalidos(app):
    servicio = app.extensions["servicios"]["configuracion"]
    for codigo, nombre in [("PAYPAL", "Otro pago"), ("NUEVO_QA", "PayPal"), ("PAYPAL", "Yape")]:
        with pytest.raises(ValueError, match="Ya existe"):
            servicio.crear_pasarela(codigo, nombre)
    for codigo, nombre in [("", "Pago"), ("1ABC", "Pago"), ("CON ESPACIO", "Pago"), ("VALIDO", ""), ("VALIDO", "x" * 61)]:
        with pytest.raises(ValueError): servicio.crear_pasarela(codigo, nombre)


@pytest.mark.parametrize("usuario,password", [("contador", "TechSolutions#Cont26!"), ("compras", "TechSolutions#Comp26!"), ("vendedor", "TechSolutions#Ven26!")], ids=["Contador", "Compras", "Vendedor"])
def test_roles_sin_configuracion_no_registran_pasarelas(client, usuario, password):
    login(client, usuario, password)
    assert post(client, "/configuracion", {"accion": "nueva_pasarela", "codigo": "NO_PERMITIDO", "nombre": "No permitida", "habilitada": "1"}).status_code == 403


def test_guardar_politica_solo_utiliza_valor_seleccionado(app, client):
    login(client)
    servicio = app.extensions["servicios"]["configuracion"]
    id_producto = producto(app, "QA-POLITICA-WEB")
    anterior = pedido(app, id_producto, 1)
    respuesta = post(client, "/configuracion", {"accion": "precio", "estrategia": "descuento", "porcentaje": "15", "factor": "no usar"})
    assert "Política de precios aplicada" in respuesta.text
    assert servicio.obtener()["precios"]["factor_dinamico"] == Decimal("1.100")
    id_nuevo = pedido(app, id_producto, 1)
    assert app.extensions["servicios"]["pedidos"].obtener(id_nuevo)["precio_unitario"] == Decimal("85.00")
    post(client, "/configuracion", {"accion": "precio", "estrategia": "dinamico", "factor": "1.250", "porcentaje": "no usar"})
    assert servicio.obtener()["precios"]["porcentaje_descuento"] == Decimal("15.00")
    assert app.extensions["servicios"]["pedidos"].obtener(pedido(app, id_producto, 1))["precio_unitario"] == Decimal("125.00")
    assert app.extensions["servicios"]["pedidos"].obtener(anterior)["precio_unitario"] == Decimal("100.00")
    assert app.extensions["servicios"]["pedidos"].obtener(id_nuevo)["precio_unitario"] == Decimal("85.00")


def test_pasarelas_y_precios_exigen_csrf(client):
    login(client)
    for accion in ("nueva_pasarela", "precio"):
        assert client.post("/configuracion", data={"accion": accion}).status_code == 400
