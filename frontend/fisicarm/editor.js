// Formularios locales de Física RM y Física TC. La lectura pública no carga este módulo.
import { Editor } from '@tiptap/core';
import StarterKit from '@tiptap/starter-kit';
import Subscript from '@tiptap/extension-subscript';
import Superscript from '@tiptap/extension-superscript';
import { Table, TableRow, TableHeader, TableCell } from '@tiptap/extension-table';

function extensiones(tipo) {
  const epigrafe = tipo === 'epigrafe';
  const lista = [
    StarterKit.configure({
      blockquote: false, code: false, codeBlock: false, horizontalRule: false, strike: false,
      trailingNode: false, heading: tipo === 'tc' ? {levels: [4]} : epigrafe ? {levels: [2, 3, 4]} : false,
      bulletList: epigrafe ? false : {}, orderedList: epigrafe ? false : {},
      link: { openOnClick: false, autolink: false, linkOnPaste: false,
        HTMLAttributes: {target: null, rel: null, class: null} },
    }), Subscript, Superscript,
  ];
  if (tipo === 'tabla' || tipo === 'tc') {
    // El servidor admite una tabla sencilla, sin colgroup, estilos ni celdas combinadas.
    lista.push(Table.extend({renderHTML: () => ['table', ['tbody', 0]]}), TableRow,
      TableHeader.extend({renderHTML: () => ['th', 0]}), TableCell.extend({renderHTML: () => ['td', 0]}));
  }
  return lista;
}

function nodo(etiqueta, clase, texto = '') {
  const n = document.createElement(etiqueta);
  n.className = clase;
  n.textContent = texto;
  return n;
}

// Comparar antes de habilitar la edición. El esquema visual no debe perder texto,
// enlaces, marcadores de fórmulas ni filas al interpretar el HTML existente.
function firma(html) {
  const doc = new DOMParser().parseFromString(html, 'text/html');
  // Word divide a veces un único enlace en tramos consecutivos con el mismo destino.
  // Comparar las marcas por intervalo de texto aunque el navegador reúna las etiquetas.
  const tramos = [];
  const lector = doc.createTreeWalker(doc.body, NodeFilter.SHOW_TEXT);
  while (lector.nextNode()) {
    const texto = lector.currentNode;
    const marcas = [];
    for (let n = texto.parentElement; n !== doc.body; n = n.parentElement) {
      if (n.localName === 'a') marcas.push('a:' + n.getAttribute('href'));
      else if (['strong', 'u', 'em', 'sup', 'sub'].includes(n.localName)) marcas.push(n.localName);
    }
    const clave = JSON.stringify(marcas.sort());
    if (tramos.at(-1)?.[0] === clave) tramos.at(-1)[1] += texto.data;
    else tramos.push([clave, texto.data]);
  }
  const estructura = [...doc.querySelectorAll('h2, h3, h4, ol, ul, li, br, tr, td, th')]
    .map(n => [n.localName, n.textContent]);
  return JSON.stringify([tramos, estructura]);
}

