import hmac
import os
import secrets

from flask import Flask, abort, jsonify, render_template, request, session
from werkzeug.middleware.proxy_fix import ProxyFix

from aplicacion.configuracion.configuracion_entorno import ConfiguracionEntorno
from aplicacion.dependencias import construir_servicios
from aplicacion.presentacion.controladores.paginacion_web import url_pagina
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

    if aplicacion.config.get("APP_ENV") == "production" and not os.getenv("SECRET_KEY"):
        raise RuntimeError("SECRET_KEY debe configurarse en producción.")

    aplicacion.wsgi_app = ProxyFix(aplicacion.wsgi_app, x_for=1, x_proto=1, x_host=1)

    aplicacion.extensions["servicios"] = construir_servicios()
    aplicacion.register_blueprint(autenticacion_bp)
    aplicacion.register_blueprint(inicio_bp)
    aplicacion.register_blueprint(configuracion_bp)
    aplicacion.register_blueprint(catalogo_bp)
    aplicacion.register_blueprint(inventario_bp)
    aplicacion.register_blueprint(pedidos_bp)
    aplicacion.register_blueprint(reportes_bp)
    aplicacion.register_blueprint(notificaciones_bp)

    def token_csrf():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_urlsafe(32)
        return session["csrf_token"]

    @aplicacion.context_processor
    def contexto_seguridad():
        return {"csrf_token": token_csrf, "url_pagina": url_pagina}

    @aplicacion.before_request
    def validar_csrf():
        if request.method == "POST" and not aplicacion.config.get("TESTING"):
            esperado = session.get("csrf_token", "")
            recibido = request.form.get("_csrf_token", "")
            if not esperado or not recibido or not hmac.compare_digest(esperado, recibido):
                abort(400)

    @aplicacion.after_request
    def cabeceras_seguras(respuesta):
        respuesta.headers["X-Content-Type-Options"] = "nosniff"
        respuesta.headers["X-Frame-Options"] = "DENY"
        respuesta.headers["Referrer-Policy"] = "same-origin"
        respuesta.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        respuesta.headers["Content-Security-Policy"] = (
            "default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:; "
            "font-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'self'"
        )
        if request.is_secure:
            respuesta.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        return respuesta

    @aplicacion.get("/health")
    def health():
        return jsonify(status="ok")

    @aplicacion.errorhandler(403)
    def acceso_restringido(_error):
        usuario = session.get("usuario")
        if not usuario:
            return render_template("login.html"), 403
        return render_template("403.html", usuario=usuario), 403

    @aplicacion.errorhandler(400)
    def solicitud_invalida(_error):
        return render_template("error.html", titulo="Solicitud no válida"), 400

    @aplicacion.errorhandler(404)
    def pagina_no_encontrada(_error):
        return render_template("error.html", titulo="Página no encontrada"), 404

    @aplicacion.errorhandler(500)
    def error_interno(_error):
        return render_template("error.html", titulo="No se pudo completar la operación"), 500

    if not aplicacion.config.get("TESTING"):
        with aplicacion.app_context():
            aplicacion.extensions["servicios"]["autenticacion"].crear_usuarios_iniciales()

    return aplicacion

