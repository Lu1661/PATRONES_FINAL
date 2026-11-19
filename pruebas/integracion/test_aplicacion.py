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
        assert cliente.get("/catalogo/").status_code == 200
        assert cliente.get("/reportes/").status_code == 403

    with aplicacion.test_client() as cliente:
        respuesta = iniciar(cliente, "gerente", "TechSolutions#Ger26!")
        assert respuesta.status_code == 200
        reporte = cliente.get("/reportes/")
        assert reporte.status_code == 200
        assert "Reporte financiero completo" in reporte.get_data(as_text=True)

