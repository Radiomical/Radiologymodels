// Probar el JavaScript distribuido, sin exponer el administrador en un puerto.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const { chromium } = require(process.env.PLAYWRIGHT_CORE || '../.local/frontend-tools/node_modules/playwright-core');
const {campos, camposTC, paginas, admin, traducciones} = JSON.parse(fs.readFileSync(0, 'utf8'));
const origen = 'http://127.0.0.1:8397';

async function revisar(browser) {
  const page = await browser.newPage({serviceWorkers:'block', locale:'es-ES'});
  const errores = [];
  page.on('pageerror', e => errores.push(e.message));
  page.setDefaultTimeout(5000);
  await page.route('**/*', route => {
    const url = new URL(route.request().url()), ruta = url.pathname;
    if (url.origin === origen && route.request().method() === 'GET') {
      if (ruta === traducciones.ruta) return route.fulfill({body:traducciones.js, contentType:'text/javascript'});
      if (Object.hasOwn(paginas, ruta.slice(1))) return route.fulfill({body:paginas[ruta.slice(1)], contentType:'text/html; charset=utf-8'});
      if (ruta.startsWith('/static/')) {
        const raiz = path.resolve(ruta.startsWith('/static/admin/') ? admin : 'static');
        const archivo = path.resolve(raiz, decodeURIComponent(ruta.slice(8)));
        if (archivo.startsWith(raiz + path.sep) && fs.existsSync(archivo)) return route.fulfill({path:archivo});
      }
    }
    errores.push('Petición inesperada de tipo ' + route.request().resourceType());
    return route.abort();
  });
  const formularios = {};
  const salida = fs.mkdtempSync(path.resolve('.local', 'editor-rm-'));
  for (const [i, tipo] of Object.keys(paginas).entries()) {
    await page.setViewportSize({width: i % 2 ? 390 : 1440, height: 900});
    await page.goto(origen + '/' + tipo);
    if (tipo === 'comparar') {
      for (const width of [1440, 390]) {
        await page.setViewportSize({width, height:900});
        const paneles = page.locator('.tc-par').first().locator('section');
        const a = await paneles.first().boundingBox(), b = await paneles.last().boundingBox();
        assert.ok(width === 390 ? b.y > a.y : b.x > a.x);
        assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
        const confirmar = page.locator('[name=confirmar]');
        assert.equal(await confirmar.isChecked(), false);
        await confirmar.focus();
        await page.keyboard.press('Space');
        assert.equal(await confirmar.isChecked(), true);
        await confirmar.uncheck();
        await page.locator('#content').screenshot({path:path.join(salida, 'comparar-' + width + '.png')});
      }
      continue;
    }
    if (tipo === 'tc') {
      for (const width of [1440, 390]) {
        await page.setViewportSize({width, height:900});
        await page.goto(origen + '/tc');
        const cajas = page.locator('.rm-editor');
        assert.equal(await cajas.count(), 2);
        for (const [indice, texto] of ['Primero', 'Segundo'].entries()) {
          const caja = cajas.nth(indice);
          await caja.locator('.tiptap').click();
          await page.keyboard.type(texto);
        }
        await page.keyboard.press('Control+z');
        assert.equal(await cajas.first().locator('.tiptap').textContent(), 'Primero');
        assert.equal(await cajas.last().locator('.tiptap').textContent(), '');
        await page.keyboard.press('Control+y');
        await cajas.first().getByText('H4', {exact:true}).click();
        const segundo = cajas.last().locator('.tiptap');
        await segundo.evaluate(n => n.editor.commands.selectAll());
        await cajas.last().getByLabel('Color').selectOption('#2980b9');
        await cajas.last().getByLabel('Tamaño').selectOption('18px');
        await cajas.last().getByLabel('Sangría').selectOption('40px');
        await segundo.evaluate(n => n.editor.commands.focus('end'));
        await cajas.last().getByText('Insertar tabla', {exact:true}).click();
        await cajas.last().locator('th').first().click();
        await page.keyboard.type('Dato');
        await cajas.last().screenshot({path:path.join(salida, 'tc-' + width + '.png')});
        assert.ok(await page.evaluate(() => [...document.querySelectorAll('.rm-editor')]
          .every(n => n.getBoundingClientRect().right <= innerWidth && n.clientWidth >= 200)));
        formularios.tc = await page.locator('#fisicatc_form').evaluate(form =>
          Object.fromEntries([...new FormData(form)].filter(([,v]) => typeof v === 'string')));
        Object.assign(formularios.tc, {title:'Ensayo aislado TC', subtitulo:'TC', title2:'A', title3:'B'});
        assert.equal(formularios.tc.contenido2, '<h4>Primero</h4>');
        for (const estilo of ['color:', '18px', '40px']) assert.ok(formularios.tc.contenido3.includes(estilo), estilo);
        assert.match(formularios.tc.contenido3, /Segundo.*<table>.*Dato/);
      }
      continue;
    }
    const area = page.locator('.rm-editor .tiptap');
    await area.waitFor();
    const boton = name => page.getByRole('button', {name, exact:true}).click();
    await area.click();
    if (tipo.startsWith('alta-')) {
      if (tipo === 'alta-tabla') await area.locator('th').first().click();
      await page.keyboard.type('Campo nuevo');
    } else if (tipo === 'texto') {
      await page.keyboard.press('End');
      // Un pegado con formato ajeno debe conservar solo el texto, sin atributos ni imágenes.
      await area.evaluate(elemento => {
        const datos = new DataTransfer();
        datos.setData('text/plain', ' y tiempo');
        datos.setData('text/html', '<span style="color:red"> y tiempo</span><img src="/externa.png">');
        elemento.dispatchEvent(new ClipboardEvent('paste', {clipboardData:datos, bubbles:true, cancelable:true}));
      });
      assert.equal(await area.locator('img, span[style]').count(), 0);
      assert.match(await area.innerText(), /y tiempo/);
      await boton('Negrita');
      await page.keyboard.type(' RM');
      await boton('Deshacer');
      await boton('Rehacer');
    } else if (tipo === 'epigrafe') await boton('H3');
    else if (tipo === 'tabla') {
      await area.locator('td').first().click();
      await boton('Añadir fila debajo');
      await boton('Añadir columna a la derecha');
      assert.equal(await area.locator('td').count(), 4);
    } else {
      await page.keyboard.press('Control+a');
      page.once('dialog', d => d.accept('https://example.org/fuente'));
      await boton('Enlace');
      await boton('Numeración');
    }
    // Guardar únicamente la zona sintética de edición, sin la cabecera de sesión.
    await page.locator('.rm-editor').screenshot({path:path.join(salida, tipo + '.png')});
    formularios[tipo] = await page.locator('.editor-rm form').evaluate(form => {
      form.addEventListener('submit', e => e.preventDefault(), {once:true});
      form.requestSubmit();
      return Object.fromEntries([...new FormData(form)].filter(([,v]) => typeof v === 'string'));
    });
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), tipo);
  }
  assert.match(formularios.texto.contenido, /\[\[F1\]\] y tiempo<strong> RM<\/strong>/);
  assert.match(formularios.epigrafe.contenido, /<h3>/);
  assert.match(formularios['alta-tabla'].contenido, /<table>.*Campo nuevo/);
  assert.match(formularios['alta-epigrafe'].contenido, /<h2>Campo nuevo<\/h2>/);
  assert.match(formularios.bibliografia.contenido, /<ol>.*href="https:\/\/example.org\/fuente"/);

  // Reutilizar el inicializador real sobre un formulario mínimo por bloque. Las firmas
  // se comprueban antes de ocultar el área de texto. Destruir cada vista tras leerla.
  await page.goto('about:blank');
  await page.addScriptTag({path:'static/fisicarm/editor/tiptap.min.js'});
  // Cada propuesta debe ser editable visualmente, sin recurrir al área de código.
  await page.evaluate(textos => {
    for (const [indice, html] of textos.entries()) {
      document.body.innerHTML = '<form><textarea data-tiptap="tc"></textarea></form>';
      const campo = document.querySelector('textarea');
      campo.value = html;
      document.dispatchEvent(new Event('DOMContentLoaded'));
      const editor = document.querySelector('.tiptap')?.editor;
      if (!editor || !campo.hidden) throw new Error('Respaldo de código TC en la muestra ' + indice);
      editor.commands.insertContentAt(1, 'Ensayo ');
      if (!campo.value.includes('Ensayo')) throw new Error('Falló la edición de TC');
      editor.destroy();
    }
  }, camposTC);
  const {respaldo, editados} = await page.evaluate(bloques => {
    const incidencias = {};
    const editados = [];
    for (const [tipo, html] of bloques) {
      document.body.innerHTML = '<form class="editor-rm"><textarea></textarea></form>';
      const campo = document.querySelector('textarea');
      campo.dataset.tiptap = tipo;
      campo.value = html;
      document.dispatchEvent(new Event('DOMContentLoaded'));
      campo.form.dispatchEvent(new Event('submit'));
      if (campo.value !== html) throw new Error('Cambió un original sin editar');
      if (!campo.hidden) incidencias[tipo] = (incidencias[tipo] || 0) + 1;
      const editor = document.querySelector('.tiptap')?.editor;
      if (editor) {
        // Probar también el camino en el que sí se serializa el documento.
        editor.commands.insertContentAt(editor.state.selection.from, 'Prueba ');
        campo.form.dispatchEvent(new Event('submit'));
        if (!campo.value.includes('Prueba ')) throw new Error('No se guardó la edición de prueba');
        editados.push(campo.value);
        editor.destroy();
      }
    }
    return {respaldo:incidencias, editados};
  }, campos);
  assert.deepEqual(errores, []);
  return {formularios, respaldo, editados, salida};
}

(async () => {
  const browser = await chromium.launch({channel:'chrome', args:['--disable-background-networking']});
  try { console.log(JSON.stringify(await revisar(browser))); }
  finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
