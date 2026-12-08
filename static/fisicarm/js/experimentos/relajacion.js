import { curvas, magnetizacion } from "../fisica/relajacion.js";

const porcentaje = new Intl.NumberFormat("es-ES", {
    style: "percent", minimumFractionDigits: 1, maximumFractionDigits: 1
});

function nodo(tipo, atributos, texto) {
    const n = document.createElementNS("http://www.w3.org/2000/svg", tipo);
    for (const [clave, valor] of Object.entries(atributos)) n.setAttribute(clave, valor);
    if (texto !== undefined) n.textContent = texto;
    return n;
}

/** Cada bloque mantiene su propio tiempo y sus escalas, incluso si se repite en un capítulo. */
function iniciar(panel) {
    const buscar = selector => panel.querySelector(selector);
    const t1 = buscar("[data-t1]");
    const t2 = buscar("[data-t2]");
    const tiempo = buscar("[data-t]");
    const zoom = buscar("[data-zoom]");
    const svg = buscar("svg");
    const marcador = nodo("g", {});
    let x, y;

    function mostrarValores() {
        const t = tiempo.valueAsNumber;
        const {mz, mxy} = magnetizacion(t, t1.valueAsNumber, t2.valueAsNumber);
        for (const control of [t1, t2, tiempo]) {
            const valor = control.value + " ms";
            control.previousElementSibling.value = valor;
            control.setAttribute("aria-valuetext", valor);
        }
        buscar("[data-mz]").textContent = porcentaje.format(mz);
        buscar("[data-mxy]").textContent = porcentaje.format(mxy);
        marcador.replaceChildren(
            nodo("line", {x1:x(t), x2:x(t), y1:y(0), y2:y(1), class:"sim-marca"}),
            nodo("circle", {cx:x(t), cy:y(mz), r:5, class:"sim-z"}),
            nodo("circle", {cx:x(t), cy:y(mxy), r:5, class:"sim-xy"})
        );
    }

    function dibujar() {
        const ancho = Math.max(220, Math.round(svg.getBoundingClientRect().width));
        const alto = ancho < 460 ? 222 : 270;
        const fin = Number(tiempo.max);
        // El eje vertical usa 0–1 en el modelo y crece hacia abajo en SVG.
        x = t => 37 + (ancho - 58) * t / fin;
        y = m => 13 + (alto - 58) * (1 - m);
        svg.setAttribute("viewBox", [0, 0, ancho, alto].join(" "));
        const fondo = nodo("g", {});
        for (const nivel of [0, 25, 50, 75, 100]) {
            const py = y(nivel / 100);
            fondo.append(nodo("line", {x1:x(0), x2:x(fin), y1:py, y2:py}),
                nodo("text", {x:26, y:py+4, "text-anchor":"end"}, nivel));
        }
        const pasos = ancho >= 480 ? (fin === 500 ? 5 : 6) : (fin === 500 ? 2 : 3);
        for (let i = 0; i <= pasos; i++) {
            const t = fin * i / pasos;
            fondo.append(nodo("text", {x:x(t), y:alto-25, "text-anchor":"middle"}, t));
        }
        fondo.append(nodo("text", {x:x(fin/2), y:alto-5, "text-anchor":"middle"}, "Tiempo (ms)"));
        const puntos = curvas(t1.valueAsNumber, t2.valueAsNumber, fin);
        function linea(clave, clase) {
            const coords = puntos.map(p => x(p.t).toFixed(2) + "," + y(p[clave]).toFixed(2));
            return nodo("polyline", {points:coords.join(" "), class:clase});
        }
        svg.replaceChildren(fondo, linea("mz", "sim-z"), linea("mxy", "sim-xy"), marcador);
        mostrarValores();
    }

    function escala(corta) {
        // La escala permanece fija al mover T1 o T2 para poder comparar pendientes.
        tiempo.max = corta ? "500" : "3000";
        zoom.setAttribute("aria-pressed", String(corta));
        zoom.textContent = corta ? "Ver hasta 3000 ms" : "Primeros 500 ms";
        dibujar();
    }

    t1.oninput = t2.oninput = dibujar;
    tiempo.oninput = mostrarValores;
    zoom.onclick = () => escala(tiempo.max !== "500");
    for (const boton of panel.querySelectorAll("[data-ir]")) {
        boton.onclick = () => {
            const destino = boton.dataset.ir === "t1" ? t1 : t2;
            if (destino.valueAsNumber > Number(tiempo.max)) escala(false);
            tiempo.value = destino.value;
            mostrarValores();
        };
    }
    buscar("[data-reinicio]").onclick = () => {
        for (const control of [t1, t2, tiempo]) control.value = control.defaultValue;
        escala(false);
    };
    buscar(".sim-panel").hidden = false;
    dibujar();
    // Solo se recalcula la geometría si cambia la anchura disponible.
    let anterior = svg.clientWidth;
    new ResizeObserver(() => {
        if (svg.clientWidth !== anterior) {
            anterior = svg.clientWidth;
            dibujar();
        }
    }).observe(svg);
}

document.querySelectorAll("[data-relajacion]").forEach(iniciar);
