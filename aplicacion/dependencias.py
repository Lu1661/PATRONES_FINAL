from aplicacion.persistencia.repositorios.repositorio_configuracion import RepositorioConfiguracion
from aplicacion.persistencia.repositorios.repositorio_notificaciones import RepositorioNotificaciones
from aplicacion.persistencia.repositorios.repositorio_pedidos import RepositorioPedidos
from aplicacion.persistencia.repositorios.repositorio_productos import RepositorioProductos
from aplicacion.persistencia.repositorios.repositorio_reportes import RepositorioReportes
from aplicacion.persistencia.repositorios.repositorio_usuarios import RepositorioUsuarios
from aplicacion.servicios.servicio_autenticacion import ServicioAutenticacion
from aplicacion.servicios.servicio_configuracion import ServicioConfiguracion
from aplicacion.servicios.servicio_pedidos import ServicioPedidos
from aplicacion.servicios.servicio_productos import ServicioProductos
from aplicacion.servicios.servicio_reportes import ServicioReportes


def construir_servicios():
    usuarios = RepositorioUsuarios()
    configuracion = RepositorioConfiguracion()
    productos = RepositorioProductos()
    pedidos = RepositorioPedidos()
    notificaciones = RepositorioNotificaciones()
    reportes = RepositorioReportes()

    return {
        "autenticacion": ServicioAutenticacion(usuarios),
        "configuracion": ServicioConfiguracion(configuracion),
        "productos": ServicioProductos(productos, notificaciones),
        "pedidos": ServicioPedidos(pedidos, productos, configuracion, notificaciones),
        "reportes": ServicioReportes(reportes),
        "notificaciones": notificaciones,
    }

