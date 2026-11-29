document.addEventListener("DOMContentLoaded", () => {
    const modal = document.querySelector("#modal-pasarela");
    document.querySelector("[data-abrir-pasarela]")?.addEventListener("click", () => modal.showModal());
    modal?.querySelectorAll("[data-cerrar-pasarela]").forEach((boton) => boton.addEventListener("click", () => modal.close()));
    const formulario = document.querySelector("[data-politica-precios]");
    if (!formulario) return;
    const dinero = (valor) => `S/ ${valor.toLocaleString("es-PE", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
    const actualizar = () => {
        formulario.querySelectorAll(".fila-politica").forEach((fila) => {
            const activa = fila.querySelector("input[type='radio']").checked;
            fila.classList.toggle("seleccionada", activa);
            fila.querySelectorAll("input[type='number']").forEach((campo) => { campo.disabled = !activa; campo.required = activa; });
        });
        const porcentaje = Number(formulario.elements.porcentaje.value);
        const factor = Number(formulario.elements.factor.value);
        formulario.querySelector("[data-ejemplo-descuento]").textContent = Number.isFinite(porcentaje) && porcentaje >= 0 && porcentaje <= 100 ? `Con ${porcentaje} %, S/ 100 pasa a ${dinero(100 * (1 - porcentaje / 100))}.` : "Ingresa un porcentaje de 0 a 100.";
        formulario.querySelector("[data-ejemplo-factor]").textContent = Number.isFinite(factor) && factor > 0 ? `Con factor ${factor}, S/ 100 pasa a ${dinero(100 * factor)}.` : "Ingresa un factor mayor que cero.";
    };
    formulario.addEventListener("change", actualizar);
    formulario.addEventListener("input", actualizar);
    actualizar();
});
