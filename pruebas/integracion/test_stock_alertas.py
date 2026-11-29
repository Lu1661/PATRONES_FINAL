import math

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


@pytest.mark.parametrize("usuario,password", [("admin", "TechSolutions#Admin26!"), ("gerente", "TechSolutions#Ger26!"), ("vendedor", "TechSolutions#Ven26!")])
def test_stock_uno_impide_pedir_dos_aunque_omitan_validacion_del_navegador(app, client, usuario, password):
    id_producto = producto(app, "QA-LIMITE-" + usuario, stock=1)
    servicio = app.extensions["servicios"]["pedidos"]
    cantidad_antes = len(servicio.listar())
    login(client, usuario, password)
    datos = dict(cliente="Cliente de validación", id_producto=id_producto, cantidad=2, pasarela_codigo="YAPE")
    respuesta = post(client, "/pedidos", datos)
    assert "Disponible: 1; solicitado: 2" in respuesta.text
    assert len(servicio.listar()) == cantidad_antes
    assert servicio.productos.obtener(id_producto)["stock"] == 1
    respuesta = post(client, "/pedidos", {**datos, "cantidad": 1})
    assert "Pedido creado y registrado" in respuesta.text
    assert len(servicio.listar()) == cantidad_antes + 1
    assert servicio.productos.obtener(id_producto)["stock"] == 1


def test_stock_cero_no_permite_crear_pedido(app):
    id_producto = producto(app, "QA-AGOTADO", stock=0)
    with pytest.raises(ValueError, match="Disponible: 0"):
        pedido(app, id_producto, 1)


def test_pago_revalida_stock_tras_otra_venta_y_no_genera_otro_pago(app):
    from aplicacion.persistencia.conexion.conexion_mysql import ConexionMySQL
    id_producto = producto(app, "QA-DOS-COMPRADORES", stock=1)
    servicio = app.extensions["servicios"]["pedidos"]
    primero, segundo = pedido(app, id_producto, 1), pedido(app, id_producto, 1)
    servicio.procesar(primero, 1)
    with pytest.raises(ValueError, match="stock suficiente"):
        servicio.procesar(segundo, 1)
    assert servicio.productos.obtener(id_producto)["stock"] == 0
    assert servicio.obtener(segundo)["estado"] == "Creado"
    assert len(servicio.historial(segundo)) == 1
    cursor = ConexionMySQL.obtener().cursor()
    cursor.execute("SELECT COUNT(*) FROM pagos WHERE id_pedido=%s", (segundo,))
    assert cursor.fetchone()[0] == 0
    cursor.close()


@pytest.mark.parametrize("usuario,password,rol", [("admin", "TechSolutions#Admin26!", "Administrador"), ("gerente", "TechSolutions#Ger26!", "Gerente"), ("compras", "TechSolutions#Comp26!", "Compras")])
def test_alertas_incluyen_todos_los_productos_bajo_minimo_y_paginan(app, client, usuario, password, rol):
    repo = app.extensions["servicios"]["notificaciones"]
    esperados = {p["id_producto"] for p in app.extensions["servicios"]["productos"].listar_todos() if p["stock"] < p["stock_minimo"]}
    alertas = repo.listar_stock_bajo(rol)
    assert {a["id_producto"] for a in alertas} == esperados
    assert len(alertas) == len(esperados) > 20
    login(client, usuario, password)
    for pagina in range(1, math.ceil(len(alertas) / 10) + 1):
        html = client.get(f"/alertas?pagina={pagina}").text
        tramo = alertas[(pagina - 1) * 10:pagina * 10]
        assert html.count('<article class="') == len(tramo)
        assert all(a["codigo"] in html for a in tramo)


def test_alertas_reflejan_umbral_actual_sin_duplicar_y_conservan_historial(app):
    servicios = app.extensions["servicios"]
    bajo = producto(app, "QA-ALERTA-ACTUAL", stock=2, minimo=5)
    igual = producto(app, "QA-ALERTA-IGUAL", stock=5, minimo=5)
    inactivo = producto(app, "QA-ALERTA-INACTIVO", stock=1, minimo=5)
    repo = servicios["notificaciones"]
    for _ in range(3):
        for rol in ("Gerente", "Compras"):
            repo.crear(bajo, rol, "Aviso histórico duplicado")
    repo.crear(igual, "Gerente", "Aviso antiguo ya resuelto")
    from aplicacion.persistencia.conexion.conexion_mysql import ConexionMySQL
    con = ConexionMySQL.obtener(); cursor = con.cursor()
    cursor.execute("UPDATE productos SET activo=FALSE WHERE id_producto=%s", (inactivo,))
    con.commit(); cursor.close()
    for rol in ("Administrador", "Gerente", "Compras"):
        activos = repo.listar_stock_bajo(rol)
        assert sum(a["id_producto"] == bajo for a in activos) == 1
        assert all(a["id_producto"] not in (igual, inactivo) for a in activos)
    servicios["productos"].actualizar_inventario(bajo, 5, 5)
    assert all(a["id_producto"] != bajo for a in repo.listar_stock_bajo("Gerente"))
    assert len([a for a in repo.listar_por_rol("Administrador") if a["id_producto"] == bajo]) == 6
    servicios["productos"].actualizar_inventario(bajo, 5, 6)
    assert any(a["id_producto"] == bajo for a in repo.listar_stock_bajo("Gerente"))


@pytest.mark.parametrize("rol", ["Contador", "Vendedor"])
def test_alertas_actuales_no_amplian_permisos(rol, app):
    with pytest.raises(PermissionError):
        app.extensions["servicios"]["notificaciones"].listar_stock_bajo(rol)
