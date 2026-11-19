from datetime import date

from flask import Blueprint, current_app, flash, render_template, request

from aplicacion.presentacion.controladores.seguridad_web import roles_requeridos, usuario_actual


reportes_bp = Blueprint("reportes", __name__, url_prefix="/reportes")


@reportes_bp.get("/")
@roles_requeridos("Gerente", "Contador")
def panel():
    desde = request.args.get("desde", f"{date.today().year}-01-01")
    hasta = request.args.get("hasta", date.today().isoformat())
    reporte = None
    try:
        reporte = current_app.extensions["servicios"]["reportes"].generar_para(
            usuario_actual(), desde, hasta
        )
    except Exception as error:
        flash(str(error), "error")
    return render_template(
        "reportes.html", reporte=reporte, desde=desde, hasta=hasta, usuario=usuario_actual()
    )

