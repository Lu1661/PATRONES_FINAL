from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

from aplicacion.dominio.pedidos.comandos_pedido import (
    ComandoAplicarDescuento,
    ComandoCancelarPedido,
    ComandoProcesarPedido,
    InvocadorPedidos,
)
from aplicacion.presentacion.controladores.seguridad_web import login_requerido, usuario_actual


pedidos_bp = Blueprint("pedidos", __name__, url_prefix="/pedidos")


@pedidos_bp.route("/", methods=["GET", "POST"])
@login_requerido
def panel():
    servicios = current_app.extensions["servicios"]
    usuario = usuario_actual()
    if request.method == "POST":
        try:
            id_pedido = servicios["pedidos"].crear(request.form, usuario["id_usuario"])
            flash("Pedido creado y registrado en el historial.", "exito")
            return redirect(url_for("pedidos.detalle", id_pedido=id_pedido))
        except Exception as error:
            flash(str(error), "error")
    return render_template(
        "pedidos.html",
        pedidos=servicios["pedidos"].listar(),
        productos=servicios["productos"].listar_todos(),
        pasarelas=servicios["configuracion"].obtener()["pasarelas"],
        usuario=usuario,
    )


@pedidos_bp.get("/<int:id_pedido>")
@login_requerido
def detalle(id_pedido):
    servicio = current_app.extensions["servicios"]["pedidos"]
    pedido = servicio.obtener(id_pedido)
    if not pedido:
        flash("Pedido no encontrado.", "error")
        return redirect(url_for("pedidos.panel"))
    return render_template(
        "pedido_detalle.html",
        pedido=pedido,
        historial=servicio.historial(id_pedido),
        usuario=usuario_actual(),
    )


@pedidos_bp.post("/<int:id_pedido>/accion")
@login_requerido
def accion(id_pedido):
    servicio = current_app.extensions["servicios"]["pedidos"]
    usuario = usuario_actual()
    codigo = request.form.get("accion")
    try:
        if codigo == "procesar":
            comando = ComandoProcesarPedido(servicio, id_pedido, usuario["id_usuario"])
        elif codigo == "descuento":
            comando = ComandoAplicarDescuento(
                servicio, id_pedido, usuario["id_usuario"], request.form.get("porcentaje", 0)
            )
        elif codigo == "cancelar":
            comando = ComandoCancelarPedido(servicio, id_pedido, usuario["id_usuario"])
        elif codigo == "deshacer":
            servicio.deshacer(id_pedido, usuario["id_usuario"])
            flash("Se restauró el estado anterior del pedido.", "exito")
            return redirect(url_for("pedidos.detalle", id_pedido=id_pedido))
        else:
            raise ValueError("Acción no válida.")
        InvocadorPedidos().ejecutar(comando)
        flash("Acción ejecutada correctamente.", "exito")
    except Exception as error:
        flash(str(error), "error")
    return redirect(url_for("pedidos.detalle", id_pedido=id_pedido))

