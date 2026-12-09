// Las vistas proceden de una sesión OTP temporal. No escribir borradores ni cookies en disco.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const { chromium } = require(process.env.PLAYWRIGHT_CORE || '../.local/frontend-tools/node_modules/playwright-core');
const { paginas, imagenes, modulos } = JSON.parse(fs.readFileSync(0, 'utf8'));
const origen = 'http://127.0.0.1:8397';
const raiz = path.resolve('static');

async function verificar(browser, ancho) {
  const page = await browser.newPage({viewport:{width:ancho, height:900}, serviceWorkers:'block',
    reducedMotion:'reduce', locale:'es-ES'});
  const errores = [], activos = new Set(), figuras = new Set();
  page.on('pageerror', e => errores.push(e.message));
  await page.route('**/*', route => {
    const url = new URL(route.request().url()), ruta = url.pathname;
    if (url.origin === origen && route.request().method() === 'GET') {
      if (Object.hasOwn(paginas, ruta)) return route.fulfill({body:paginas[ruta], contentType:'text/html; charset=utf-8'});
      if (Object.hasOwn(imagenes, ruta)) {
        figuras.add(ruta);
        const body = Buffer.from(imagenes[ruta], 'base64');
        return route.fulfill({body, contentType:body[0] === 255 ? 'image/jpeg' : 'image/png'});
      }
      if (ruta.startsWith('/static/')) {
        const archivo = path.resolve(raiz, decodeURIComponent(ruta.slice(8)));
        if (archivo.startsWith(raiz + path.sep) && fs.existsSync(archivo)) return route.fulfill({path:archivo});
      }
    }
    errores.push('Solicitud inesperada de tipo ' + route.request().resourceType());
    return route.abort();
  });
  let formulas = 0, paneles = 0;
  for (const ruta of Object.keys(paginas)) {
    await page.goto(origen + ruta);
    const resultado = await page.evaluate(async () => {
      const articulo = document.querySelector('article.article');
      const imgs = [...articulo.querySelectorAll('img')];
      await Promise.all(imgs.map(img => { img.loading = 'eager'; return img.decode(); }));
      const ecuaciones = [...articulo.querySelectorAll('math')];
      if (ecuaciones.some(m => !m.getBoundingClientRect().width || !m.getBoundingClientRect().height)) {
        throw new Error('Fórmula sin dimensiones');
      }
      const claves = [];
      for (const panel of articulo.querySelectorAll('.rm-sim')) {
        const clave = panel.dataset.practica || (panel.hasAttribute('data-eco') ? 'eco' : 'relajacion');
        if (panel.querySelector('.sim-panel').hidden) throw new Error('Panel sin iniciar ' + clave);
        // Cambiar un parámetro y exigir una respuesta visible, además de la carga del módulo.
        const control = [...panel.querySelectorAll('input[type=range]')].find(n => n.offsetWidth && !n.disabled);
        if (!control) throw new Error('Falta el control de ' + clave);
        const anterior = panel.textContent;
        control.value = control.value === control.max ? control.min : control.max;
        control.dispatchEvent(new Event('input', {bubbles:true}));
        if (anterior === panel.textContent) throw new Error('Sin respuesta al ajuste de ' + clave);
        claves.push(clave);
      }
      return {claves, formulas:ecuaciones.length, desborde:document.documentElement.scrollWidth - innerWidth};
    });
    assert.ok(resultado.desborde <= 1, 'Desbordamiento en capítulo a ' + ancho + ' px');
    formulas += resultado.formulas;
    paneles += resultado.claves.length;
    resultado.claves.forEach(clave => activos.add(clave));
  }
  await page.close();
  assert.deepEqual(errores, []);
  assert.deepEqual([...activos].sort(), modulos);
  assert.equal(figuras.size, Object.keys(imagenes).length);
  assert.ok(formulas > 0);
  return {ancho, capitulos:Object.keys(paginas).length, figuras:figuras.size, formulas, paneles, modulos:activos.size};
}

(async () => {
  const browser = await chromium.launch({channel:'chrome', args:['--disable-background-networking']});
  try {
    const resultados = [];
    for (const ancho of [390, 1440]) resultados.push(await verificar(browser, ancho));
    console.log(JSON.stringify(resultados));
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
