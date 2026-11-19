from dataclasses import dataclass


@dataclass(frozen=True)
class MementoPedido:
    estado_pedido: dict
    stock_producto: int

    def como_diccionario(self):
        return {
            "pedido": self.estado_pedido,
            "stock_producto": self.stock_producto,
        }

