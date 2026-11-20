import hashlib

from werkzeug.security import check_password_hash, generate_password_hash


HASH_COMPARACION = generate_password_hash("comparacion-interna-no-utilizable")


class ServicioAutenticacion:
    def __init__(self, repositorio_usuarios):
        self.repositorio = repositorio_usuarios

    def autenticar(self, usuario, password):
        registro = self.repositorio.obtener_por_usuario(usuario.strip())
        if not registro or not check_password_hash(registro["password_hash"], password):
            return None
        registro.pop("password_hash", None)
        return registro

    def intentar_autenticacion(
        self, usuario, password, direccion, max_intentos=3, bloqueo_segundos=600
    ):
        normalizado = usuario.strip().lower()
        clave = hashlib.sha256(f"{direccion}|{normalizado}".encode("utf-8")).hexdigest()
        estado = self.repositorio.obtener_estado_intento(clave)
        segundos_actuales = (estado or {}).get("segundos_bloqueo") or 0
        if segundos_actuales > 0:
            return {
                "usuario": None,
                "intentos_restantes": 0,
                "bloqueo_segundos": segundos_actuales,
            }

        registro = self.repositorio.obtener_por_usuario(normalizado)
        hash_guardado = registro["password_hash"] if registro else HASH_COMPARACION
        correcto = check_password_hash(hash_guardado, password)
        if not registro or not correcto:
            restantes, segundos = self.repositorio.registrar_fallo(
                clave, max_intentos, bloqueo_segundos
            )
            return {
                "usuario": None,
                "intentos_restantes": restantes,
                "bloqueo_segundos": segundos,
            }

        self.repositorio.limpiar_intentos(clave)
        registro.pop("password_hash", None)
        return {"usuario": registro, "intentos_restantes": max_intentos, "bloqueo_segundos": 0}

    def crear_usuarios_iniciales(self):
        usuarios = [
            ("admin", "TechSolutions#Admin26!", "Administrador General", "Administrador"),
            ("gerente", "TechSolutions#Ger26!", "Gerente General", "Gerente"),
            ("contador", "TechSolutions#Cont26!", "Contador Principal", "Contador"),
            ("compras", "TechSolutions#Comp26!", "Responsable de Compras", "Compras"),
            ("vendedor", "TechSolutions#Ven26!", "Vendedor Principal", "Vendedor"),
        ]
        for nombre, password, completo, rol in usuarios:
            self.repositorio.crear_si_no_existe(
                nombre, generate_password_hash(password), completo, rol
            )

