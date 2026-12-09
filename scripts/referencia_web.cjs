// Las capturas son locales. El modo público solo visita rutas anónimas conocidas.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const { chromium } = require(process.env.PLAYWRIGHT_CORE || '../.local/frontend-tools/node_modules/playwright-core');
const publica = process.argv.includes('--publica');
const origen = publica ? 'https://radiologymodels.com' : 'http://127.0.0.1:8397';
const paginas = publica ? {
  inicio: {ruta: '/'}, indice: {ruta: '/indice/'}, buscadorrx: {ruta: '/buscadorrx/'},
  algoritmos: {ruta: '/algoritmosdiagnosticos/'}, tirads: {ruta: '/algoritmosdiagnosticos/TIRADS/'},
  orads: {ruta: '/algoritmosdiagnosticos/ORADS/'}
} : JSON.parse(fs.readFileSync(0, 'utf8'));
const raiz = path.resolve('static');
// En la réplica, el directorio de trabajo contiene los estáticos históricos de solo lectura.
const replica = !publica && process.argv[2] === '--replica';
const carpeta = replica ? process.argv[3] : fs.mkdtempSync(path.resolve('.local', publica ? 'publica74-' : 'local74-'));
const resultados = [];

async function estabilizarPortada(page) {
  // Solo en el navegador de ensayo. El lienzo toma el primer fotograma del GIF,
  // para que la velocidad de carga no determine qué imagen estamos comparando.
  await page.evaluate(async () => {
    await document.fonts.ready;
    const imagen = document.querySelector('img[src$="/gift1.gif"]');
    await imagen.decode();
    const lienzo = document.createElement('canvas');
    lienzo.width = imagen.naturalWidth;
    lienzo.height = imagen.naturalHeight;
    lienzo.getContext('2d').drawImage(imagen, 0, 0);
    imagen.src = lienzo.toDataURL();
    await imagen.decode();
    // La portada usa preload="none". Obtener un fotograma real antes de capturar.
    const video = document.querySelector('.home-promo-video video');
    await new Promise((resolve, reject) => {
      const limite = setTimeout(() => reject(new Error('El vídeo no ha cargado')), 10000);
      video.addEventListener('loadeddata', () => {
        clearTimeout(limite);
        resolve();
      }, {once:true});
      video.preload = 'auto';
      video.load();
    });
    if (!video.controls || !video.paused || video.currentTime !== 0 || !video.videoWidth) {
      throw new Error('Controles o fotograma inesperados');
    }
    // Los controles nativos se animan incluso en pausa. Conservar el tamaño y
    // el estilo calculado del vídeo y comparar solo su contenido decodificado.
    const fotograma = document.createElement('canvas');
    fotograma.width = video.videoWidth;
    fotograma.height = video.videoHeight;
    fotograma.getContext('2d').drawImage(video, 0, 0);
    const estilo = getComputedStyle(video);
    for (const propiedad of estilo) fotograma.style.setProperty(propiedad, estilo.getPropertyValue(propiedad));
    video.replaceWith(fotograma);
  });
}

async function interactuar(page, clave) {
  if (clave === 'inicio') {
    if (replica) await estabilizarPortada(page);
    // Perfil desechable y analítica bloqueada. Conservar también el estado de primera visita.
    await page.screenshot({path:path.join(carpeta, 'aviso-' + page.viewportSize().width + '.png')});
    await page.getByRole('button', {name: 'De acuerdo'}).click();
    await page.reload();
    if (replica) await estabilizarPortada(page);
    assert.equal(await page.locator('#aviso-cookies').isVisible(), false);
  }
  if (clave === 'tirads') {
    // Comprobar la suma que presenta la interfaz, sin evaluar criterios clínicos.
    const opciones = {composiciones:'2', ecogenicidades:'3', formas:'3', margenes:'2', focos_ecogenicos:'1'};
    for (const [id, valor] of Object.entries(opciones)) await page.locator('#' + id).selectOption(valor);
    assert.equal(await page.locator('#puntuacion-actual').textContent(), '11');
  }
  if (clave === 'orads') {
    await page.locator('#varias').selectOption('0');
    await page.locator('#imagen').evaluate(img => img.decode());
    assert.ok(await page.locator('#imagen').isVisible() && await page.locator('#botonAceptar').isEnabled());
  }
}

