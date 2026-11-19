from functools import wraps

from flask import abort, redirect, session, url_for


def usuario_actual():
    return session.get("usuario")


def login_requerido(funcion):
    @wraps(funcion)
    def envoltura(*args, **kwargs):
        if not usuario_actual():
            return redirect(url_for("autenticacion.login"))
        return funcion(*args, **kwargs)

    return envoltura


def roles_requeridos(*roles):
    def decorador(funcion):
        @wraps(funcion)
        def envoltura(*args, **kwargs):
            usuario = usuario_actual()
            if not usuario:
                return redirect(url_for("autenticacion.login"))
            if usuario.get("rol") not in roles:
                abort(403)
            return funcion(*args, **kwargs)

        return envoltura

    return decorador

