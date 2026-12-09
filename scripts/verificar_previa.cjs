// Usar únicamente con el túnel de 8.6. No enviar formularios ni cargar dominios externos.
const assert = require('node:assert/strict');
const { chromium } = require(process.env.PLAYWRIGHT_CORE || '../.local/frontend-tools/node_modules/playwright-core');
const origen = 'http://127.0.0.1:8765';

async function probar() {
    const navegador = await chromium.launch({channel: 'chrome'});
    try {
        for (const width of [390, 1440]) {
            const pagina = await navegador.newPage({viewport: {width, height: 900}});
            const errores = [];
            pagina.on('pageerror', e => errores.push(e.message));
            await pagina.route('**/*', ruta => new URL(ruta.request().url()).origin === origen
                ? ruta.continue() : ruta.abort());
            for (const ruta of ['/', '/indice/', '/fisica-rm/', '/fisica-rm/capitulos/ensayo/',
                                '/fisica-rm/laboratorio/', '/fisica-rm/laboratorio/relajacion/']) {
                const respuesta = await pagina.goto(origen + ruta);
                assert.equal(respuesta.status(), 200, ruta);
                assert.equal(respuesta.headers()['x-rm-version'], 'nueva');
                assert.ok(await pagina.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), ruta);
            }
            const control = pagina.locator('[data-t]');
            await control.waitFor({state: 'visible', timeout: 5000});
            const lectura = pagina.locator('[data-mz]');
            const inicio = await lectura.innerText();
            await control.press('End');
            assert.notEqual(await lectura.innerText(), inicio);
            console.log(width, 'px · 6 páginas · Mz', inicio, '→', await lectura.innerText());
            if (width === 1440) {
                await pagina.goto(origen + '/fisica-rm/laboratorio/');
                const rutas = await pagina.locator('.rm-lista a').evaluateAll(
                    enlaces => enlaces.map(enlace => enlace.getAttribute('href')));
                assert.equal(new Set(rutas).size, 34);
                for (const ruta of rutas) {
                    assert.match(ruta, /^\/fisica-rm\/laboratorio\/[a-z0-9-]+\/$/);
                    const ficha = await pagina.goto(origen + ruta);
                    assert.equal(ficha.headers()['x-rm-version'], 'nueva');
                    await pagina.locator('.sim-panel').waitFor({state: 'visible', timeout: 5000});
                }
                console.log('34 paneles interactivos visibles en el laboratorio.');
            }
            assert.deepEqual(errores, []);
            await pagina.close();
        }
    } finally {
        await navegador.close();
    }
}

probar().catch(error => { console.error(error); process.exitCode = 1; });
