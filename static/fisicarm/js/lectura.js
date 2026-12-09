/* Solo las fórmulas que desbordan necesitan una parada del teclado.
   Volver a medir al cambiar el ancho o al terminar de cargar las fuentes. */
(() => {
    const formulas = document.querySelectorAll(".rm-texto math");
    if (!formulas.length) return;
    function actualizar(formula) {
        if (formula.scrollWidth > formula.clientWidth + 1) {
            formula.setAttribute("tabindex", "0");
        } else {
            formula.removeAttribute("tabindex");
        }
    }
    const cambios = new ResizeObserver(entradas => {
        for (const {target} of entradas) actualizar(target);
    });
    for (const formula of formulas) cambios.observe(formula);
    document.fonts.ready.then(() => formulas.forEach(actualizar));
})();
