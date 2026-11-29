import re

import pytest

from pruebas.integracion.test_revision_final import login, pedido, post, producto


@pytest.fixture(scope="module")
def app(app_mysql):
    app_mysql.config.update(TESTING=False, PROPAGATE_EXCEPTIONS=True)
    app_mysql.extensions["servicios"]["productos"].crear_categoria("Pruebas")
    return app_mysql


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.mark.parametrize("usuario,password,permitidos", [
    ("admin", "TechSolutions#Admin26!", {"resumen", "configuracion", "catalogo", "inventario", "pedidos", "reportes", "alertas"}),
    ("gerente", "TechSolutions#Ger26!", {"resumen", "configuracion", "catalogo", "inventario", "pedidos", "reportes", "alertas"}),
    ("contador", "TechSolutions#Cont26!", {"resumen", "catalogo", "reportes"}),
    ("compras", "TechSolutions#Comp26!", {"resumen", "catalogo", "inventario", "alertas"}),
    ("vendedor", "TechSolutions#Ven26!", {"resumen", "catalogo", "pedidos"}),
])
def test_menu_rutas_y_acciones_respetan_permisos(app, client, usuario, password, permitidos):
    login(client, usuario, password)
    menu = re.search(r'<nav aria-label="Menú principal">(.*?)</nav>', client.get("/resumen").text, re.S).group(1)
    assert set(re.findall(r'href="/([a-z]+)"', menu)) == permitidos
    for modulo in {"resumen", "configuracion", "catalogo", "inventario", "pedidos", "reportes", "alertas"}:
        assert client.get("/" + modulo).status_code == (200 if modulo in permitidos else 403)

    id_producto = producto(app, "QA-PERMISOS-" + usuario, stock=20)
    servicio = app.extensions["servicios"]["pedidos"]
    id_pedido = pedido(app, id_producto, 1)
    if "pedidos" not in permitidos:
        antes = servicio.obtener(id_pedido)
        assert client.get(f"/pedidos/{id_pedido}").status_code == 403
        assert post(client, "/pedidos", dict(cliente="Bloqueado", id_producto=id_producto, cantidad=1, pasarela_codigo="YAPE")).status_code == 403
        for accion in ("descuento", "procesar", "cancelar", "deshacer"):
            assert post(client, f"/pedidos/{id_pedido}/accion", dict(accion=accion, porcentaje=10)).status_code == 403
        assert servicio.obtener(id_pedido) == antes
        assert len(servicio.historial(id_pedido)) == 1
        assert servicio.productos.obtener(id_producto)["stock"] == 20
    else:
        respuesta = post(client, "/pedidos", dict(cliente="Pedido permitido " + usuario, id_producto=id_producto, cantidad=1, pasarela_codigo="YAPE"))
        assert "Pedido creado y registrado" in respuesta.text
        for accion in ("descuento", "deshacer", "procesar"):
            assert "alerta error" not in post(client, f"/pedidos/{id_pedido}/accion", dict(accion=accion, porcentaje=10)).text
        assert servicio.obtener(id_pedido)["estado"] == "Procesado"
        assert servicio.productos.obtener(id_producto)["stock"] == 19

    if "configuracion" not in permitidos:
        for datos in (dict(accion="precio", estrategia="descuento", porcentaje=50), dict(accion="pasarela", codigo="YAPE", habilitada="0"), dict(accion="nueva_pasarela", codigo="NO_PERMITIDA", nombre="No permitida", habilitada="1")):
            assert post(client, "/configuracion", datos).status_code == 403
    if "inventario" not in permitidos:
        assert post(client, "/inventario", dict(id_producto=id_producto, stock=999, stock_minimo=5)).status_code == 403
    if usuario in ("contador", "vendedor"):
        assert post(client, "/catalogo/crear", {}).status_code == 403
        assert post(client, "/catalogo/categorias", dict(nombre="Sin permiso")).status_code == 403


@pytest.mark.parametrize("usuario,password", [("admin", "TechSolutions#Admin26!"), ("gerente", "TechSolutions#Ger26!")])
def test_acceso_total_configuracion_y_reportes(app, client, usuario, password):
    login(client, usuario, password)
    codigo = "QA_TOTAL_" + usuario.upper()
    assert "Pasarela de pago agregada" in post(client, "/configuracion", dict(accion="nueva_pasarela", codigo=codigo, nombre="Pago " + usuario, habilitada="1")).text
    assert "Estado de la pasarela actualizado" in post(client, "/configuracion", dict(accion="pasarela", codigo=codigo, habilitada="0")).text
    assert "Política de precios aplicada" in post(client, "/configuracion", dict(accion="precio", estrategia="descuento", porcentaje=12)).text
    reporte = app.extensions["servicios"]["reportes"].generar_para({"rol": "Administrador" if usuario == "admin" else "Gerente"}, "2000-01-01", "2100-01-01")
    assert "resumen" in reporte and "detalle" in reporte


def test_administrador_supervisa_alertas_de_ambos_roles(app, client):
    id_producto = producto(app, "QA-ALERTAS-ADMIN", stock=1)
    repo = app.extensions["servicios"]["notificaciones"]
    repo.crear(id_producto, "Gerente", "Aviso de Gerencia")
    repo.crear(id_producto, "Compras", "Aviso de Compras")
    login(client)
    html = client.get("/alertas").text
    assert "QA-ALERTAS-ADMIN" in html
    historicas = repo.listar_por_rol("Administrador")
    assert any(a["mensaje"] == "Aviso de Gerencia" for a in historicas)
    assert any(a["mensaje"] == "Aviso de Compras" for a in historicas)
    assert sum(a["id_producto"] == id_producto for a in repo.listar_stock_bajo("Administrador")) == 1
    assert all(aviso["rol_destino"] == "Compras" for aviso in repo.listar_por_rol("Compras"))


def test_agregar_categoria_es_primera_opcion_sin_seleccion_inicial(client):
    login(client)
    html = client.get("/catalogo").text
    selector = re.search(r'<select name="categoria".*?</select>', html, re.S).group()
    assert re.findall(r'<option value="([^"]*)"', selector)[0] == "__nueva_categoria__"
    assert '<option value="" selected>Seleccionar categoría</option>' in selector
