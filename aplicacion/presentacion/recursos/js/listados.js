document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("[data-listado-dinamico]").forEach((seccion) => {
        const formulario = seccion.querySelector("[data-filtros-listado]");
        const resultados = seccion.querySelector("[data-resultados-listado]");
        const estado = seccion.querySelector("[data-estado-listado]");
        let espera, solicitud, version = 0;

        const direccion = (pagina = 1) => {
            const url = new URL(formulario.action);
            const datos = new FormData(formulario);
            for (const [campo, valor] of datos) {
                if (campo.endsWith("_op") && !String(datos.get(campo.slice(0, -3)) || "").trim()) continue;
                if (String(valor).trim()) url.searchParams.set(campo, String(valor).trim());
            }
            url.searchParams.set("pagina", pagina);
            return url;
        };
        const actualizar = async (url) => {
            solicitud?.abort();
            solicitud = new AbortController();
            const actual = ++version;
            resultados.setAttribute("aria-busy", "true");
            estado.textContent = "Actualizando resultados…";
            try {
                const respuesta = await fetch(url, { signal: solicitud.signal, headers: { "X-Listado-Parcial": "1" } });
                if (respuesta.redirected && new URL(respuesta.url).pathname === "/login") { window.location.assign(respuesta.url); return; }
                if (!respuesta.ok) throw new Error("respuesta");
                const contenido = await respuesta.text();
                if (actual !== version) return;
                resultados.innerHTML = contenido;
                history.replaceState(null, "", url.pathname + url.search);
                estado.textContent = "";
            } catch (error) {
                if (error.name !== "AbortError" && actual === version) estado.textContent = "No se pudieron actualizar los resultados. Vuelve a modificar un filtro para intentarlo nuevamente.";
            } finally {
                if (actual === version) resultados.setAttribute("aria-busy", "false");
            }
        };
        const filtrar = () => { window.clearTimeout(espera); actualizar(direccion()); };
        formulario.querySelectorAll("input").forEach((campo) => campo.addEventListener("input", () => {
            window.clearTimeout(espera);
            solicitud?.abort();
            ++version;
            espera = window.setTimeout(filtrar, 250);
        }));
        formulario.querySelectorAll("select").forEach((campo) => campo.addEventListener("change", filtrar));
        formulario.addEventListener("submit", (evento) => { evento.preventDefault(); filtrar(); });
        resultados.addEventListener("click", (evento) => {
            const enlace = evento.target.closest(".paginacion a");
            if (!enlace || evento.ctrlKey || evento.metaKey || evento.shiftKey || evento.altKey || evento.button !== 0) return;
            evento.preventDefault();
            if (enlace.getAttribute("aria-disabled") === "true") return;
            window.clearTimeout(espera);
            const pagina = new URL(enlace.href).searchParams.get("pagina") || 1;
            const actual = new URL(window.location.href); actual.searchParams.delete("pagina");
            const proxima = direccion(pagina); const filtros = new URL(proxima); filtros.searchParams.delete("pagina");
            actual.searchParams.sort(); filtros.searchParams.sort();
            actualizar(actual.search === filtros.search ? proxima : direccion());
        });
    });
});
