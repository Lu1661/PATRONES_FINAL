from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

from aplicacion.presentacion.controladores.seguridad_web import roles_requeridos, usuario_actual


configuracion_bp = Blueprint("configuracion", __name__, url_prefix="/configuracion")


@configuracion_bp.route("/", methods=["GET", "POST"])
@roles_requeridos("Administrador")
def panel():
    servicio = current_app.extensions["servicios"]["configuracion"]
    try:
        if request.method == "POST":
            accion = request.form.get("accion")
            if accion == "pasarela":
                servicio.cambiar_pasarela(
                    request.form["codigo"], request.form.get("habilitada") == "1"
                )
                flash("Estado de la pasarela actualizado.", "exito")
            elif accion == "precio":
                servicio.guardar_estrategia(
                    request.form["estrategia"],
                    request.form.get("porcentaje", 0),
                    request.form.get("factor", 1),
                )
                flash("Estrategia de precios actualizada.", "exito")
            return redirect(url_for("configuracion.panel"))
    except Exception as error:
        flash(str(error), "error")
    return render_template("configuracion.html", datos=servicio.obtener(), usuario=usuario_actual())

