document.addEventListener("DOMContentLoaded", () => {
    const normalizar = (texto) => texto.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();

    const iniciarSelector = (contenedor) => {
        const select = contenedor.querySelector("select");
        if (select.dataset.mejorado || (!contenedor.hasAttribute("data-selector-producto") && [...select.options].filter((item) => item.value && !item.value.startsWith("__")).length <= 10)) return;
        select.dataset.mejorado = "true";
        const nombreLista = contenedor.dataset.nombreLista || "producto";
        const etiqueta = contenedor.querySelector("label");
        const control = document.createElement("button");
        control.type = "button";
        control.className = "selector-control";
        control.id = `${select.id}-control`;
        control.setAttribute("role", "combobox");
        control.setAttribute("aria-haspopup", "listbox");
        control.setAttribute("aria-expanded", "false");
        const texto = document.createElement("span");
        texto.id = `${select.id}-seleccion`;
        control.setAttribute("aria-labelledby", `${etiqueta.id} ${texto.id}`);
        control.append(texto);

        const panel = document.createElement("div");
        panel.className = "selector-panel";
        panel.hidden = true;
        const busqueda = document.createElement("input");
        busqueda.type = "search";
        busqueda.autocomplete = "off";
        busqueda.placeholder = nombreLista === "producto" ? "Buscar por código o nombre" : `Buscar ${nombreLista}`;
        busqueda.setAttribute("aria-label", `Buscar ${nombreLista} en la lista`);
        const lista = document.createElement("div");
        lista.id = `${select.id}-lista`;
        lista.className = "selector-lista";
        lista.setAttribute("role", "listbox");
        lista.setAttribute("aria-labelledby", etiqueta.id);
        control.setAttribute("aria-controls", lista.id);
        busqueda.setAttribute("aria-controls", lista.id);
        const sinResultados = document.createElement("p");
        sinResultados.className = "selector-sin-resultados";
        sinResultados.textContent = nombreLista === "producto" ? "No se encontraron productos." : "No se encontraron opciones.";
        sinResultados.setAttribute("role", "status");
        sinResultados.hidden = true;
        panel.append(busqueda, lista, sinResultados);
        const navegacion = document.createElement("div");
        navegacion.className = "selector-paginacion";
        const previo = document.createElement("button"), siguiente = document.createElement("button"), indicador = document.createElement("span");
        previo.type = siguiente.type = "button";
        previo.className = siguiente.className = "boton-secundario";
        previo.textContent = "Anterior"; siguiente.textContent = "Siguiente";
        indicador.setAttribute("aria-live", "polite");
        navegacion.append(previo, indicador, siguiente);
        panel.append(navegacion);
        const opcionNueva = [...select.options].find((item) => item.value.startsWith("__"));
        if (opcionNueva) {
            const agregar = document.createElement("button");
            agregar.type = "button"; agregar.className = "boton-verde selector-nueva";
            agregar.textContent = opcionNueva.textContent;
            agregar.addEventListener("click", () => {
                cerrar(); select.value = opcionNueva.value;
                select.dispatchEvent(new Event("change", { bubbles: true }));
            });
            panel.prepend(agregar);
        }
        const error = document.createElement("small");
        error.className = "selector-error";
        error.setAttribute("role", "alert");
        error.hidden = true;
        contenedor.append(control, panel, error);
        select.classList.add("selector-nativo");
        select.tabIndex = -1;
        select.setAttribute("aria-hidden", "true");
        etiqueta.htmlFor = control.id;

        let activo = -1;
        let pagina = 1, filtradas = [], secuencia = 0;
        const opciones = [];
        const agregarOpciones = () => [...select.options].filter((opcion) => opcion.value && !opcion.value.startsWith("__") && !opciones.some((fila) => fila.dataset.valor === opcion.value)).forEach((opcion) => {
            const fila = document.createElement("div");
            fila.id = `${select.id}-opcion-${secuencia++}`;
            fila.className = "selector-opcion";
            fila.setAttribute("role", "option");
            fila.dataset.valor = opcion.value;
            fila.textContent = opcion.textContent;
            lista.append(fila);
            opciones.push(fila);
        });
        agregarOpciones();
        const visibles = () => filtradas.slice((pagina - 1) * 10, pagina * 10);
        const sincronizar = () => {
            texto.textContent = select.selectedOptions[0]?.textContent || "Seleccionar producto";
            opciones.forEach((opcion) => opcion.setAttribute("aria-selected", String(opcion.dataset.valor === select.value)));
            control.classList.toggle("con-seleccion", Boolean(select.value));
            if (select.value) { error.hidden = true; control.removeAttribute("aria-invalid"); }
        };
        const marcar = (indice) => {
            const filas = visibles();
            activo = filas.length ? Math.max(0, Math.min(indice, filas.length - 1)) : -1;
            opciones.forEach((opcion) => opcion.classList.remove("opcion-activa"));
            if (activo >= 0) {
                filas[activo].classList.add("opcion-activa");
                busqueda.setAttribute("aria-activedescendant", filas[activo].id);
                filas[activo].scrollIntoView({ block: "nearest" });
            } else busqueda.removeAttribute("aria-activedescendant");
        };
        const mostrarPagina = () => {
            const paginas = Math.max(1, Math.ceil(filtradas.length / 10));
            pagina = Math.max(1, Math.min(pagina, paginas));
            opciones.forEach((opcion) => { opcion.hidden = true; opcion.classList.remove("opcion-activa"); });
            visibles().forEach((opcion) => { opcion.hidden = false; });
            sinResultados.hidden = filtradas.length > 0;
            navegacion.hidden = paginas <= 1;
            indicador.textContent = `${pagina} de ${paginas}`;
            previo.disabled = pagina <= 1; siguiente.disabled = pagina >= paginas;
            activo = -1; busqueda.removeAttribute("aria-activedescendant"); lista.scrollTop = 0;
        };
        const filtrar = () => {
            const termino = normalizar(busqueda.value.trim());
            filtradas = opciones.filter((opcion) => normalizar(opcion.textContent).includes(termino));
            pagina = 1; mostrarPagina();
        };
        previo.addEventListener("click", () => { --pagina; mostrarPagina(); busqueda.focus(); });
        siguiente.addEventListener("click", () => { ++pagina; mostrarPagina(); busqueda.focus(); });
        const cerrar = (devolverFoco = false) => {
            panel.hidden = true;
            control.setAttribute("aria-expanded", "false");
            if (devolverFoco) control.focus();
        };
        const abrir = () => {
            const rect = control.getBoundingClientRect();
            const abajo = window.innerHeight - rect.bottom - 16;
            const arriba = rect.top - 16;
            const haciaArriba = abajo < 220 && arriba > abajo;
            contenedor.classList.toggle("selector-arriba", haciaArriba);
            const disponible = haciaArriba ? arriba : abajo;
            contenedor.style.setProperty("--alto-lista", `${Math.max(80, Math.min(400, disponible - 125 - (opcionNueva ? 45 : 0)))}px`);
            busqueda.value = "";
            panel.hidden = false;
            control.setAttribute("aria-expanded", "true");
            filtrar();
            busqueda.focus();
        };
        const elegir = (fila) => {
            select.value = fila.dataset.valor;
            select.dispatchEvent(new Event("change", { bubbles: true }));
            cerrar(true);
        };
        control.addEventListener("click", () => panel.hidden ? abrir() : cerrar());
        control.addEventListener("keydown", (evento) => {
            if (["ArrowDown", "ArrowUp"].includes(evento.key)) { evento.preventDefault(); abrir(); marcar(0); }
        });
        busqueda.addEventListener("input", filtrar);
        busqueda.addEventListener("keydown", (evento) => {
            if (evento.key === "Escape") { evento.preventDefault(); cerrar(true); }
            else if (evento.key === "ArrowDown") { evento.preventDefault(); marcar(activo + 1); }
            else if (evento.key === "ArrowUp") { evento.preventDefault(); marcar(activo < 0 ? visibles().length - 1 : activo - 1); }
            else if (evento.key === "Enter") {
                evento.preventDefault();
                const fila = visibles()[Math.max(0, activo)];
                if (fila) elegir(fila);
            }
        });
        // Conserva el foco hasta completar el clic; focusout no debe cerrar la lista antes.
        lista.addEventListener("pointerdown", (evento) => {
            if (evento.target.closest(".selector-opcion")) evento.preventDefault();
        });
        lista.addEventListener("click", (evento) => {
            const fila = evento.target.closest(".selector-opcion");
            if (fila) elegir(fila);
        });
        select.addEventListener("change", () => { agregarOpciones(); sincronizar(); filtrar(); });
        select.addEventListener("invalid", (evento) => {
            evento.preventDefault();
            error.textContent = `Selecciona una opción de ${nombreLista} para continuar.`;
            error.hidden = false;
            control.setAttribute("aria-invalid", "true");
            abrir();
        });
        document.addEventListener("click", (evento) => { if (!contenedor.contains(evento.target)) cerrar(); });
        contenedor.addEventListener("focusout", () => {
            window.setTimeout(() => { if (!contenedor.contains(document.activeElement)) cerrar(); }, 0);
        });
        sincronizar();
    };
    const prepararSelectores = () => document.querySelectorAll("[data-selector-producto], [data-selector-lista]").forEach(iniciarSelector);
    prepararSelectores();

    const productoPedido = document.querySelector("[data-selector-producto] select");
    if (productoPedido) {
        const cantidad = productoPedido.form.querySelector("[name='cantidad']");
        const disponibilidad = document.querySelector("#disponibilidad-producto");
        const validarCantidad = () => {
            const stock = Number(productoPedido.selectedOptions[0]?.dataset.stock);
            cantidad.setCustomValidity("");
            if (productoPedido.value && Number.isFinite(stock)) {
                cantidad.max = String(stock);
                disponibilidad.textContent = stock > 0 ? `Disponible: ${stock} ${stock === 1 ? "unidad" : "unidades"}.` : "Sin existencias disponibles.";
                if (cantidad.value && Number(cantidad.value) > stock) cantidad.setCustomValidity(`Solo hay ${stock} ${stock === 1 ? "unidad disponible" : "unidades disponibles"}.`);
            } else {
                cantidad.removeAttribute("max");
                disponibilidad.textContent = "";
            }
        };
        productoPedido.addEventListener("change", validarCantidad);
        cantidad.addEventListener("input", validarCantidad);
        validarCantidad();
    }

    const formularioBusqueda = document.querySelector("[data-busqueda-catalogo]");
    if (formularioBusqueda) {
        const campo = formularioBusqueda.querySelector("[name='buscar']");
        const resultados = document.querySelector("#resultados-catalogo");
        const estado = document.querySelector("[data-estado-busqueda]");
        let espera, solicitud, version = 0;
        const actualizar = async (url) => {
            solicitud?.abort();
            solicitud = new AbortController();
            const actual = ++version;
            resultados.setAttribute("aria-busy", "true");
            estado.textContent = "Buscando productos…";
            try {
                const respuesta = await fetch(url, { signal: solicitud.signal });
                if (respuesta.redirected && new URL(respuesta.url).pathname === "/login") {
                    window.location.assign(respuesta.url); return;
                }
                if (!respuesta.ok) throw new Error("búsqueda");
                const pagina = new DOMParser().parseFromString(await respuesta.text(), "text/html");
                const nuevo = pagina.querySelector("#resultados-catalogo");
                if (!nuevo) throw new Error("respuesta");
                if (actual !== version) return;
                resultados.replaceChildren(...nuevo.childNodes);
                history.replaceState(null, "", url.pathname + url.search);
                estado.textContent = "";
            } catch (error) {
                if (error.name !== "AbortError" && actual === version) estado.textContent = "No se pudo actualizar la búsqueda. Inténtalo nuevamente.";
            } finally {
                if (actual === version) resultados.setAttribute("aria-busy", "false");
            }
        };
        const buscar = () => {
            const url = new URL(formularioBusqueda.action || window.location.href);
            url.search = "";
            if (campo.value.trim()) url.searchParams.set("buscar", campo.value.trim());
            url.searchParams.set("pagina", "1");
            actualizar(url);
        };
        campo.addEventListener("input", () => {
            window.clearTimeout(espera);
            solicitud?.abort();
            ++version;
            espera = window.setTimeout(buscar, 250);
        });
        formularioBusqueda.addEventListener("submit", (evento) => { evento.preventDefault(); window.clearTimeout(espera); buscar(); });
        resultados.addEventListener("click", (evento) => {
            const enlace = evento.target.closest(".paginacion a");
            if (!enlace || evento.ctrlKey || evento.metaKey || evento.shiftKey || evento.altKey || evento.button !== 0) return;
            evento.preventDefault();
            if (enlace.getAttribute("aria-disabled") === "true") return;
            window.clearTimeout(espera);
            actualizar(new URL(enlace.href));
        });
    }

    const selectorCategoria = document.querySelector("[data-selector-categoria]");
    const modal = document.querySelector("#modal-categoria");
    if (selectorCategoria && modal) {
        const formulario = modal.querySelector("form");
        const nombre = formulario.querySelector("[name='nombre']");
        const error = formulario.querySelector("[data-error-categoria]");
        const feedback = document.querySelector("[data-categoria-feedback]");
        let anterior = selectorCategoria.value;
        selectorCategoria.addEventListener("change", () => {
            if (selectorCategoria.value !== "__nueva_categoria__") { anterior = selectorCategoria.value; return; }
            selectorCategoria.value = anterior;
            selectorCategoria.dispatchEvent(new Event("change", { bubbles: true }));
            formulario.reset();
            error.hidden = true;
            modal.showModal();
            nombre.focus();
        });
        modal.querySelectorAll("[data-cerrar-modal]").forEach((boton) => boton.addEventListener("click", () => modal.close()));
        modal.addEventListener("close", () => (document.getElementById(`${selectorCategoria.id}-control`) || selectorCategoria).focus());
        formulario.addEventListener("submit", async (evento) => {
            evento.preventDefault();
            const boton = formulario.querySelector("button[type='submit']");
            if (boton.disabled) return;
            const texto = boton.textContent;
            boton.disabled = true;
            boton.textContent = "Guardando…";
            error.hidden = true;
            try {
                const respuesta = await fetch(formulario.action, { method: "POST", body: new FormData(formulario) });
                if (respuesta.redirected && new URL(respuesta.url).pathname === "/login") { window.location.assign(respuesta.url); return; }
                const datos = await respuesta.json();
                if (!respuesta.ok) throw new Error(datos.error || "No se pudo guardar la categoría.");
                const categoria = datos.categoria.nombre;
                let opcion = [...selectorCategoria.options].find((item) => normalizar(item.value) === normalizar(categoria));
                if (!opcion) {
                    opcion = new Option(categoria, categoria);
                    selectorCategoria.add(opcion);
                }
                selectorCategoria.value = opcion.value;
                anterior = opcion.value;
                prepararSelectores();
                selectorCategoria.dispatchEvent(new Event("change", { bubbles: true }));
                feedback.textContent = datos.creada ? "Categoría agregada a la lista." : "La categoría ya estaba registrada y quedó seleccionada.";
                modal.close();
            } catch (fallo) {
                error.textContent = fallo instanceof SyntaxError ? "No se pudo guardar la categoría. Recarga la página e inténtalo nuevamente." : fallo.message;
                error.hidden = false;
            } finally {
                boton.disabled = false;
                boton.textContent = texto;
            }
        });
    }
});
