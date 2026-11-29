from abc import ABC, abstractmethod


class ComandoPedido(ABC):
    def __init__(self, servicio, id_pedido, id_usuario):
        self.servicio = servicio
        self.id_pedido = id_pedido
        self.id_usuario = id_usuario

    @abstractmethod
    def ejecutar(self):
        raise NotImplementedError


class ComandoCrearPedido(ComandoPedido):
    def __init__(self, servicio, datos, id_usuario):
        super().__init__(servicio, None, id_usuario)
        self.datos = dict(datos)

    def ejecutar(self):
        self.id_pedido = self.servicio.crear(self.datos, self.id_usuario)
        return self.id_pedido


class ComandoProcesarPedido(ComandoPedido):
    def ejecutar(self):
        return self.servicio.procesar(self.id_pedido, self.id_usuario)


class ComandoAplicarDescuento(ComandoPedido):
    def __init__(self, servicio, id_pedido, id_usuario, porcentaje):
        super().__init__(servicio, id_pedido, id_usuario)
        self.porcentaje = porcentaje

    def ejecutar(self):
        return self.servicio.aplicar_descuento(
            self.id_pedido, self.id_usuario, self.porcentaje
        )


class ComandoCancelarPedido(ComandoPedido):
    def ejecutar(self):
        return self.servicio.cancelar(self.id_pedido, self.id_usuario)


class InvocadorPedidos:
    def ejecutar(self, comando):
        return comando.ejecutar()

