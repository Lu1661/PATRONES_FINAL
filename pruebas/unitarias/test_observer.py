from aplicacion.dominio.inventario.alertas_stock import AlertaPorRol, ProductoObservable


class RepositorioFalso:
    def __init__(self):
        self.avisos = []

    def crear(self, id_producto, rol, mensaje, conexion):
        self.avisos.append((id_producto, rol, mensaje))


def test_observer_notifica_a_gerente_y_compras_con_stock_bajo():
    repositorio = RepositorioFalso()
    observable = ProductoObservable()
    observable.agregar_observador(AlertaPorRol("Gerente", repositorio))
    observable.agregar_observador(AlertaPorRol("Compras", repositorio))
    observable.verificar(
        {"id_producto": 1, "codigo": "P-01", "nombre": "Producto", "stock": 2, "stock_minimo": 5},
        object(),
    )
    assert [aviso[1] for aviso in repositorio.avisos] == ["Gerente", "Compras"]

