/** Elementos comunes del laboratorio. Cada actividad decide qué magnitudes y dibujos presenta. */
export const tinta = ["#006c68", "#7540a5", "#b64c13", "#20518a"];
export const num = (x, dec = 1) => (Math.abs(x) < 0.5 * 10 ** -dec ? 0 : x)
    .toLocaleString("es-ES", {maximumFractionDigits: dec, useGrouping: false});
export const pct = x => num(100 * x) + " %";
export const serie = (fin, fn, n = 160, inicio = 0) => Array.from({length: n + 1}, (_, i) => {
    const x = inicio + (fin - inicio) * i / n;
    return [x, fn(x)];
});

function html(tipo, texto = "", clase = "") {
    const elemento = document.createElement(tipo);
    elemento.className = clase;
    elemento.textContent = texto;
    return elemento;
}

export function dibujo(ancho, alto, titulo) {
    const s = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    s.setAttribute("viewBox", "0 0 " + ancho + " " + alto);
    s.setAttribute("role", "img");
    s.setAttribute("aria-label", titulo);
    s.trazar = (tipo, atributos, texto = "") => {
        const n = document.createElementNS(s.namespaceURI, tipo);
        for (const [k,v] of Object.entries(atributos)) n.setAttribute(k, v);
        n.textContent = texto;
        s.append(n);
        return n;
    };
    return s;
}

export function vista(titulo, contenido, pie = "") {
    const bloque = html("div", "", "pr-vista");
    bloque.append(html("b", titulo), contenido);
    if (pie) bloque.append(html("small", pie));
    return bloque;
}

/** Gráfico lineal con unidades explícitas. Las series se distinguen también por el trazo. */
export function grafica(titulo, [xmin,xmax], [ymin,ymax], curvas, marca, pie = "") {
    const s = dibujo(350, 212, titulo);
    const x = t => 48 + 276 * (t - xmin) / (xmax - xmin);
    const y = v => 175 - 157 * (v - ymin) / (ymax - ymin);
    const rotulo = (cx,cy,v,ancla) => s.trazar("text", {x:cx,y:cy,"text-anchor":ancla}, num(v,2));
    for (let i=0; i<=4; i++) {
        const v = ymin + (ymax-ymin)*i/4;
        const t = xmin + (xmax-xmin)*i/4;
        s.trazar("line", {x1:48,x2:324,y1:y(v),y2:y(v),class: v === 0 ? "pr-eje" : ""});
        rotulo(42,y(v)+4,v,"end");
        rotulo(x(t),198,t,"middle");
    }
    if (marca !== undefined) s.trazar("line", {x1:x(marca),x2:x(marca),y1:12,y2:175,class:"sim-marca"});
    const leyenda = html("div", "", "pr-leyenda");
    curvas.forEach(([nombre,puntos,soloPuntos],i) => {
        const trazo = puntos.map(([t,v]) => x(t).toFixed(2)+","+y(v).toFixed(2)).join(" ");
        // Distinguir las medidas discretas de las curvas continuas de los modelos.
        if (soloPuntos) {
            for (const [t,v] of puntos) s.trazar("circle",{cx:x(t),cy:y(v),r:4.5,color:tinta[i]});
        } else {
            s.trazar("polyline", {points:trazo, color:tinta[i], "stroke-dasharray":["none","7 4","2 3","10 3"][i]});
        }
        // La marca sigue la curva dibujada. Los valores numéricos usan el cálculo exacto.
        if (marca !== undefined && !soloPuntos && marca>=puntos[0][0] && marca<=puntos.at(-1)[0]) {
            let j = puntos.findIndex(([t])=>t>=marca);
            // En un escalón de gradiente se toma el valor posterior al cambio.
            while (j>=0 && puntos[j+1]?.[0]===marca) j++;
            if (j>=0) {
                const [t1,v1]=puntos[j], [t0,v0]=puntos[Math.max(0,j-1)];
                const v = t1===t0 ? v1 : v0+(v1-v0)*(marca-t0)/(t1-t0);
                s.trazar("circle",{cx:x(marca),cy:y(v),r:4,color:tinta[i]});
            }
        }
        const item = html("span",nombre);
        if (soloPuntos) item.classList.add("pr-medidas");
        item.style.color = tinta[i];
        leyenda.append(item);
    });
    const contenedor = vista(titulo,s,pie);
    s.after(leyenda);
    return contenedor;
}

/** Proyección cartesiana. El signo vertical se invierte porque SVG crece hacia abajo. */
export function reloj(titulo, vectores, ejes, pie) {
    const s = dibujo(300,204,titulo);
    s.trazar("circle",{cx:150,cy:103,r:81,class:"pr-circulo"});
    s.trazar("line",{x1:56,x2:244,y1:103,y2:103});
    s.trazar("line",{x1:150,x2:150,y1:13,y2:193});
    s.trazar("text",{x:248,y:108},ejes[0]);
    s.trazar("text",{x:156,y:14},ejes[1]);
    vectores.forEach(([a,b],i) => {
        const largo = 81*Math.hypot(a,b);
        const punta = Math.min(9,largo/2);
        s.trazar("path", {transform:"translate(150 103) rotate("+(-Math.atan2(b,a)*180/Math.PI)+")",
            d:`M0 0 H${largo} m-${punta} -${punta/2} L${largo} 0 l-${punta} ${punta/2}`,
            stroke:vectores.length>4 ? (i===vectores.length-1 ? "#102840" : i<4 ? "#2364bb" : i===4 ? "#7892a6" : "#b9490c") : tinta[i],
            "stroke-width":vectores.length>4 && i===vectores.length-1 ? 5 : 2.5, fill:"none"});
    });
    return vista(titulo,s,pie);
}

