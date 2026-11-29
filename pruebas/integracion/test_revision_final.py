from datetime import date
from decimal import Decimal
import re
import pytest

@pytest.fixture(scope='module')
def app(app_mysql):
    app_mysql.config.update(TESTING=False, PROPAGATE_EXCEPTIONS=True)
    app_mysql.extensions['servicios']['productos'].crear_categoria('Pruebas')
    return app_mysql

@pytest.fixture
def client(app):
    return app.test_client()

def post(client,url,datos):
    with client.session_transaction() as session: token=session.get('csrf_token','')
    return client.post(url,data={**datos,'_csrf_token':token},follow_redirects=True)

def login(client,usuario='admin',password='TechSolutions#Admin26!'):
    client.get('/login')
    return post(client,'/login',dict(usuario=usuario,password=password))

def producto(app,codigo,stock=20,minimo=5,precio='100.00'):
    s=app.extensions['servicios']
    s['configuracion'].guardar_estrategia('estandar',10,1.1)
    for pasarela in ('PAYPAL','YAPE','PLIN'): s['configuracion'].cambiar_pasarela(pasarela,True)
    return s['productos'].crear(dict(codigo=codigo,nombre='Producto de revisión',descripcion='Dato temporal de prueba',categoria='Pruebas',precio_base=precio,stock=stock,stock_minimo=minimo))

def pedido(app,id_producto,cantidad=2,pasarela='YAPE'):
    return app.extensions['servicios']['pedidos'].crear(dict(cliente='Cliente de revisión',id_producto=id_producto,cantidad=cantidad,pasarela_codigo=pasarela),1)

def test_salud_y_rutas_publicas(client):
    assert client.get('/health').json=={'status':'ok'}
    assert client.get('/login').status_code==200
    assert client.get('/catalogo').status_code==302
    assert client.get('/no-existe').status_code==404

@pytest.mark.parametrize('usuario,password,rol,config,inventario,reportes,alertas,pedidos',[
    ('admin','TechSolutions#Admin26!','Administrador',200,200,200,200,200),
    ('gerente','TechSolutions#Ger26!','Gerente',200,200,200,200,200),
    ('contador','TechSolutions#Cont26!','Contador',403,403,200,403,403),
    ('compras','TechSolutions#Comp26!','Compras',403,200,403,200,403),
    ('vendedor','TechSolutions#Ven26!','Vendedor',403,403,403,403,200),
], ids=['Administrador','Gerente','Contador','Compras','Vendedor'])
def test_login_y_permisos(client,usuario,password,rol,config,inventario,reportes,alertas,pedidos):
    assert login(client,usuario,password).status_code==200
    with client.session_transaction() as sesion: assert sesion['usuario']['rol']==rol
    for ruta,estado in [('/resumen',200),('/catalogo',200),('/pedidos',pedidos),('/configuracion',config),('/inventario',inventario),('/reportes',reportes),('/alertas',alertas)]:
        assert client.get(ruta).status_code==estado,(rol,ruta)
    assert post(client,'/cerrar-sesion',{}).status_code==200
    assert client.get('/resumen').status_code==302

def test_csrf_y_cabeceras(client):
    r=client.get('/login')
    assert client.post('/login',data={'usuario':'admin','password':'incorrecta'}).status_code==400
    for k in ['Content-Security-Policy','X-Frame-Options','X-Content-Type-Options']: assert k in r.headers

def test_bloqueo_tres_intentos(client):
    client.get('/login')
    for restante in (2,1):
        r=post(client,'/login',dict(usuario='qa-bloqueo',password='incorrecta'))
        assert r.status_code==200 and f'Quedan {restante} intentos' in r.text
    r=post(client,'/login',dict(usuario='qa-bloqueo',password='incorrecta'))
    assert r.status_code==429 and 'data-contador-bloqueo' in r.text

