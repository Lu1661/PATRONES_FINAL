from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

from aplicacion.presentacion.controladores.seguridad_web import roles_requeridos, usuario_actual


inventario_bp = Blueprint("inventario", __name__, url_prefix="/inventario")


@inventario_bp.route("/", methods=["GET", "POST"])
@roles_requeridos("Administrador", "Gerente", "Compras")
def panel():
    servicio = current_app.extensions["servicios"]["productos"]
    if request.method == "POST":
        try:
            servicio.actualizar_inventario(
                int(request.form["id_producto"]),
                request.form["stock"],
                request.form["stock_minimo"],
            )
            flash("Inventario actualizado.", "exito")
        except Exception as error:
            flash(str(error), "error")
        return redirect(url_for("inventario.panel"))
    return render_template("inventario.html", productos=servicio.listar_todos(), usuario=usuario_actual())

