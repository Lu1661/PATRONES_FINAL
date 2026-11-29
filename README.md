# Plataforma de Gestión Empresarial TechSolutions

Aplicación web desarrollada con Python, Flask, MySQL, HTML, CSS y JavaScript para gestionar productos, inventario, pedidos, pagos y reportes financieros.

## Funcionalidades

- Integración de PayPal, Yape y Plin mediante una interfaz común.
- Registro, habilitación y deshabilitación de pasarelas de pago.
- Protección de reportes completos según el rol del usuario.
- Alertas automáticas cuando el stock cae por debajo del mínimo.
- Configuración del stock mínimo por producto.
- Acciones de pedido registradas en un historial.
- Restauración del estado anterior de un pedido.
- Estrategias de precio estándar, con descuento y dinámica.
- Listados paginados de 10 en 10, conservando búsquedas y filtros.
- Búsqueda del catálogo mientras se escribe y selector de productos con filtro y desplazamiento.
- Categorías guardadas en MySQL, con alta desde una ventana sin perder el formulario del producto.

Las pasarelas son adaptadores de demostración: simulan la aprobación y la referencia de pago. No procesan cobros en cuentas reales. El precio dinámico usa un factor que el Administrador ajusta según la demanda o temporada.

## Instalación

1. Crear el entorno virtual:

```powershell
python -m venv .venv
```

2. Activar el entorno e instalar dependencias:

```powershell
& .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

3. Configurar las variables `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_BASE_DATOS`, `MYSQL_USUARIO` y `MYSQL_PASSWORD`.

4. Crear la estructura de la base de datos:

```powershell
mysql -u USUARIO -p BASE_DE_DATOS < base_datos\01_crear_tablas.sql
mysql -u USUARIO -p BASE_DE_DATOS < base_datos\02_datos_iniciales.sql
mysql -u USUARIO -p BASE_DE_DATOS < base_datos\04_categorias_y_productos.sql
```

5. Ejecutar la aplicación:

```powershell
python ejecutar.py
```

Abrir `http://127.0.0.1:5001`.

## Rutas principales

- `/login`
- `/resumen`
- `/configuracion`
- `/catalogo`
- `/inventario`
- `/pedidos`
- `/reportes`
- `/alertas`

El acceso aplica sesiones seguras, protección CSRF y bloqueo temporal de diez minutos después de tres intentos fallidos consecutivos.

## Usuarios iniciales

| Usuario | Contraseña | Rol |
|---|---|---|
| admin | TechSolutions#Admin26! | Administrador |
| gerente | TechSolutions#Ger26! | Gerente |
| contador | TechSolutions#Cont26! | Contador |
| compras | TechSolutions#Comp26! | Compras |
| vendedor | TechSolutions#Ven26! | Vendedor |

## Pruebas

```powershell
python -m pytest
```

La suite contiene 110 casos: 10 unitarios y 100 de integración. MySQL debe estar iniciado y la base local inicializada, incluida la ampliación `base_datos/04_categorias_y_productos.sql`. Las credenciales se toman de las variables `MYSQL_*` o del archivo privado externo usado para el arranque.

Las pruebas de integración copian los datos a tablas `TEMPORARY`, privadas de su conexión, y destruyen esas copias al cerrar. No importan `ejecutar.py`, no actualizan usuarios reales ni guardan pedidos o ajustes en las tablas permanentes. El usuario MySQL necesita permiso `CREATE TEMPORARY TABLES`. Las copias conservan índices y restricciones CHECK; MySQL no admite claves foráneas en tablas temporales, por lo que estas pruebas no certifican restricciones referenciales ni concurrencia entre conexiones.

Las correcciones incluyen numeración basada en el identificador autoincremental, actualización atómica del inventario, restauración de stock por variación del pedido, alertas al ajustar inventario, carga perezosa del Proxy y protección de mensajes técnicos. Las rutas y datos existentes se conservan; los permisos vigentes se indican a continuación.

Un pedido procesado y pagado queda cerrado: no permite aplicar descuentos, cancelar ni deshacer cambios, tanto en la pantalla como en el servidor. Cancelar y deshacer continúan disponibles antes del pago. La interfaz muestra únicamente información de operación, sin el cuadro de iniciales TS ni referencias a los patrones internos.

Crear un pedido exige que su cantidad no supere el stock actual, tanto en el formulario como en el servidor. El stock se descuenta al pagar, cuando vuelve a comprobarse dentro de la transacción para impedir vender existencias agotadas por otra operación. La creación del pedido no reserva existencias.

Alertas muestra todos los productos activos cuyo stock actual es menor que su mínimo, con una sola alerta por producto y páginas de diez. Incluye productos cargados sin un aviso histórico previo. Al alcanzar o superar el mínimo, el producto sale de las alertas activas. Los avisos registrados mediante Observer se conservan como historial.

Las alertas se presentan en cards: cinco columnas y dos filas por página en escritorio, con distribución adaptable en móvil. El stock bajo se resalta en amarillo y el stock en cero en rojo.

Historial de Pedidos filtra por número, cliente, producto, importe total (mayor, menor o igual) y estado. Inventario filtra por código, producto, stock, mínimo y estado (Disponible, Stock bajo o Sin stock). Los filtros se combinan, se aplican sobre todo el listado antes de paginar y actualizan únicamente los resultados al escribir o seleccionar, sin botón Filtrar. Cambiar filtros vuelve a la primera página; la navegación y el guardado de inventario conservan los criterios. El borrador de Crear pedido no se pierde al filtrar su historial.

La ampliación agrega la tabla `categorias`, conserva las seis categorías anteriores e incorpora 30 productos tecnológicos con stock de 1 a 5 y mínimo de 6. El script puede ejecutarse nuevamente sin duplicar ni sobrescribir productos existentes. Administrador, Gerente y Compras pueden registrar categorías y productos. Los cinco roles disponen de búsqueda de catálogo; la selección de productos en Pedidos corresponde a los roles autorizados para ese módulo. «Agregar nueva categoría» encabeza la lista, conservando la selección inicial vacía.

Catálogo, inventario, pedidos, historial del pedido, reportes, alertas y pasarelas muestran hasta 10 registros por página. Los selectores de productos, categorías y pasarelas incorporan páginas de 10 opciones cuando superan esa cantidad. Los totales del reporte corresponden a todo el período consultado.

Administrador y Gerente pueden agregar pasarelas desde Configuración, sin duplicar códigos ni nombres. Las nuevas pasarelas usan el mismo pago simulado de demostración; registrarlas no configura una integración bancaria real. La política de precios permite elegir una sola opción, explica su efecto y habilita únicamente su valor editable. El botón «Aplicar política de precios» afecta a los próximos pedidos y conserva los importes históricos.

## Permisos vigentes

| Rol | Módulos permitidos |
|---|---|
| Administrador | Resumen, Configuración, Catálogo, Inventario, Pedidos, Reportes y Alertas |
| Gerente | Resumen, Configuración, Catálogo, Inventario, Pedidos, Reportes y Alertas |
| Contador | Resumen, Catálogo y Reportes |
| Compras | Resumen, Catálogo, Inventario y Alertas |
| Vendedor | Resumen, Catálogo y Pedidos |

Las restricciones se aplican a los menús y a todas las rutas de consulta y modificación. Administrador supervisa las alertas de todos los roles; Gerente y Compras conservan las alertas destinadas a su rol. Reportes valida también el acceso mediante Proxy. Los selectores permiten seleccionar con ratón, teclado y pantalla táctil.

