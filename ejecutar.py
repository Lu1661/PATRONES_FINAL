import os
from pathlib import Path


def cargar_credenciales_locales():
    """Carga el archivo privado vecino solo cuando faltan variables de entorno."""
    if os.getenv("MYSQL_BASE_DATOS"):
        return

    ruta = Path(__file__).resolve().parent.parent / "PROYECTO_02_PERMISOS" / "credenciales_mysql.txt"
    if not ruta.exists():
        return

    datos = {}
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        separador = "=" if "=" in linea else ":" if ":" in linea else None
        if separador:
            clave, valor = linea.split(separador, 1)
            datos[clave.strip().lower()] = valor.strip()

    os.environ.setdefault("MYSQL_HOST", "localhost")
    os.environ.setdefault("MYSQL_PORT", "3306")
    os.environ.setdefault("MYSQL_BASE_DATOS", datos.get("base", ""))
    os.environ.setdefault("MYSQL_USUARIO", datos.get("usuario", ""))
    os.environ.setdefault("MYSQL_PASSWORD", datos.get("password", ""))


cargar_credenciales_locales()

from aplicacion.crear_aplicacion import crear_aplicacion


aplicacion = crear_aplicacion()


if __name__ == "__main__":
    aplicacion.run(host="127.0.0.1", port=5001, debug=False)

