import math
import time

from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for


autenticacion_bp = Blueprint("autenticacion", __name__)


@autenticacion_bp.route("/login", methods=["GET", "POST"])
def login():
    bloqueo_segundos = max(0, math.ceil(session.get("login_bloqueo_hasta", 0) - time.time()))
    if request.method == "POST":
        servicio = current_app.extensions["servicios"]["autenticacion"]
        resultado = servicio.intentar_autenticacion(
            request.form.get("usuario", ""),
            request.form.get("password", ""),
            request.remote_addr or "desconocido",
            current_app.config["MAX_INTENTOS_LOGIN"],
            current_app.config["BLOQUEO_LOGIN_SEGUNDOS"],
        )
        if resultado["usuario"]:
            session.clear()
            session.permanent = True
            session["usuario"] = resultado["usuario"]
            return redirect(url_for("inicio.panel"))
        bloqueo_segundos = resultado["bloqueo_segundos"]
        if bloqueo_segundos:
            session["login_bloqueo_hasta"] = time.time() + bloqueo_segundos
            flash("Acceso bloqueado temporalmente.", "error")
        else:
            session.pop("login_bloqueo_hasta", None)
            restantes = resultado["intentos_restantes"]
            flash(f"No se pudo iniciar sesión. Quedan {restantes} intentos.", "error")
    return render_template("login.html", bloqueo_segundos=bloqueo_segundos), (429 if bloqueo_segundos else 200)


@autenticacion_bp.post("/cerrar-sesion")
def cerrar_sesion():
    session.clear()
    return redirect(url_for("autenticacion.login"))

