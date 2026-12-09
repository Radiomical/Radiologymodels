import { estadoEco } from "../fisica/eco.js";

const porcentaje = new Intl.NumberFormat("es-ES", {style: "percent", minimumFractionDigits: 1});
function svg(tipo, atributos, texto = "") {
    const n = document.createElementNS("http://www.w3.org/2000/svg", tipo);
    for (const [k, v] of Object.entries(atributos)) n.setAttribute(k, v);
    n.textContent = texto;
    return n;
}

// El color sigue a la frecuencia, incluso cuando el pulso invierte las fases.
function flecha({x, y}, color, grosor) {
    const largo = 94 * Math.hypot(x, y);
    const punta = Math.min(7, largo / 2);
    return svg("path", {
        transform: "rotate(" + (-Math.atan2(y, x) * 180 / Math.PI) + ")",
        d: `M0 0 H${largo} m-${punta} -${punta/2} L${largo} 0 l-${punta} ${punta/2}`,
        stroke: color, "stroke-width": grosor, fill: "none", "stroke-linejoin": "round"
    });
}

function iniciar(panel) {
    const leer = clave => panel.querySelector("[data-" + clave + "]");
    const te = leer("te"), t2 = leer("t2"), df = leer("df"), tiempo = leer("tiempo");
    const grafico = leer("curvas"), cursor = svg("g", {});
    const calcular = t => estadoEco(t, +te.value, +t2.value, +df.value, antes);
    let antes = false, fotograma = null, x, y;

    // Solo se remuestrean las curvas cuando cambian los parámetros o la anchura.
    function curvas() {
        const ancho = Math.max(200, Math.round(grafico.getBoundingClientRect().width));
        const alto = ancho < 320 ? 190 : 242;
        const fin = +te.value * 1.25;
        tiempo.max = fin;
        x = t => 32 + (ancho - 47) * t / fin;
        y = m => 31 + (alto - 62) * (1 - m);
        grafico.setAttribute("viewBox", `0 0 ${ancho} ${alto}`);
        grafico.replaceChildren();
        const texto = (cx, cy, valor, ancla = "middle") =>
            grafico.append(svg("text", {x: cx, y: cy, "text-anchor": ancla}, valor));
        for (const m of [0, .25, .5, .75, 1]) {
            grafico.append(svg("line", {x1:x(0), x2:x(fin), y1:y(m), y2:y(m)}));
            texto(26, y(m)+4, 100*m, "end");
        }
        texto(x(0), alto-9, "0 ms");
        for (const [t, titulo] of [[+te.value/2, "180°"], [+te.value, "Eco"]]) {
            grafico.append(svg("line", {x1:x(t), x2:x(t), y1:20, y2:y(0), class:"sim-marca"}));
            texto(x(t), 14, titulo);
            texto(x(t), alto-9, t + " ms");
        }
        // 250 intervalos incluyen exactamente el pulso (100) y el eco (200).
        const puntos = Array.from({length:251}, (_, i) => calcular(fin*i/250));
        for (const [clave, clase] of [["eco","sim-z"], ["libre","sim-xy"]]) {
            const trazo = puntos.map((p,i) => x(fin*i/250) + "," + y(p[clave])).join(" ");
            grafico.append(svg("polyline", {points:trazo, class:clase}));
        }
        grafico.append(cursor);
        mostrar();
    }

    function mostrar() {
        const t = +tiempo.value, mitad = +te.value/2;
        const e = calcular(t);
        const etapa = t === 0 ? "Excitación de 90°" : t < mitad ? "Desfase" :
            t === mitad ? (antes ? "Antes de 180°" : "Después de 180°") :
            t < +te.value ? "Refase" : t === +te.value ? "Eco de espín" : "Tras el eco";
        leer("etapa").textContent = etapa;
        leer("reloj").textContent = t + " ms";
        tiempo.setAttribute("aria-valuetext", t + " ms · " + etapa);
        leer("con").textContent = porcentaje.format(e.eco);
        leer("libre").textContent = porcentaje.format(e.libre);
        leer("flechas").replaceChildren(
            ...e.vectores.map((v,i) => flecha(v, i < 4 ? "#2364bb" : i > 4 ? "#b9490c" : "#8093a7", 2)),
            flecha(e, "#102840", 4)
        );
        cursor.replaceChildren(
            svg("line", {x1:x(t), x2:x(t), y1:y(1), y2:y(0), class:"eco-cursor"}),
            svg("circle", {cx:x(t), cy:y(e.eco), r:6, class:"sim-z"}),
            svg("circle", {cx:x(t), cy:y(e.libre), r:4, class:"sim-xy"})
        );
        // Evita inundar el lector de pantalla durante la animación.
        if (fotograma === null) panel.querySelector(".eco-lectura").textContent =
            etapa + ", " + t + " ms. Con pulso " + porcentaje.format(e.eco) + ", sin pulso " + porcentaje.format(e.libre);
    }

    function parar() {
        cancelAnimationFrame(fotograma);
        fotograma = null;
        leer("play").textContent = "Reproducir";
    }
    function ir(t, previo = false) {
        parar();
        antes = previo;
        tiempo.value = t;
        mostrar();
    }
    function ajustar() {
        for (const control of [te, t2, df]) {
            const valor = control === df ? "±" + df.value + " Hz" : control.value + " ms";
            control.previousElementSibling.value = valor;
            control.setAttribute("aria-valuetext", valor);
        }
        curvas();
    }
    // Al variar TE se conserva el punto relativo de la secuencia, incluido el eco.
    te.oninput = () => {
        parar();
        const fraccion = +tiempo.value / +tiempo.max;
        tiempo.max = +te.value * 1.25;
        tiempo.value = Math.round(fraccion * +tiempo.max);
        ajustar();
    };
    df.oninput = t2.oninput = () => { parar(); ajustar(); };
    tiempo.oninput = () => ir(+tiempo.value);
    leer("antes").onclick = () => ir(+te.value/2, true);
    leer("despues").onclick = () => ir(+te.value/2);
    leer("te-eco").onclick = () => ir(+te.value);
    function reiniciar() {
        parar();
        for (const control of [te,t2,df]) control.value = control.defaultValue;
        // Restaurar la escala antes de elegir TE/2. Un TE anterior corto
        // podría recortar la posición inicial de 40 ms.
        tiempo.max = +te.value * 1.25;
        tiempo.value = +te.value / 2;
        antes = true;
        ajustar();
    }
    leer("reinicio").onclick = reiniciar;
    leer("play").onclick = () => {
        if (fotograma !== null) { parar(); mostrar(); return; }
        if (+tiempo.value === +tiempo.max) tiempo.value = 0;
        antes = false;
        const inicio = performance.now(), desde = +tiempo.value;
        leer("play").textContent = "Pausar";
        // Ocho segundos de reproducción por secuencia completa, a cualquier TE.
        function avanzar(ahora) {
            const t = Math.floor(desde + Math.max(0, ahora-inicio) * +tiempo.max / 8000);
            if (t >= +tiempo.max) { ir(+tiempo.max); return; }
            if (t !== +tiempo.value || t === desde) {
                tiempo.value = t;
                mostrar();
            }
            fotograma = requestAnimationFrame(avanzar);
        }
        fotograma = requestAnimationFrame(avanzar);
    };
    panel.querySelector(".sim-panel").hidden = false;
    reiniciar();
    new ResizeObserver(curvas).observe(panel);
}

document.querySelectorAll("[data-eco]").forEach(iniciar);
