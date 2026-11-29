from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

from aplicacion.presentacion.controladores.seguridad_web import roles_requeridos, usuario_actual
from aplicacion.presentacion.controladores.errores_web import mostrar_error_operacion
from aplicacion.dominio.catalogo.paginacion import paginar
from aplicacion.dominio.catalogo.filtros_listados import FILTROS_INVENTARIO, filtrar_inventario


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
        parametros = {campo: request.args[campo] for campo in FILTROS_INVENTARIO if request.args.get(campo)}
        return redirect(url_for("inventario.panel", pagina=request.args.get("pagina", 1, type=int), **parametros))
    filtros = {campo: request.args.get(campo, "") for campo in FILTROS_INVENTARIO}
    error_filtros = None
    try:
        registros = filtrar_inventario(servicio.listar_todos(), filtros)
    except ValueError as error:
        registros, error_filtros = [], str(error)
    pagina = paginar(registros, request.args.get("pagina", 1))
    if request.headers.get("X-Listado-Parcial") == "1":
        return render_template("_listado_inventario.html", productos=pagina["elementos"], paginacion=pagina, error_filtros=error_filtros)
    return render_template("inventario.html", productos=pagina["elementos"], paginacion=pagina, filtros=filtros, error_filtros=error_filtros, usuario=usuario_actual())

