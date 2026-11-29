document.addEventListener("DOMContentLoaded", () => {
    const botonMenu = document.querySelector(".boton-menu");
    const menu = document.querySelector(".barra-lateral");
    const fondoMenu = document.querySelector(".fondo-menu");
    const vistaMovil = window.matchMedia("(max-width: 760px)");
    const cambiarMenu = (abierto, devolverFoco = true) => {
        document.body.classList.toggle("menu-abierto", abierto);
        botonMenu?.setAttribute("aria-expanded", String(abierto));
        botonMenu?.setAttribute("aria-label", abierto ? "Cerrar menú" : "Abrir menú");
        if (abierto) menu?.querySelector("a")?.focus();
        else if (devolverFoco) botonMenu?.focus();
    };
    botonMenu?.addEventListener("click", () => cambiarMenu(!document.body.classList.contains("menu-abierto")));
    fondoMenu?.addEventListener("click", () => cambiarMenu(false));
    vistaMovil.addEventListener("change", () => cambiarMenu(false, false));
    document.addEventListener("keydown", (evento) => {
        if (!document.body.classList.contains("menu-abierto")) return;
        if (evento.key === "Escape") cambiarMenu(false);
        if (evento.key === "Tab") {
            const enlaces = [...menu.querySelectorAll("a[href]")];
            const primero = enlaces[0], ultimo = enlaces[enlaces.length - 1];
            if (evento.shiftKey && document.activeElement === primero) {
                evento.preventDefault(); ultimo?.focus();
            } else if (!evento.shiftKey && document.activeElement === ultimo) {
                evento.preventDefault(); primero?.focus();
            }
        }
    });
    document.querySelectorAll(".tabla-contenedor").forEach((tabla) => {
        tabla.tabIndex = 0;
        tabla.setAttribute("role", "region");
        tabla.setAttribute("aria-label", "Tabla de datos. Desplaza horizontalmente para ver todas las columnas.");
    });
    document.querySelectorAll("form").forEach((formulario) => {
        formulario.addEventListener("submit", (evento) => {
            if (evento.defaultPrevented || formulario.matches("[data-form-categoria], [data-busqueda-catalogo], [data-filtros-listado]")) return;
            const boton = formulario.querySelector("button[type='submit'], button:not([type])");
            if (boton && !boton.disabled) {
                boton.dataset.textoOriginal = boton.textContent;
                boton.textContent = "Procesando...";
                boton.disabled = true;
            }
        });
    });

    document.querySelectorAll(".alerta").forEach((alerta) => {
        alerta.querySelector(".alerta-cerrar")?.addEventListener("click", () => {
            const zona = alerta.closest("main, form");
            alerta.remove();
            zona?.querySelector("input:not([type='hidden']), button:not([disabled]), a[href]")?.focus();
        });
        if (alerta.classList.contains("exito")) {
            window.setTimeout(() => alerta.remove(), 8000);
        }
    });

    const bloqueo = document.querySelector("[data-bloqueo-segundos]");
    if (bloqueo && bloqueo.querySelector("[data-contador-bloqueo]")) {
        let segundos = Number(bloqueo.dataset.bloqueoSegundos || 0);
        const contador = bloqueo.querySelector("[data-contador-bloqueo]");
        const actualizar = () => {
            const minutos = Math.floor(segundos / 60).toString().padStart(2, "0");
            const resto = (segundos % 60).toString().padStart(2, "0");
            contador.textContent = `${minutos}:${resto}`;
            if (segundos <= 0) {
                window.location.href = "/login";
                return;
            }
            segundos -= 1;
            window.setTimeout(actualizar, 1000);
        };
        actualizar();
    }
    window.addEventListener("pageshow", () => {
        document.querySelectorAll("button[data-texto-original]").forEach((boton) => {
            boton.textContent = boton.dataset.textoOriginal;
            boton.disabled = false;
            delete boton.dataset.textoOriginal;
        });
    });
});

