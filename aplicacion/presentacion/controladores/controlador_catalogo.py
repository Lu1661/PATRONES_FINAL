from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

from aplicacion.presentacion.controladores.seguridad_web import login_requerido, roles_requeridos, usuario_actual


catalogo_bp = Blueprint("catalogo", __name__, url_prefix="/catalogo")


@catalogo_bp.get("/")
@login_requerido
def listar():
    texto = request.args.get("buscar", "")
    pagina = request.args.get("pagina", 1, type=int)
    catalogo = current_app.extensions["servicios"]["productos"].catalogo(texto, pagina)
    return render_template(
        "catalogo.html", catalogo=catalogo, buscar=texto, usuario=usuario_actual()
    )


@catalogo_bp.post("/crear")
@roles_requeridos("Administrador", "Compras")
def crear():
    try:
        current_app.extensions["servicios"]["productos"].crear(request.form)
        flash("Producto registrado correctamente.", "exito")
    except Exception as error:
        flash(str(error), "error")
    return redirect(url_for("catalogo.listar"))

