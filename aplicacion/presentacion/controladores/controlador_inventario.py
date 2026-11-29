from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

from aplicacion.presentacion.controladores.seguridad_web import roles_requeridos, usuario_actual
from aplicacion.presentacion.controladores.errores_web import mostrar_error_operacion
from aplicacion.dominio.catalogo.paginacion import paginar


inventario_bp = Blueprint("inventario", __name__, url_prefix="/inventario")


@inventario_bp.route("", methods=["GET", "POST"])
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
            mostrar_error_operacion(error)
        return redirect(url_for("inventario.panel", pagina=request.args.get("pagina", 1, type=int)))
    pagina = paginar(servicio.listar_todos(), request.args.get("pagina", 1))
    return render_template("inventario.html", productos=pagina["elementos"], paginacion=pagina, usuario=usuario_actual())

