from flask import Blueprint, current_app, redirect, render_template, session, url_for

from aplicacion.presentacion.controladores.seguridad_web import login_requerido, usuario_actual


inicio_bp = Blueprint("inicio", __name__)


@inicio_bp.get("/")
def raiz():
    if session.get("usuario"):
        return redirect(url_for("inicio.panel"))
    return redirect(url_for("autenticacion.login"))


@inicio_bp.get("/resumen")
@login_requerido
def panel():
    indicadores = current_app.extensions["servicios"]["reportes"].indicadores_inicio()
    return render_template("inicio.html", indicadores=indicadores, usuario=usuario_actual())