def test_producto_alta_busqueda_y_rechazo_negativos(app,client):
    login(client)
    r=post(client,'/catalogo/crear',dict(codigo='QA-WEB',nombre='Artículo A&B',categoria='Pruebas',descripcion='Revisión temporal',precio_base='25.50',stock=4,stock_minimo=2))
    assert r.status_code==200 and 'Artículo A&amp;B' in client.get('/catalogo?buscar=QA-WEB').text
    with pytest.raises(ValueError):
        app.extensions['servicios']['productos'].crear(dict(codigo='QA-INVALIDO',nombre='N',categoria='C',descripcion='D',precio_base=-1,stock=0,stock_minimo=0))

def test_actualizar_inventario(app,client):
    idp=producto(app,'QA-STOCK')
    login(client)
    r=post(client,'/inventario',dict(id_producto=idp,stock=8,stock_minimo=10))
    actual=app.extensions['servicios']['productos'].repositorio.obtener(idp)
    assert r.status_code==200 and actual['stock']==8 and actual['stock_minimo']==10

@pytest.mark.parametrize('estrategia,esperado',[('estandar','100.00'),('descuento','90.00'),('dinamico','110.00')])
def test_estrategias_precio(app,estrategia,esperado):
    idp=producto(app,'QA-PRECIO-'+estrategia)
    app.extensions['servicios']['configuracion'].guardar_estrategia(estrategia,10,1.1)
    idpedido=pedido(app,idp)
    assert app.extensions['servicios']['pedidos'].obtener(idpedido)['precio_unitario']==Decimal(esperado)

@pytest.mark.parametrize('pasarela',['PAYPAL','YAPE','PLIN'])
def test_pago_stock_historial_y_bloqueo_posterior(app,pasarela):
    idp=producto(app,'QA-PAGO-'+pasarela)
    servicio=app.extensions['servicios']['pedidos']; idpedido=pedido(app,idp,pasarela=pasarela)
    servicio.aplicar_descuento(idpedido,1,10)
    assert servicio.obtener(idpedido)['total']==Decimal('180.00')
    servicio.procesar(idpedido,1)
    assert servicio.productos.obtener(idp)['stock']==18
    assert servicio.obtener(idpedido)['estado']=='Procesado'
    assert len(servicio.historial(idpedido))==3
    with pytest.raises(ValueError,match='procesado y pagado'): servicio.cancelar(idpedido,1)
    with pytest.raises(ValueError,match='procesado y pagado'): servicio.deshacer(idpedido,1)
    with pytest.raises(ValueError,match='pedidos creados'): servicio.aplicar_descuento(idpedido,1,20)
    assert servicio.productos.obtener(idp)['stock']==18
    assert servicio.obtener(idpedido)['estado']=='Procesado'
    assert servicio.obtener(idpedido)['total']==Decimal('180.00')
    assert len(servicio.historial(idpedido))==3

def test_pasarela_desactivada(app):
    idp=producto(app,'QA-PASARELA')
    app.extensions['servicios']['configuracion'].cambiar_pasarela('PLIN',False)
    with pytest.raises(ValueError,match='deshabilitada'): pedido(app,idp,pasarela='PLIN')
    app.extensions['servicios']['configuracion'].cambiar_pasarela('PLIN',True)

def test_pago_sin_stock_rollback(app):
    idp=producto(app,'QA-SIN-STOCK',stock=2)
    servicio=app.extensions['servicios']['pedidos']; idpedido=pedido(app,idp,cantidad=2)
    servicio.productos.actualizar_stock(idp,1)
    with pytest.raises(ValueError,match='stock suficiente'): servicio.procesar(idpedido,1)
    assert servicio.obtener(idpedido)['estado']=='Creado'
    assert servicio.productos.obtener(idp)['stock']==1
    assert len(servicio.historial(idpedido))==1

