from werkzeug.security import check_password_hash, generate_password_hash


class ServicioAutenticacion:
    def __init__(self, repositorio_usuarios):
        self.repositorio = repositorio_usuarios

    def autenticar(self, usuario, password):
        registro = self.repositorio.obtener_por_usuario(usuario.strip())
        if not registro or not check_password_hash(registro["password_hash"], password):
            return None
        registro.pop("password_hash", None)
        return registro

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

