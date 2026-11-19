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
        window.setTimeout(() => alerta.remove(), 5000);
    });
});

