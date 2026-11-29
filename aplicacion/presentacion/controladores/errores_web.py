from flask import current_app, flash


def mostrar_error_operacion(error):
    """Conserva los detalles técnicos en el servidor y muestra un aviso útil."""
    if getattr(error, "errno", None) == 1062:
        mensaje = "Ya existe un registro con esos datos. Verifica el código e inténtalo nuevamente."
    elif isinstance(error, ValueError) and not str(error).startswith(("invalid literal", "could not convert", "invalid format")):
        mensaje = str(error)
    else:
        mensaje = "No se pudo completar la operación. Revisa los datos e inténtalo nuevamente."
    current_app.logger.warning("Operación rechazada: %s", type(error).__name__, exc_info=True)
    flash(mensaje, "error")
