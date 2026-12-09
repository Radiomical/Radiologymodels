// Medir qué ocurriría al reutilizar el perfil de texto de Física RM sin adaptarlo.
// No se guarda HTML. El servidor de Django no se inicia y Chrome no puede salir a Internet.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const { chromium } = require(process.env.PLAYWRIGHT_CORE || '../.local/frontend-tools/node_modules/playwright-core');
const muestras = JSON.parse(fs.readFileSync(0, 'utf8'));

async function auditar(browser) {
  const page = await browser.newPage({serviceWorkers:'block'});
  let errores = 0;
  page.on('pageerror', () => errores++);
  await page.route('**/*', route => route.abort());
  await page.addScriptTag({path:'static/fisicarm/editor/tiptap.min.js'});
  const filas = await page.evaluate(registros => {
    // Bloquear también recursos locales, esquemas data:, formularios y manejadores en línea.
    const politica = document.createElement('meta');
    politica.httpEquiv = 'Content-Security-Policy';
    politica.content = "default-src 'none'; style-src 'unsafe-inline'; form-action 'none'; base-uri 'none'";
    document.head.append(politica);
    // Un alta de blog puede tener ocho campos. Medir la cobertura del inicializador actual.
    document.body.innerHTML = '<form class="editor-rm">' + '<textarea data-tiptap="texto"></textarea>'.repeat(8) + '</form>';
    document.dispatchEvent(new Event('DOMContentLoaded'));
    const editores = document.querySelectorAll('.tiptap');
    const iniciados = editores.length;
    editores.forEach(n => n.editor.destroy());
    const parsear = html => new DOMParser().parseFromString(html, 'text/html').body;
    function atributos(cuerpo, selector, nombre) {
      return JSON.stringify([...cuerpo.querySelectorAll(selector)].map(n => n.getAttribute(nombre)));
    }
    function evaluar(html) {
      document.body.innerHTML = '<form class="editor-rm"><textarea data-tiptap="texto"></textarea></form>';
      const campo = document.querySelector('textarea');
      campo.value = html;
      const original = campo.value; // El navegador normaliza CRLF al leer un textarea.
      const antes = parsear(original);
      const indicadores = ['img', 'table', '[style]', 'a[href]'].map(s => Number(Boolean(antes.querySelector(s))));
      document.dispatchEvent(new Event('DOMContentLoaded'));
      campo.form.dispatchEvent(new Event('submit'));
      if (campo.value !== original) throw new Error('El editor alteró el campo al abrirlo sin cambios.');
      const editor = document.querySelector('.tiptap')?.editor;
      const [imagenes, tablas, estilos, enlaces] = indicadores;
      const datos = {evaluados:1, imagenes, tablas, estilos, enlaces, saltosNormalizados:Number(original !== html)};
      if (!editor) {
        if (campo.hidden || !document.querySelector('.help')) throw new Error('No se pudo iniciar el diagnóstico.');
        return {...datos, respaldo:1};
      }
      // getHTML fuerza la serialización que se usaría tras editar. No enviar el resultado a Django.
      const salida = editor.getHTML();
      editor.destroy();
      const despues = parsear(salida);
      const difiere = (selector, atributo) => Number(atributos(antes, selector, atributo) !== atributos(despues, selector, atributo));
      return {...datos, visual:1, distintos:Number(original !== salida),
        cambiaTexto:Number(antes.textContent !== despues.textContent),
        cambiaImagen:difiere('img','src'), cambiaEnlace:difiere('a','href'), cambiaEstilo:difiere('[style]','style'),
        cambiaTabla:Number(antes.querySelectorAll('table').length !== despues.querySelectorAll('table').length)};
    }
    const comparacion = registros.map(contenidos => {
      const total = {};
      for (const html of contenidos) {
        for (const [clave, valor] of Object.entries(evaluar(html))) total[clave] = (total[clave] || 0) + valor;
      }
      total.articulosConDiferencias = Number(Boolean(total.respaldo || total.distintos || total.saltosNormalizados));
      return total;
    });
    return {comparacion, iniciados};
  }, muestras);
  assert.equal(errores, 0, 'Error de JavaScript durante la comparación');
  console.error('Formulario sintético de ocho campos. Editores iniciados:', filas.iniciados);
  return filas.comparacion;
}

(async () => {
  const browser = await chromium.launch({channel:'chrome', args:['--disable-background-networking']});
  try { console.log(JSON.stringify(await auditar(browser))); }
  finally { await browser.close(); }
})().catch(error => { console.error(error.message); process.exitCode = 1; });
