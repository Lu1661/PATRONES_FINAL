import ejecutar


def iniciar(cliente, usuario, password):
    return cliente.post(
        "/login",
        data={"usuario": usuario, "password": password},
        follow_redirects=True,
    )


def test_login_catalogo_y_control_de_reportes():
    aplicacion = ejecutar.aplicacion
    aplicacion.config.update(TESTING=True)

    with aplicacion.test_client() as cliente:
        respuesta = iniciar(cliente, "admin", "TechSolutions#Admin26!")
        assert respuesta.status_code == 200
        assert "Resumen general" in respuesta.get_data(as_text=True)
        assert cliente.get("/catalogo").status_code == 200
        assert cliente.get("/reportes").status_code == 403

    with aplicacion.test_client() as cliente:
        respuesta = iniciar(cliente, "gerente", "TechSolutions#Ger26!")
        assert respuesta.status_code == 200
        reporte = cliente.get("/reportes")
        assert reporte.status_code == 200
        assert "Reporte financiero completo" in reporte.get_data(as_text=True)


def test_rutas_limpias_salud_y_bloqueo_de_login():
    import hashlib

    aplicacion = ejecutar.aplicacion
    aplicacion.config.update(TESTING=True)
    repositorio = aplicacion.extensions["servicios"]["autenticacion"].repositorio
    clave = hashlib.sha256("127.0.0.1|usuario-inexistente".encode("utf-8")).hexdigest()
    repositorio.limpiar_intentos(clave)

    with aplicacion.test_client() as cliente:
        assert cliente.get("/health").get_json() == {"status": "ok"}
        assert cliente.get("/").headers["Location"].endswith("/login")

        for restantes in (2, 1):
            respuesta = iniciar(cliente, "usuario-inexistente", "incorrecta")
            assert respuesta.status_code == 200
            assert f"Quedan {restantes} intentos" in respuesta.get_data(as_text=True)

        respuesta = iniciar(cliente, "usuario-inexistente", "incorrecta")
        assert respuesta.status_code == 429
        contenido = respuesta.get_data(as_text=True)
        assert "Acceso bloqueado temporalmente" in contenido
        assert "data-contador-bloqueo" in contenido

    repositorio.limpiar_intentos(clave)

