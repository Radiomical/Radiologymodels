// Ensayo sin servidor y sin red. Solo se devuelven ediciones sintéticas y estados.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const { chromium } = require(process.env.PLAYWRIGHT_CORE || '../.local/frontend-tools/node_modules/playwright-core');

async function evaluar(browser, datos) {
  const page = await browser.newPage({serviceWorkers:'block'});
  const errores = [];
  page.on('pageerror', () => errores.push('JavaScript'));
  await page.route('**/*', route => { errores.push('red'); return route.abort(); });
  await page.addScriptTag({path:'static/fisicarm/editor/tiptap.min.js'});
  const resultado = await page.evaluate(({formularios, propuestas}) => {
    const politica = document.createElement('meta');
    politica.httpEquiv = 'Content-Security-Policy';
    politica.content = "default-src 'none'; style-src 'unsafe-inline'; form-action 'none'; base-uri 'none'";
    document.head.append(politica);
    function abrir(html) {
      document.body.innerHTML = '<form>' + html + '</form>';
      document.dispatchEvent(new Event('DOMContentLoaded'));
      return [...document.querySelectorAll('.tiptap')].map(n => n.editor);
    }
    const altas = formularios.map(html => {
      const editores = abrir(html);
      const campos = [...document.querySelectorAll('textarea')];
      if (!campos.length || editores.length !== campos.length) throw Error('Falta un editor de alta.');
      for (const [i, editor] of editores.entries()) {
        editor.commands.setContent('<p>Campo <strong>' + (i + 1) + '</strong></p>');
      }
      document.forms[0].dispatchEvent(new Event('submit'));
      const valores = Object.fromEntries(new FormData(document.forms[0]));
      editores.forEach(e => e.destroy());
      return valores;
    });
    const estados = propuestas.map(html => {
      document.body.innerHTML = '<form><textarea data-tiptap="tc"></textarea></form>';
      const campo = document.querySelector('textarea');
      campo.value = html;
      const inicial = campo.value;
      document.dispatchEvent(new Event('DOMContentLoaded'));
      const editor = document.querySelector('.tiptap')?.editor;
      if (!editor) return 'respaldo';
      // Tras una edición y su deshacer deben mantenerse texto, marcas y enlaces.
      const antes = editor.getHTML();
      const cambio = editor.commands.insertContentAt(editor.state.selection.from, 'Ensayo ');
      const escrito = campo.value !== inicial && campo.value.includes('Ensayo');
      const deshecho = editor.commands.undo();
      document.forms[0].dispatchEvent(new Event('submit'));
      const ok = cambio && escrito && deshecho && campo.value === inicial && editor.getHTML() === antes;
      editor.destroy();
      return ok ? 'visual' : 'edicion';
    });
    return {altas, estados};
  }, datos);
  assert.deepEqual(errores, []);
  return resultado;
}

(async () => {
  const datos = JSON.parse(fs.readFileSync(0, 'utf8'));
  const browser = await chromium.launch({channel:'chrome', args:['--disable-background-networking']});
  try { console.log(JSON.stringify(await evaluar(browser, datos))); }
  finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