/** Nueve grupos de igual peso. La flecha oscura representa su media vectorial. */
export function abanico(e) {
    return reloj("Fases en el vóxel",[...e.vectores,[e.x,e.y]],["x","y"],
        "Nueve grupos · media en azul oscuro · las flechas alineadas se superponen");
}

/** Matrices sintéticas. Ventana fija [0,1] para poder comparar dos reconstrucciones. */
export function imagen(titulo, datos, ancho, pie, alto = ancho) {
    const lienzo = html("canvas");
    lienzo.width = ancho;
    lienzo.height = alto;
    lienzo.setAttribute("aria-label",titulo);
    lienzo.setAttribute("role","img");
    const ctx = lienzo.getContext("2d");
    const pixels = ctx.createImageData(ancho,alto);
    datos.forEach((v,i) => {
        pixels.data.fill(255*v,4*i,4*i+3);
        pixels.data[4*i+3] = 255;
    });
    ctx.putImageData(pixels,0,0);
    return vista(titulo,lienzo,pie);
}

// Los parámetros son locales a cada instancia, incluso si se repite en un capítulo.
// Cada control define etiqueta, unidad, mínimo, máximo, paso, valor y, opcionalmente, opciones.
export function montar(clave, {controles, acciones, reto, modelo, calcular, animar, limites}) {
    for (const panel of document.querySelectorAll('[data-practica="' + clave + '"]')) {
        const zona = nombre => panel.querySelector("." + nombre);
        const entradas = {};
        let frame = null, play;
        const parametros = () => Object.fromEntries(Object.entries(entradas).map(([k,n]) => [k,+n.value]));
        function pintar() {
            // Una nueva matriz o longitud de tren cambia los índices que se pueden elegir.
            if (limites) for (const [k,max] of Object.entries(limites(parametros()))) entradas[k].max = max;
            const p = parametros();
            for (const [k,n] of Object.entries(entradas)) {
                if (n.tagName === "SELECT") continue;
                const valor = num(p[k],4) + " " + controles[k][1];
                n.previousElementSibling.textContent = valor;
                n.setAttribute("aria-valuetext",valor);
            }
            const {datos, vistas, pista, inactivos = []} = calcular(p);
            for (const [k,n] of Object.entries(entradas)) n.parentElement.hidden = inactivos.includes(k);
            zona("pr-datos").replaceChildren(...datos.map(([nombre,valor]) => {
                const tarjeta = html("div");
                tarjeta.append(html("span",nombre),html("strong",valor));
                return tarjeta;
            }));
            zona("pr-vistas").replaceChildren(...vistas);
            zona("pr-pistas").textContent = pista;
        }
        function parar() {
            cancelAnimationFrame(frame);
            frame = null;
            if (play) play.textContent = "Reproducir";
            zona("pr-datos").setAttribute("aria-live","polite");
        }
        function aplicar(valores) {
            parar();
            if (limites) {
                for (const [k,max] of Object.entries(limites({...parametros(),...valores}))) entradas[k].max = max;
            }
            for (const [k,v] of Object.entries(valores)) entradas[k].value = v;
            pintar();
        }
        for (const [k,[nombre,unidad,min,max,paso,inicial,opciones]] of Object.entries(controles)) {
            const etiqueta = html("label",nombre);
            const n = html(opciones ? "select" : "input");
            if (opciones) {
                for (const [v,txt] of Object.entries(opciones)) n.add(new Option(txt,v));
            } else {
                Object.assign(n,{type:"range",min,max,step:paso});
                etiqueta.append(html("span","","pr-valor"));
            }
            n.dataset.campo = k;
            n.setAttribute("aria-label",nombre + (unidad ? " ("+unidad+")" : ""));
            n.value = inicial;
            n.oninput = () => { parar(); pintar(); };
            entradas[k] = n;
            etiqueta.append(n);
            zona("sim-controles").append(etiqueta);
        }
        function boton(texto, accion) {
            const b = html("button",texto);
            b.type = "button";
            b.onclick = accion;
            zona("sim-acciones").append(b);
            return b;
        }
        if (animar) play = boton("Reproducir", () => {
            if (frame !== null) { parar(); pintar(); return; }
            const n = entradas[animar];
            const inicio = performance.now(), desde = +n.value === +n.max ? +n.min : +n.value;
            play.textContent = "Pausar";
            zona("pr-datos").setAttribute("aria-live","off");
            // Una pasada de ocho segundos. El movimiento solo comienza a petición del lector.
            function avanzar(ahora) {
                const t = desde + Math.max(0,ahora-inicio)*(n.max-n.min)/8000;
                if (t >= +n.max) { aplicar({[animar]:+n.max}); return; }
                const anterior = n.value;
                n.value = t;
                if (n.value !== anterior) pintar();
                frame = requestAnimationFrame(avanzar);
            }
            frame = requestAnimationFrame(avanzar);
        });
        for (const [nombre,fn] of Object.entries(acciones)) boton(nombre, () => aplicar(fn(parametros())));
        const inicio = parametros();
        boton("Reiniciar", () => aplicar(inicio)).dataset.reinicio = "";
        zona("pr-reto").append(html("b","Prueba esto. "),reto);
        for (const parrafo of modelo) zona("pr-modelo").append(html("p",parrafo));
        pintar();
        zona("sim-panel").hidden = false;
        zona("pr-carga").remove();
    }
}
