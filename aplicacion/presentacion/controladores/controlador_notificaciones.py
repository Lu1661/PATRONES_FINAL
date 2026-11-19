from flask import Blueprint, current_app, render_template

from aplicacion.presentacion.controladores.seguridad_web import roles_requeridos, usuario_actual


notificaciones_bp = Blueprint("notificaciones", __name__, url_prefix="/notificaciones")


@notificaciones_bp.get("/")
@roles_requeridos("Gerente", "Compras")
def panel():
    usuario = usuario_actual()
    registros = current_app.extensions["servicios"]["notificaciones"].listar_por_rol(
        usuario["rol"]
    )
    return render_template("notificaciones.html", notificaciones=registros, usuario=usuario)

