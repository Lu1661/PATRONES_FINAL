from flask import Blueprint, current_app, render_template

from aplicacion.presentacion.controladores.seguridad_web import login_requerido, usuario_actual


inicio_bp = Blueprint("inicio", __name__)


@inicio_bp.get("/")
@login_requerido
def panel():
    indicadores = current_app.extensions["servicios"]["reportes"].indicadores_inicio()
    return render_template("inicio.html", indicadores=indicadores, usuario=usuario_actual())

