/* Controles exclusivos de la edición privada de Física RM. */
(() => {
    "use strict";
    const porId = id => document.getElementById(id);
    const archivo = porId("id_imagen");
    if (archivo) {
        // La vista previa se crea en el navegador. El archivo solo se envía al guardar.
        const imagen = document.createElement("img");
        imagen.alt = "Vista previa de la nueva imagen";
        imagen.hidden = true;
        archivo.after(imagen);
        archivo.addEventListener("change", () => {
            if (imagen.src) URL.revokeObjectURL(imagen.src);
            const fichero = archivo.files[0];
            imagen.hidden = !fichero || !["image/png", "image/jpeg"].includes(fichero.type);
            if (!imagen.hidden) imagen.src = URL.createObjectURL(fichero);
        });
    }

    const acciones = porId("acciones-tabla");
    if (acciones && window.CKEDITOR) {
        // CKEditor inicializa sus comandos después de cargar el iframe.
        const conectar = editor => {
            if (editor.name !== "id_contenido") return;
            acciones.hidden = false;
            for (const boton of acciones.querySelectorAll("button")) {
                const nombre = boton.dataset.orden;
                const actualizar = () => {
                    boton.disabled = !editor.getCommand(nombre) ||
                        !editor.getSelection()?.getStartElement()?.getAscendant("table", true);
                };
                editor.on("selectionChange", actualizar);
                actualizar();
                boton.onclick = () => {
                    editor.focus();
                    editor.execCommand(nombre);
                    actualizar();
                };
            }
        };
        const editor = CKEDITOR.instances.id_contenido;
        if (editor?.status === "ready") conectar(editor);
        else CKEDITOR.on("instanceReady", evento => conectar(evento.editor));
    }

    const panel = porId("editor-formula");
    if (!panel) return;
    const campo = porId("id_contenido");
    const lista = porId("simbolo");
    const entrada = porId("valor-simbolo");
    const vista = porId("vista-formula");
    const aviso = porId("aviso-formula");
    const historial = [];
    let xml, math, elementos, indice = 0;
    const avanzadas = document.createElement("details");
    const titulo = document.createElement("summary");
    titulo.textContent = "Editar código MathML";
    campo.before(avanzadas);
    avanzadas.append(titulo, campo.labels[0], campo);
    panel.hidden = false;

    function seleccionar(i) {
        indice = i;
        lista.selectedIndex = i;
        const valor = elementos[i]?.textContent || "";
        if (entrada.value !== valor) entrada.value = valor;
        entrada.disabled = !elementos.length;
        vista.querySelectorAll("mi,mn,mo").forEach((n, k) => n.classList.toggle("activo", k === i));
    }

    /** Reconstruye solo nodos matemáticos permitidos. Nunca inserta el XML como HTML. */
    function representar(nodo) {
        const copia = document.createElementNS("http://www.w3.org/1998/Math/MathML", nodo.tagName);
        for (const atributo of ["accent", "stretchy"]) {
            if (nodo.hasAttribute(atributo)) copia.setAttribute(atributo, nodo.getAttribute(atributo));
        }
        if (["mi", "mn", "mo"].includes(nodo.tagName)) {
            copia.textContent = nodo.textContent;
            copia.onclick = () => { seleccionar(elementos.indexOf(nodo)); entrada.select(); };
        } else {
            for (const hijo of nodo.children) copia.append(representar(hijo));
        }
        return copia;
    }

    function mostrar() {
        elementos = Array.from(math.querySelectorAll("mi,mn,mo"));
        lista.replaceChildren(...elementos.map((n, i) => new Option((i + 1) + " · " + n.textContent, i)));
        // Algunos párrafos del Word incluyen una numeración antes de la fórmula.
        // Los nodos de texto se muestran como texto y se conservan al guardar.
        vista.replaceChildren(...Array.from(xml.documentElement.childNodes,
            n => n === math ? representar(n) : document.createTextNode(n.textContent)));
        aviso.textContent = elementos.length ? "" : "Empieza añadiendo una variable o un número.";
        seleccionar(Math.min(indice, elementos.length - 1));
    }

    function leer() {
        const fuente = campo.value.trim() || "<p><math/></p>";
        xml = new DOMParser().parseFromString(fuente.includes("<!") ? "" : fuente, "application/xml");
        math = xml.querySelector("p > math");
        const permitidos = ["mi","mn","mo","msub","msup","mfrac","msqrt","mrow","mover","munder","msubsup"];
        const valido = !fuente.includes("<!") && xml.documentElement.tagName === "p" &&
            xml.documentElement.children.length === 1 && math &&
            Array.from(math.querySelectorAll("*")).every(n => permitidos.includes(n.tagName));
        panel.querySelectorAll("button,input,select").forEach(n => { n.disabled = !valido; });
        if (valido) mostrar();
        else {
            vista.replaceChildren();
            aviso.textContent = "Revisa el código MathML para activar la edición visual.";
            avanzadas.open = true;
        }
    }

    function guardarCambio() {
        historial.push(campo.value);
        if (historial.length > 100) historial.shift();
        campo.value = new XMLSerializer().serializeToString(xml.documentElement);
        mostrar();
    }

    lista.onchange = () => seleccionar(lista.selectedIndex);
    entrada.oninput = () => {
        elementos[indice].textContent = entrada.value;
        guardarCambio();
    };
    campo.oninput = leer;
    panel.onclick = evento => {
        const accion = evento.target.dataset.accion;
        if (!accion) return;
        if (accion === "deshacer") {
            if (historial.length) { campo.value = historial.pop(); leer(); }
            return;
        }
        const actual = elementos[indice];
        const ejemplos = {mi: "x", mn: "1", mo: "="};
        if (accion in ejemplos) {
            const nuevo = xml.createElement(accion);
            nuevo.textContent = ejemplos[accion];
            math.append(nuevo);
            indice = elementos.length;
        } else if (!actual) return;
        else if (accion === "quitar") {
            // Si el elemento es parte de una fracción o un índice, retiramos
            // la estructura completa para no dejar argumentos incompletos.
            let quitar = actual;
            while (quitar.parentNode !== math &&
                   !(quitar.parentNode.tagName === "mrow" && quitar.parentNode.children.length > 1)) {
                quitar = quitar.parentNode;
            }
            if (quitar !== actual && !window.confirm("Se quitará el grupo matemático que contiene este elemento. ¿Continuar?")) return;
            quitar.remove();
        } else {
            const grupo = xml.createElement(accion);
            actual.replaceWith(grupo);
            grupo.append(actual);
            if (accion !== "msqrt") {
                const segundo = xml.createElement("mn");
                segundo.textContent = accion === "msup" ? "2" : "1";
                grupo.append(segundo);
                indice++;
            }
        }
        guardarCambio();
        entrada.select();
    };
    leer();
})();
