from aplicacion.dominio.pedidos.comandos_pedido import ComandoProcesarPedido, InvocadorPedidos
from aplicacion.dominio.pedidos.memento_pedido import MementoPedido


class ServicioFalso:
    def __init__(self):
        self.procesados = []

    def procesar(self, id_pedido, id_usuario):
        self.procesados.append((id_pedido, id_usuario))


def test_command_ejecuta_y_memento_conserva_estado():
    servicio = ServicioFalso()
    comando = ComandoProcesarPedido(servicio, 8, 2)
    InvocadorPedidos().ejecutar(comando)
    assert servicio.procesados == [(8, 2)]

    memento = MementoPedido({"estado": "Creado", "total": "100.00"}, 12)
    assert memento.como_diccionario()["stock_producto"] == 12
    assert memento.como_diccionario()["pedido"]["estado"] == "Creado"

