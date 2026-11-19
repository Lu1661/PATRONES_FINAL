from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for


autenticacion_bp = Blueprint("autenticacion", __name__)


@autenticacion_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        servicio = current_app.extensions["servicios"]["autenticacion"]
        usuario = servicio.autenticar(request.form.get("usuario", ""), request.form.get("password", ""))
        if usuario:
            session.clear()
            session["usuario"] = usuario
            return redirect(url_for("inicio.panel"))
        flash("Usuario o contraseña incorrectos.", "error")
    return render_template("login.html")


@autenticacion_bp.post("/cerrar-sesion")
def cerrar_sesion():
    session.clear()
    return redirect(url_for("autenticacion.login"))