function iniciar(campo) {
  const tipo = campo.dataset.tiptap;
  const caja = nodo('div', 'rm-editor');
  const barra = nodo('div', 'rm-barra');
  barra.setAttribute('role', 'group');
  barra.setAttribute('aria-label', 'Formato de ' + (campo.labels[0]?.textContent || 'bloque'));
  const area = nodo('div', 'rm-escritura');
  const estado = nodo('div', 'rm-estado', 'Pega como texto sin formato. Usa Ctrl+Z para deshacer.');
  estado.setAttribute('role', 'status');
  caja.append(barra, area, estado);
  const original = campo.value;
  const tabla = '<table><tbody><tr><th></th><th></th></tr><tr><td></td><td></td></tr></tbody></table>';
  const editor = new Editor({
    element: area, extensions: extensiones(tipo), content: original || (tipo === 'tabla' ? tabla : '<p></p>'),
    parseOptions: {preserveWhitespace: true}, enableInputRules: false, enablePasteRules: false,
    editorProps: {
      attributes: {role: 'textbox', 'aria-label': campo.labels[0]?.textContent || 'Contenido',
        'aria-multiline': 'true', lang: 'es'},
      // Evitar introducir el HTML arbitrario del portapapeles o recursos externos.
      handlePaste(_view, evento) {
        const texto = evento.clipboardData?.getData('text/plain');
        if (texto) {
          const partes = [];
          for (const [i, linea] of texto.split(/\r?\n/).entries()) {
            if (i) partes.push(tipo === 'epigrafe' ? {type:'text', text:' '} : {type:'hardBreak'});
            if (linea) partes.push({type:'text', text:linea});
          }
          editor.commands.insertContent(partes);
        }
        return true;
      },
      handleDrop: () => true,
      handleKeyDown: (_, e) => tipo === 'epigrafe' && e.key === 'Enter',
    },
  });
  if (original && firma(original) !== firma(editor.getHTML())) {
    editor.destroy();
    campo.before(nodo('p', 'help', 'Se conserva el código original porque el formato requiere revisión.'));
    return;
  }
  const inicial = editor.state.doc;
  const activos = [];
  function boton(nombre, accion, marca, atributos) {
    const b = nodo('button', '', nombre);
    b.type = 'button';
    b.onmousedown = e => e.preventDefault();
    b.onclick = accion;
    if (marca) activos.push(() => b.setAttribute('aria-pressed', editor.isActive(marca, atributos)));
    barra.append(b);
  }
  const ejecutar = comando => () => editor.chain().focus()[comando]().run();
  if (tipo === 'epigrafe') {
    for (const level of [2, 3, 4]) {
      boton('H' + level, () => editor.chain().focus().setHeading({level}).run(), 'heading', {level});
    }
  }
  for (const [titulo, marca, comando] of [
    ['Negrita', 'bold', 'toggleBold'], ['Cursiva', 'italic', 'toggleItalic'],
    ['Subrayado', 'underline', 'toggleUnderline'], ['Subíndice', 'subscript', 'toggleSubscript'],
    ['Superíndice', 'superscript', 'toggleSuperscript'],
  ]) boton(titulo, ejecutar(comando), marca);
  if (tipo !== 'epigrafe') {
    boton('Viñetas', ejecutar('toggleBulletList'), 'bulletList');
    boton('Numeración', ejecutar('toggleOrderedList'), 'orderedList');
  }
  boton('Enlace', () => {
    const url = window.prompt('Dirección del enlace (https:// o http://)', editor.getAttributes('link').href || 'https://');
    if (url === null) return;
    if (!/^https?:\/\//i.test(url.trim()) || !URL.canParse(url.trim())) {
      estado.textContent = 'Introduce una dirección web válida con http:// o https://.';
      return;
    }
    const cadena = editor.chain().focus().extendMarkRange('link');
    if (editor.state.selection.empty && !editor.isActive('link')) cadena.insertContent({type:'text', text:url.trim(),
      marks:[{type:'link', attrs:{href:url.trim()}}]}).run();
    else cadena.setLink({href:url.trim()}).run();
  }, 'link');
  boton('Quitar enlace', () => editor.chain().focus().extendMarkRange('link').unsetLink().run());
  boton('Deshacer', ejecutar('undo'));
  boton('Rehacer', ejecutar('redo'));
  if (tipo === 'tc') {
    // La plantilla pública utiliza H3 para el título de cada sección.
    boton('H4', () => editor.chain().focus().toggleHeading({level:4}).run(), 'heading', {level:4});
    boton('Insertar tabla', () => {
      if (!editor.isActive('table')) editor.chain().focus().insertTable({rows:2, cols:2}).run();
    });
    boton('Quitar tabla', ejecutar('deleteTable'));
  }
  if (tipo === 'tabla' || tipo === 'tc') {
    for (const [titulo, comando] of [['Añadir fila debajo', 'addRowAfter'], ['Añadir columna a la derecha', 'addColumnAfter'],
      ['Eliminar fila', 'deleteRow'], ['Eliminar columna', 'deleteColumn']]) {
      boton(titulo, () => {
        // Con varias tablas solo importa la que contiene la selección de este editor.
        if (!editor.isActive('table')) return;
        const {node} = editor.view.domAtPos(editor.state.selection.from);
        const t = (node.nodeType === 1 ? node : node.parentElement).closest('table');
        if ((comando === 'deleteRow' && t?.rows.length === 1) ||
            (comando === 'deleteColumn' && t?.rows[0].cells.length === 1)) {
          estado.textContent = 'Conserva al menos una fila y una columna.';
          return;
        }
        ejecutar(comando)();
      });
    }
  }
  // Si el usuario solo cambia la posición o deshace su edición, enviar el HTML original.
  function sincronizar() {
    campo.value = editor.state.doc.eq(inicial) ? original : editor.getHTML();
  }
  editor.on('transaction', () => activos.forEach(actualizar => actualizar()));
  editor.on('update', sincronizar);
  campo.form.addEventListener('submit', sincronizar);
  activos.forEach(actualizar => actualizar());
  campo.after(caja);
  campo.required = false;
  campo.hidden = true;
  campo.labels[0]?.addEventListener('click', e => { e.preventDefault(); editor.commands.focus(); });
}

document.addEventListener('DOMContentLoaded', () => {
  // Cada llamada conserva su propio documento, barra, historial y campo de envío.
  for (const campo of document.querySelectorAll('textarea[data-tiptap]')) {
    if (!campo.hidden) iniciar(campo);
  }
});
