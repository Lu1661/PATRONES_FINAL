from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

from aplicacion.presentacion.controladores.seguridad_web import roles_requeridos, usuario_actual
from aplicacion.presentacion.controladores.errores_web import mostrar_error_operacion
from aplicacion.dominio.catalogo.paginacion import paginar


configuracion_bp = Blueprint("configuracion", __name__, url_prefix="/configuracion")


@configuracion_bp.route("", methods=["GET", "POST"])
@roles_requeridos("Administrador", "Gerente")
def panel():
    servicio = current_app.extensions["servicios"]["configuracion"]
    pagina_destino = request.form.get("pagina", 1, type=int)
    try:
        if request.method == "POST":
            accion = request.form.get("accion")
            if accion == "pasarela":
                servicio.cambiar_pasarela(
                    request.form["codigo"], request.form.get("habilitada") == "1"
                )
                flash("Estado de la pasarela actualizado.", "exito")
            elif accion == "nueva_pasarela":
                codigo = servicio.crear_pasarela(request.form.get("codigo"), request.form.get("nombre"), request.form.get("habilitada") == "1")
                registros = servicio.obtener()["pasarelas"]
                pagina_destino = next(i // 10 + 1 for i, item in enumerate(registros) if item["codigo"] == codigo)
                flash("Pasarela de pago agregada.", "exito")
            elif accion == "precio":
                actual = servicio.obtener()["precios"]
                estrategia = request.form["estrategia"]
                servicio.guardar_estrategia(
                    estrategia,
                    request.form.get("porcentaje", actual["porcentaje_descuento"]) if estrategia == "descuento" else actual["porcentaje_descuento"],
                    request.form.get("factor", actual["factor_dinamico"]) if estrategia == "dinamico" else actual["factor_dinamico"],
                )
                flash("Política de precios aplicada a los próximos pedidos.", "exito")
            return redirect(url_for("configuracion.panel", pagina=pagina_destino))
    except Exception as error:
        mostrar_error_operacion(error)
    datos = servicio.obtener()
    pagina = paginar(datos["pasarelas"], request.args.get("pagina", pagina_destino))
    datos["pasarelas"] = pagina["elementos"]
    return render_template("configuracion.html", datos=datos, paginacion=pagina, usuario=usuario_actual())

