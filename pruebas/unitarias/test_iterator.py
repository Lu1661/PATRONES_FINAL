from aplicacion.dominio.catalogo.iterador_catalogo import CatalogoProductos


def test_iterator_pagina_sin_exponer_coleccion():
    catalogo = CatalogoProductos([{"id": numero} for numero in range(1, 13)])
    pagina = catalogo.obtener_pagina(2, por_pagina=5)
    assert [producto["id"] for producto in pagina["elementos"]] == [6, 7, 8, 9, 10]
    assert pagina["paginas"] == 3
    assert not hasattr(catalogo, "productos")

