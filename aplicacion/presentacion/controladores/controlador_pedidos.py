from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

from aplicacion.dominio.pedidos.comandos_pedido import (
    ComandoCrearPedido,
    ComandoAplicarDescuento,
    ComandoCancelarPedido,
    ComandoProcesarPedido,
    InvocadorPedidos,
)
from aplicacion.presentacion.controladores.seguridad_web import roles_requeridos, usuario_actual
from aplicacion.presentacion.controladores.errores_web import mostrar_error_operacion
from aplicacion.dominio.catalogo.paginacion import paginar


pedidos_bp = Blueprint("pedidos", __name__, url_prefix="/pedidos")


@pedidos_bp.route("", methods=["GET", "POST"])
@roles_requeridos("Administrador", "Gerente", "Vendedor")
def panel():
    servicios = current_app.extensions["servicios"]
    usuario = usuario_actual()
    if request.method == "POST":
        try:
            comando = ComandoCrearPedido(servicios["pedidos"], dict(request.form), usuario["id_usuario"])
            id_pedido = InvocadorPedidos().ejecutar(comando)
            flash("Pedido creado y registrado en el historial.", "exito")
            return redirect(url_for("pedidos.detalle", id_pedido=id_pedido))
        except Exception as error:
            mostrar_error_operacion(error)
    pagina = paginar(servicios["pedidos"].listar(), request.args.get("pagina", 1))
    return render_template(
        "pedidos.html",
        pedidos=pagina["elementos"], paginacion=pagina,
        productos=servicios["productos"].listar_todos(),
        pasarelas=servicios["configuracion"].obtener()["pasarelas"],
        usuario=usuario,
    )


@pedidos_bp.get("/<int:id_pedido>")
@roles_requeridos("Administrador", "Gerente", "Vendedor")
def detalle(id_pedido):
    servicio = current_app.extensions["servicios"]["pedidos"]
    pedido = servicio.obtener(id_pedido)
    if not pedido:
        flash("Pedido no encontrado.", "error")
        return redirect(url_for("pedidos.panel"))
    pagina = paginar(servicio.historial(id_pedido), request.args.get("pagina", 1))
    return render_template(
        "pedido_detalle.html",
        pedido=pedido,
        historial=pagina["elementos"], paginacion=pagina,
        usuario=usuario_actual(),
    )


@pedidos_bp.post("/<int:id_pedido>/accion")
@roles_requeridos("Administrador", "Gerente", "Vendedor")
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
        mostrar_error_operacion(error)
    return redirect(url_for("pedidos.detalle", id_pedido=id_pedido))

