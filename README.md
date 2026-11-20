# Plataforma de Gestión Empresarial TechSolutions

Aplicación web desarrollada con Python, Flask, MySQL, HTML, CSS y JavaScript para gestionar productos, inventario, pedidos, pagos y reportes financieros.

## Funcionalidades

- Integración de PayPal, Yape y Plin mediante una interfaz común.
- Habilitación y deshabilitación de pasarelas de pago.
- Protección de reportes completos según el rol del usuario.
- Alertas automáticas cuando el stock cae por debajo del mínimo.
- Configuración del stock mínimo por producto.
- Acciones de pedido registradas en un historial.
- Restauración del estado anterior de un pedido.
- Estrategias de precio estándar, con descuento y dinámica.
- Catálogo paginado con filtros de búsqueda.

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

