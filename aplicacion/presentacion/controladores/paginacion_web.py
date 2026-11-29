from flask import request, url_for


def url_pagina(numero):
    parametros = request.args.to_dict()
    parametros.update(request.view_args or {})
    parametros["pagina"] = numero
    return url_for(request.endpoint, **parametros)
