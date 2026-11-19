class IteradorCatalogo:
    def __init__(self, productos):
        self._productos = list(productos)
        self._posicion = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self._posicion >= len(self._productos):
            raise StopIteration
        producto = self._productos[self._posicion]
        self._posicion += 1
        return producto


class CatalogoProductos:
    """Expone un iterador y la paginación sin entregar su colección interna."""

    def __init__(self, productos):
        self.__productos = list(productos)

    def __iter__(self):
        return IteradorCatalogo(self.__productos)

    def obtener_pagina(self, pagina, por_pagina=8):
        pagina = max(int(pagina), 1)
        inicio = (pagina - 1) * por_pagina
        fin = inicio + por_pagina
        total = len(self.__productos)
        paginas = max((total + por_pagina - 1) // por_pagina, 1)
        return {
            "elementos": list(IteradorCatalogo(self.__productos[inicio:fin])),
            "pagina": pagina,
            "paginas": paginas,
            "total": total,
        }