async function medir(browser, ancho) {
  const page = await browser.newPage({viewport: {width: ancho, height: 900}, reducedMotion:'reduce',
    serviceWorkers:'block', locale:'es-ES'});
  page.setDefaultTimeout(6000);
  let actual, errores;
  page.on('pageerror', e => errores.push(e.message));
  page.on('response', r => {
    if (r.status() >= 400 && new URL(r.url()).origin === origen) errores.push(r.status() + ' ' + new URL(r.url()).pathname);
  });
  await page.route('**/*', route => {
    const req = route.request(), url = new URL(req.url());
    // Bloquear analítica, destinos externos y operaciones de escritura.
    if (url.origin !== origen || req.method() !== 'GET') return route.abort();
    const documento = url.pathname === actual.ruta;
    const recurso = url.pathname.startsWith('/static/');
    if (publica && (documento || recurso)) return route.continue();
    if (!publica && documento) return route.fulfill({body:actual.html, contentType:'text/html; charset=utf-8'});
    if (replica && actual.imagen && url.pathname === '/img/ensayo.png') {
      return route.fulfill({body:Buffer.from(actual.imagen, 'base64'), contentType:'image/png'});
    }
    if (!publica && recurso) {
      const archivo = path.resolve(raiz, decodeURIComponent(url.pathname.slice(8)));
      if (archivo.startsWith(raiz + path.sep) && fs.existsSync(archivo)) return route.fulfill({path:archivo});
    }
    errores.push('Recurso sin resolver ' + url.pathname);
    return route.abort();
  });
  for (const [clave, datos] of Object.entries(paginas)) {
    actual = datos;
    errores = [];
    const fila = {clave, ancho, ruta: datos.ruta, errores};
    resultados.push(fila);
    try {
      const respuesta = await page.goto(origen + datos.ruta, {timeout: 20000});
      fila.estado = respuesta.status();
      assert.equal(fila.estado, 200);
      await interactuar(page, clave);
      fila.titulo = await page.title();
      fila.desborde = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
      if (fila.desborde > 1) errores.push('Desbordamiento horizontal');
      fila.imagen = clave + '-' + ancho + '.png';
      await page.screenshot({path:path.join(carpeta, fila.imagen), animations:'disabled', fullPage:true});
    } catch (e) { errores.push(e.message.split('\n')[0]); }
  }
  await page.close();
}

(async () => {
  const args = ['--disable-background-networking'];
  // En las réplicas, componer por software también el texto bajo el aviso translúcido.
  // Así comparamos PNG completos sin tolerancias ni zonas excluidas por diferencias de GPU.
  if (replica) args.push('--disable-gpu');
  const browser = await chromium.launch({channel:'chrome', args});
  try {
    for (const ancho of [390, 1440]) await medir(browser, ancho);
    const fallos = resultados.filter(f => f.errores.length);
    fs.writeFileSync(path.join(carpeta, 'resultados.json'), JSON.stringify({
      origen, chrome:browser.version(), resultados
    }, null, 2));
    // Solo se insertan etiquetas y nombres de archivo definidos por el propio ensayo.
    const tarjetas = resultados.map(f => `<article><h2>${f.clave} · ${f.ancho} px · ${f.errores.length ? 'Revisar' : 'OK'}</h2>
      ${f.imagen ? `<a href="${f.imagen}"><img loading="lazy" src="${f.imagen}" alt="${f.clave}"></a>` : 'Sin captura'}</article>`);
    fs.writeFileSync(path.join(carpeta, 'index.html'), `<!doctype html><html lang="es"><meta charset="utf-8">
      <meta name="viewport" content="width=device-width, initial-scale=1"><title>RadiologyModels · Referencia</title>
      <style>body{font:16px system-ui;color:#122744;background:#f1f5fa;margin:4%}a{color:#145487}
      main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,350px),1fr));gap:22px}
      article{background:white;padding:16px;border-radius:12px}h2{font-size:16px}img{width:100%;height:390px;object-fit:contain;object-position:top}</style>
      <h1>RadiologyModels · ${publica ? 'Web pública' : 'Copia local con datos sintéticos'}</h1>
      <p>${resultados.length} comprobaciones · ${fallos.length} con incidencias · Chrome ${browser.version()}</p>
      <p>Selecciona una captura para verla completa. Aviso de cookies en <a href="aviso-390.png">móvil</a>
      y <a href="aviso-1440.png">escritorio</a>. <a href="resultados.json">Resultados técnicos</a></p>
      <main>${tarjetas.join('')}</main></html>`);
    console.log(carpeta, resultados.length, 'comprobaciones;', fallos.length, 'con incidencias');
    for (const f of fallos) console.log(f.clave, f.ancho, f.errores.slice(0, 3));
    if (fallos.length) process.exitCode = 1;
  } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exitCode = 1; });
