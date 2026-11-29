from flask import Blueprint, current_app, render_template, request
from aplicacion.dominio.catalogo.paginacion import paginar

from aplicacion.presentacion.controladores.seguridad_web import roles_requeridos, usuario_actual


notificaciones_bp = Blueprint("notificaciones", __name__, url_prefix="/alertas")


@notificaciones_bp.get("")
@roles_requeridos("Administrador", "Gerente", "Compras")
def panel():
    usuario = usuario_actual()
    registros = current_app.extensions["servicios"]["notificaciones"].listar_stock_bajo(
        usuario["rol"]
    )
    pagina = paginar(registros, request.args.get("pagina", 1))
    return render_template("notificaciones.html", notificaciones=pagina["elementos"], paginacion=pagina, usuario=usuario)

