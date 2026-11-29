import re
from decimal import Decimal

import pytest

from pruebas.integracion.test_revision_final import login, post


@pytest.fixture(scope="module")
def app(app_mysql):
    app_mysql.config.update(TESTING=False, PROPAGATE_EXCEPTIONS=True)
    servicios = app_mysql.extensions["servicios"]
    servicios["productos"].crear_categoria("Pruebas")
    servicios["configuracion"].guardar_estrategia("estandar", 10, 1.1)
    ids = []
    for n in range(24):
        ids.append(servicios["productos"].crear(dict(codigo=f"QA-FIL-{n:02d}", nombre=f"Monitor Élite {n:02d}", descripcion="Equipo temporal", categoria="Pruebas", precio_base=100 + n, stock=0 if n == 0 else n, stock_minimo=6)))
    for n in range(24):
        identificador = servicios["pedidos"].crear(dict(cliente=f"Ángela Pérez {n:02d}", id_producto=ids[20 + n % 4], cantidad=1, pasarela_codigo="YAPE"), 1)
        if n % 3 == 1:
            servicios["pedidos"].procesar(identificador, 1)
        elif n % 3 == 2:
            servicios["pedidos"].cancelar(identificador, 1)
    app_mysql.config["PRODUCTOS_FILTROS"] = ids
    return app_mysql


@pytest.fixture
def client(app):
    return app.test_client()


def filas(respuesta):
    return re.findall(r"<tr>(.*?)</tr>", respuesta.text, re.S)[1:]


def test_pedidos_combinan_textos_total_estado_y_paginacion(app, client):
    login(client)
    filtros = dict(cliente="angela perez", producto="QA-FIL-2", total="120", total_op="mayor", estado="Creado")
    respuesta = client.get("/pedidos", query_string=filtros)
    esperados = [p for p in app.extensions["servicios"]["pedidos"].listar() if p["cliente"].startswith("Ángela") and p["total"] > Decimal("120") and p["estado"] == "Creado"]
    assert len(filas(respuesta)) == len(esperados) == 6
    for p in esperados:
        assert p["numero_pedido"] in respuesta.text
    respuesta = client.get("/pedidos", query_string={"cliente": "angela", "pagina": 2})
    assert len(filas(respuesta)) == 10 and "Página 2 de 3" in respuesta.text
    assert "cliente=angela" in respuesta.text
    assert all("Ángela Pérez" in f for f in filas(respuesta))


@pytest.mark.parametrize("operador,esperados", [("igual", 6), ("mayor", 6), ("menor", 12)])
def test_comparadores_importe_exactos(client, operador, esperados):
    login(client)
    respuesta = client.get("/pedidos", query_string=dict(cliente="angela", total="122", total_op=operador))
    assert f"{esperados} pedidos encontrados" in respuesta.text


def test_numero_y_producto_pueden_filtrarse_independientemente(app, client):
    login(client)
    pedido = next(p for p in app.extensions["servicios"]["pedidos"].listar() if p["cliente"].startswith("Ángela"))
    respuesta = client.get("/pedidos", query_string=dict(numero=pedido["numero_pedido"]))
    assert len(filas(respuesta)) == 1 and pedido["cliente"] in respuesta.text
    respuesta = client.get("/pedidos", query_string=dict(producto="monitor elite 23"))
    assert len(filas(respuesta)) == 6


def test_inventario_filtra_sobre_todas_las_paginas_y_combina_campos(client):
    login(client)
    respuesta = client.get("/inventario", query_string=dict(codigo="QA-FIL-", producto="monitor elite", stock="5", stock_op="menor", minimo="6", minimo_op="igual", estado="bajo"))
    assert "4 productos encontrados" in respuesta.text
    assert {re.search(r"<b>(.*?)</b>", fila).group(1) for fila in filas(respuesta)} == {f"QA-FIL-{n:02d}" for n in range(1, 5)}
    respuesta = client.get("/inventario", query_string=dict(codigo="QA-FIL-", pagina=2))
    assert len(filas(respuesta)) == 10 and "Página 2 de 3" in respuesta.text
    assert "codigo=QA-FIL-" in respuesta.text


def test_inventario_diferencia_agotado_bajo_y_disponible(client):
    login(client)
    agotado = client.get("/inventario?codigo=QA-FIL-&estado=sin_stock")
    assert "1 producto encontrado" in agotado.text and "QA-FIL-00" in agotado.text
    assert "Sin stock</span>" in agotado.text
    disponibles = client.get("/inventario?codigo=QA-FIL-&estado=disponible")
    assert "18 productos encontrados" in disponibles.text


def test_guardar_inventario_conserva_filtros_y_quita_productos_que_dejan_de_coincidir(app, client):
    login(client)
    id_producto = app.config["PRODUCTOS_FILTROS"][1]
    respuesta = post(client, "/inventario?codigo=QA-FIL-01&estado=bajo&pagina=1", dict(id_producto=id_producto, stock=6, stock_minimo=6))
    assert respuesta.request.args.get("codigo") == "QA-FIL-01"
    assert respuesta.request.args.get("estado") == "bajo"
    assert "0 productos encontrados" in respuesta.text
    assert "No se encontraron productos con estos filtros." in respuesta.text


@pytest.mark.parametrize("ruta,parametros", [
    ("/pedidos", {"total": "NaN"}), ("/pedidos", {"total": "abc"}),
    ("/pedidos", {"total": "10", "total_op": "otro"}), ("/pedidos", {"estado": "inexistente"}),
    ("/inventario", {"stock": "-1"}), ("/inventario", {"minimo": "1.5"}),
    ("/inventario", {"stock": "Infinity"}), ("/inventario", {"estado": "inexistente"}),
])
def test_filtros_invalidos_muestran_aviso_sin_error_tecnico(client, ruta, parametros):
    login(client)
    respuesta = client.get(ruta, query_string=parametros, headers={"X-Listado-Parcial": "1"})
    assert respuesta.status_code == 200 and 'class="error-filtros"' in respuesta.text
    assert "Traceback" not in respuesta.text and "<html" not in respuesta.text


@pytest.mark.parametrize("usuario,password", [("contador", "TechSolutions#Cont26!"), ("compras", "TechSolutions#Comp26!")])
def test_pedidos_parciales_respetan_permisos(client, usuario, password):
    login(client, usuario, password)
    assert client.get("/pedidos?cliente=angela", headers={"X-Listado-Parcial": "1"}).status_code == 403


def test_alertas_agotadas_rojas_y_bajas_amarillas_sin_duplicar(client):
    login(client)
    respuesta = client.get("/alertas")
    assert '<article class="sin-stock">' in respuesta.text and "QA-FIL-00" in respuesta.text
    assert '<article class="stock-bajo">' in respuesta.text
    assert respuesta.text.count("<article ") == 10
