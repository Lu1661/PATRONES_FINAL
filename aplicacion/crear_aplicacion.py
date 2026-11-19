from flask import Flask, render_template, session

from aplicacion.configuracion.configuracion_entorno import ConfiguracionEntorno
from aplicacion.dependencias import construir_servicios
from aplicacion.presentacion.controladores.controlador_autenticacion import autenticacion_bp
from aplicacion.presentacion.controladores.controlador_catalogo import catalogo_bp
from aplicacion.presentacion.controladores.controlador_configuracion import configuracion_bp
from aplicacion.presentacion.controladores.controlador_inicio import inicio_bp
from aplicacion.presentacion.controladores.controlador_inventario import inventario_bp
from aplicacion.presentacion.controladores.controlador_notificaciones import notificaciones_bp
from aplicacion.presentacion.controladores.controlador_pedidos import pedidos_bp
from aplicacion.presentacion.controladores.controlador_reportes import reportes_bp


def crear_aplicacion(configuracion_pruebas=None):
    aplicacion = Flask(
        __name__,
        template_folder="presentacion/plantillas",
        static_folder="presentacion/recursos",
        static_url_path="/recursos",
    )
    aplicacion.config.from_object(ConfiguracionEntorno)
    if configuracion_pruebas:
        aplicacion.config.update(configuracion_pruebas)

    aplicacion.extensions["servicios"] = construir_servicios()
    aplicacion.register_blueprint(autenticacion_bp)
    aplicacion.register_blueprint(inicio_bp)
    aplicacion.register_blueprint(configuracion_bp)
    aplicacion.register_blueprint(catalogo_bp)
    aplicacion.register_blueprint(inventario_bp)
    aplicacion.register_blueprint(pedidos_bp)
    aplicacion.register_blueprint(reportes_bp)
    aplicacion.register_blueprint(notificaciones_bp)

    @aplicacion.errorhandler(403)
    def acceso_restringido(_error):
        usuario = session.get("usuario")
        if not usuario:
            return render_template("login.html"), 403
        return render_template("403.html", usuario=usuario), 403

    if not aplicacion.config.get("TESTING"):
        with aplicacion.app_context():
            aplicacion.extensions["servicios"]["autenticacion"].crear_usuarios_iniciales()

    return aplicacion

