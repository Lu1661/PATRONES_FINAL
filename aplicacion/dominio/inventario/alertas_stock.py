from abc import ABC, abstractmethod


class ObservadorStock(ABC):
    @abstractmethod
    def actualizar(self, producto, conexion):
        raise NotImplementedError


class AlertaPorRol(ObservadorStock):
    def __init__(self, rol, repositorio_notificaciones):
        self.rol = rol
        self.repositorio = repositorio_notificaciones

    def actualizar(self, producto, conexion):
        mensaje = (
            f"Stock bajo: {producto['codigo']} - {producto['nombre']} tiene "
            f"{producto['stock']} unidades y su mínimo es {producto['stock_minimo']}."
        )
        self.repositorio.crear(producto["id_producto"], self.rol, mensaje, conexion)


class ProductoObservable:
    def __init__(self):
        self._observadores = []

    def agregar_observador(self, observador):
        self._observadores.append(observador)

    def verificar(self, producto, conexion):
        if producto["stock"] < producto["stock_minimo"]:
            for observador in self._observadores:
                observador.actualizar(producto, conexion)

