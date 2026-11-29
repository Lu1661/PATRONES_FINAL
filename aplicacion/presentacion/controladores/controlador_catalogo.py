from flask import Blueprint, current_app, flash, jsonify, redirect, render_template, request, url_for

from aplicacion.presentacion.controladores.seguridad_web import login_requerido, roles_requeridos, usuario_actual
from aplicacion.presentacion.controladores.errores_web import mostrar_error_operacion


catalogo_bp = Blueprint("catalogo", __name__, url_prefix="/catalogo")


@catalogo_bp.get("")
@login_requerido
def listar():
    texto = request.args.get("buscar", "")
    pagina = request.args.get("pagina", 1, type=int)
    servicio = current_app.extensions["servicios"]["productos"]
    catalogo = servicio.catalogo(texto, pagina)
    return render_template(
        "catalogo.html", catalogo=catalogo, buscar=texto, categorias=servicio.listar_categorias(), usuario=usuario_actual()
    )


@catalogo_bp.post("/categorias")
@roles_requeridos("Administrador", "Gerente", "Compras")
def crear_categoria():
    try:
        categoria, creada = current_app.extensions["servicios"]["productos"].crear_categoria(request.form.get("nombre", ""))
        return jsonify(categoria=categoria, creada=creada), (201 if creada else 200)
    except ValueError as error:
        return jsonify(error=str(error)), 400
    except Exception:
        current_app.logger.exception("No se pudo guardar la categoría")
        return jsonify(error="No se pudo guardar la categoría. Inténtalo nuevamente."), 500


@catalogo_bp.post("/crear")
@roles_requeridos("Administrador", "Gerente", "Compras")
def crear():
    try:
        current_app.extensions["servicios"]["productos"].crear(request.form)
        flash("Producto registrado correctamente.", "exito")
    except Exception as error:
        mostrar_error_operacion(error)
    return redirect(url_for("catalogo.listar"))