def test_observer_venta_notifica_ambos_roles(app,client):
    idp=producto(app,'QA-ALERTA',stock=6,minimo=5)
    servicio=app.extensions['servicios']['pedidos']; servicio.procesar(pedido(app,idp,2),1)
    for usuario,password in [('gerente','TechSolutions#Ger26!'),('compras','TechSolutions#Comp26!')]:
        login(client,usuario,password)
        rol = 'Gerente' if usuario == 'gerente' else 'Compras'
        repo = app.extensions['servicios']['notificaciones']
        assert any(a['id_producto'] == idp for a in repo.listar_por_rol(rol))
        actuales = repo.listar_stock_bajo(rol)
        pagina = next(i // 10 + 1 for i, a in enumerate(actuales) if a['id_producto'] == idp)
        assert 'QA-ALERTA' in client.get(f'/alertas?pagina={pagina}').text

def test_reportes_filtros_fechas(app,client):
    login(client,'gerente','TechSolutions#Ger26!')
    assert client.get('/reportes?desde=2000-01-01&hasta=2100-01-01').status_code==200
    r=client.get('/reportes?desde=1990-01-01&hasta=1990-01-02')
    assert 'No existen registros en el periodo.' in r.text

def test_paginacion_conserva_ampersand(client):
    login(client)
    r=client.get('/catalogo?buscar=A%26B')
    assert 'buscar=A%26B' in r.text

# Regresiones: expresan la conducta correcta esperada. No se ocultan con xfail.
def test_memento_preserva_ventas_de_otro_pedido(app):
    idp=producto(app,'QA-INTERCALADO',stock=20)
    servicio=app.extensions['servicios']['pedidos']
    a,b=pedido(app,idp,2),pedido(app,idp,3)
    servicio.cancelar(a,1); servicio.procesar(b,1); servicio.deshacer(a,1)
    assert servicio.productos.obtener(idp)['stock']==17
    assert servicio.obtener(a)['estado']=='Creado'

def test_actualizacion_inventario_atomica(app,monkeypatch):
    idp=producto(app,'QA-ATOMICO',stock=20)
    servicio=app.extensions['servicios']['productos']
    actualizar=servicio.repositorio.actualizar_inventario
    def falla(*args):
        actualizar(*args)
        raise RuntimeError('Fallo controlado después de actualizar el inventario')
    monkeypatch.setattr(servicio.repositorio,'actualizar_inventario',falla)
    with pytest.raises(RuntimeError): servicio.actualizar_inventario(idp,7,5)
    assert servicio.repositorio.obtener(idp)['stock']==20

def test_observer_ajuste_manual_genera_alertas(app,client):
    idp=producto(app,'QA-MANUAL',stock=20,minimo=5)
    app.extensions['servicios']['productos'].actualizar_inventario(idp,1,5)
    login(client,'gerente','TechSolutions#Ger26!')
    assert 'QA-MANUAL' in client.get('/alertas').text

def test_bloqueo_sigue_visible_al_recargar(client):
    client.get('/login')
    for _ in range(3): post(client,'/login',dict(usuario='qa-recarga',password='incorrecta'))
    assert 'data-contador-bloqueo' in client.get('/login').text

def test_pagina_fuera_de_rango_se_normaliza(app):
    catalogo=app.extensions['servicios']['productos'].catalogo('',999999)
    assert catalogo['pagina']<=catalogo['paginas']

def test_errores_sql_no_se_exponen_en_formulario(app,client):
    login(client)
    datos=dict(codigo='QA-DUPLICADO',nombre='Duplicado',categoria='Pruebas',descripcion='Temporal',precio_base=10,stock=1,stock_minimo=1)
    post(client,'/catalogo/crear',datos)
    r=post(client,'/catalogo/crear',datos)
    assert 'Duplicate entry' not in r.text and '23000' not in r.text

def test_registro_web_command_y_numeros_unicos(app,client):
    idp=producto(app,'QA-NUMERO')
    login(client)
    identificadores=[]
    for _ in range(2):
        r=post(client,'/pedidos',dict(cliente='Cliente web',id_producto=idp,cantidad=1,pasarela_codigo='YAPE'))
        assert r.status_code==200
        numero=re.search(r'PED-\d{6,}',r.text).group()
        identificadores.append(numero)
        assert 'CREAR' in r.text
    assert len(set(identificadores))==2

def test_memento_antiguo_preserva_otros_movimientos(app):
    import json
    from aplicacion.persistencia.conexion.conexion_mysql import ConexionMySQL
    idp=producto(app,'QA-LEGADO',stock=20)
    servicio=app.extensions['servicios']['pedidos']
    a,b=pedido(app,idp,2),pedido(app,idp,3)
    servicio.cancelar(a,1); servicio.procesar(b,1)
    con=ConexionMySQL.obtener(); cur=con.cursor(dictionary=True)
    cur.execute('SELECT id_memento,estado_json FROM mementos_pedido WHERE id_pedido=%s',(a,))
    memento=cur.fetchone(); estado=json.loads(memento['estado_json']); estado.pop('variacion_stock')
    cur.execute('UPDATE mementos_pedido SET estado_json=%s WHERE id_memento=%s',(json.dumps(estado),memento['id_memento']))
    con.commit(); cur.close()
    servicio.deshacer(a,1)
    assert servicio.productos.obtener(idp)['stock']==17

def test_pedido_pagado_bloquea_botones_y_solicitudes_directas(app,client):
    from aplicacion.persistencia.conexion.conexion_mysql import ConexionMySQL
    idp=producto(app,'QA-LIMITE-UNDO',stock=20)
    servicio=app.extensions['servicios']['pedidos']
    a=pedido(app,idp,2); servicio.procesar(a,1)
    login(client)
    html=client.get(f'/pedidos/{a}').text
    for accion in ('procesar','descuento','cancelar','deshacer'):
        formulario=re.search(r'name="accion" value="'+accion+r'"(.*?)</form>',html,re.S).group(1)
        assert re.search(r'<button[^>]*\bdisabled\b',formulario)
    for accion in ('cancelar','deshacer','descuento'):
        respuesta=post(client,f'/pedidos/{a}/accion',dict(accion=accion,porcentaje=50))
        assert respuesta.status_code==200 and 'alerta error' in respuesta.text
    assert servicio.productos.obtener(idp)['stock']==18
    assert servicio.obtener(a)['estado']=='Procesado'
    assert servicio.obtener(a)['total']==Decimal('200.00')
    assert len(servicio.historial(a))==2
    cur=ConexionMySQL.obtener().cursor(dictionary=True)
    cur.execute('SELECT estado,monto FROM pagos WHERE id_pedido=%s',(a,))
    assert cur.fetchone()==dict(estado='APROBADO',monto=Decimal('200.00'))
    cur.close()

def test_descuento_deshacer_no_repone_stock_ajeno(app):
    idp=producto(app,'QA-UNDO-DESCUENTO',stock=20)
    servicio=app.extensions['servicios']['pedidos']
    a=pedido(app,idp,2); servicio.aplicar_descuento(a,1,10)
    servicio.procesar(pedido(app,idp,3),1); servicio.deshacer(a,1)
    assert servicio.productos.obtener(idp)['stock']==17
    assert servicio.obtener(a)['total']==Decimal('200.00')

def test_fallo_observer_revierte_pago_y_stock(app,monkeypatch):
    idp=producto(app,'QA-ROLLBACK-PAGO',stock=6,minimo=5)
    servicio=app.extensions['servicios']['pedidos']; idpedido=pedido(app,idp,2)
    def falla(*_): raise RuntimeError('Fallo controlado al notificar')
    monkeypatch.setattr(servicio.notificaciones,'crear',falla)
    with pytest.raises(RuntimeError): servicio.procesar(idpedido,1)
    assert servicio.productos.obtener(idp)['stock']==6
    assert servicio.obtener(idpedido)['estado']=='Creado'
    assert len(servicio.historial(idpedido))==1

def test_precio_cero_se_informa_sin_error_sql(app):
    idp=producto(app,'QA-PRECIO-CERO')
    app.extensions['servicios']['configuracion'].guardar_estrategia('descuento',100,1)
    with pytest.raises(ValueError,match='política de precios'): pedido(app,idp)

@pytest.mark.parametrize('desde,hasta',[('incorrecta','2026-01-01'),('2026-12-31','2026-01-01')])
def test_fechas_invalidas_reporte_aviso_claro(client,desde,hasta):
    login(client,'gerente','TechSolutions#Ger26!')
    r=client.get('/reportes',query_string=dict(desde=desde,hasta=hasta))
    assert r.status_code==200 and 'alerta error' in r.text
    assert 'SQL' not in r.text and 'Traceback' not in r.text

@pytest.mark.parametrize('usuario,password',[('admin','TechSolutions#Admin26!'),('gerente','TechSolutions#Ger26!'),('compras','TechSolutions#Comp26!')], ids=['Administrador','Gerente','Compras'])
def test_crear_categoria_y_usarla_en_producto(app,client,usuario,password):
    login(client,usuario,password)
    nombre=f'Videoconferencia {usuario}'
    r=post(client,'/catalogo/categorias',dict(nombre=nombre))
    assert r.status_code==201 and r.json['creada']
    assert r.json['categoria']['nombre']==nombre
    assert any(c['nombre']==nombre for c in app.extensions['servicios']['productos'].listar_categorias())
    r=post(client,'/catalogo/crear',dict(codigo=f'QA-CAT-{usuario}',nombre='Equipo de videoconferencia',categoria=nombre,descripcion='Equipo para reuniones de oficina',precio_base=450,stock=2,stock_minimo=6))
    assert 'Producto registrado correctamente.' in r.text
    assert f'value="{nombre}"' in client.get('/catalogo').text

def test_categoria_duplicada_y_validaciones(app,client):
    login(client)
    primera=post(client,'/catalogo/categorias',dict(nombre='  Comunicaciones   unificadas  '))
    segunda=post(client,'/catalogo/categorias',dict(nombre='COMUNICACIONES UNIFICADAS'))
    assert primera.status_code==201 and primera.json['categoria']['nombre']=='Comunicaciones unificadas'
    assert segunda.status_code==200 and not segunda.json['creada']
    assert primera.json['categoria']['id_categoria']==segunda.json['categoria']['id_categoria']
    for nombre in ('   ','x'*61): assert post(client,'/catalogo/categorias',dict(nombre=nombre)).status_code==400
    with pytest.raises(ValueError,match='categoría de la lista'):
        app.extensions['servicios']['productos'].crear(dict(codigo='QA-CAT-INVALIDA',nombre='Producto',descripcion='Descripción',categoria='Categoría inexistente',precio_base=10,stock=2,stock_minimo=6))

@pytest.mark.parametrize('usuario,password',[('contador','TechSolutions#Cont26!'),('vendedor','TechSolutions#Ven26!')], ids=['Contador','Vendedor'])
def test_roles_solo_consulta_no_crean_categorias(client,usuario,password):
    login(client,usuario,password)
    assert post(client,'/catalogo/categorias',dict(nombre='No autorizada')).status_code==403
    catalogo=client.get('/catalogo?buscar=SSD')
    assert catalogo.status_code==200 and 'data-busqueda-catalogo' in catalogo.text
    assert 'data-selector-categoria' not in catalogo.text
    assert ('data-selector-producto' in client.get('/pedidos').text) == (usuario == 'vendedor')

def test_categorias_respetan_csrf(client):
    login(client)
    assert client.post('/catalogo/categorias',data={'nombre':'Sin token'}).status_code==400

def test_productos_agregados_tienen_stock_bajo_y_script_no_duplica(app):
    from pathlib import Path
    from aplicacion.persistencia.conexion.conexion_mysql import ConexionMySQL
    sql=(Path(__file__).resolve().parents[2]/'base_datos/04_categorias_y_productos.sql').read_text(encoding='utf-8')
    consulta=next(s for s in sql.split(';') if 'INSERT INTO productos' in s)
    codigos=re.findall(r"\('([A-Z]+-\d+)'",consulta)
    assert len(codigos)==30 and len(set(codigos))==30
    productos={p['codigo']:p for p in app.extensions['servicios']['productos'].listar_todos()}
    for codigo in codigos:
        assert 1<=productos[codigo]['stock']<=5
        assert productos[codigo]['stock']<productos[codigo]['stock_minimo']
    con=ConexionMySQL.obtener(); cur=con.cursor()
    cur.execute('SELECT COUNT(*) FROM productos'); antes=cur.fetchone()[0]
    cur.execute(consulta);con.commit()
    cur.execute('SELECT COUNT(*) FROM productos');assert cur.fetchone()[0]==antes
    cur.close()
