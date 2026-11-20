document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("form").forEach((formulario) => {
        formulario.addEventListener("submit", () => {
            const boton = formulario.querySelector("button[type='submit'], button:not([type])");
            if (boton && !boton.disabled) {
                boton.dataset.textoOriginal = boton.textContent;
                boton.textContent = "Procesando...";
                boton.disabled = true;
            }
        });
    });

    document.querySelectorAll(".alerta").forEach((alerta) => {
        if (!alerta.dataset.bloqueoSegundos) {
            window.setTimeout(() => alerta.remove(), 5000);
        }
    });

    const bloqueo = document.querySelector("[data-bloqueo-segundos]");
    if (bloqueo) {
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
});

