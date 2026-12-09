// Generar recursos estáticos reproducibles sin instalar Node en la máquina virtual.
import { build } from 'esbuild';
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';

const destino = '../../static/fisicarm/editor/';
const resultado = await build({
  entryPoints: ['editor.js'], outfile: destino + 'tiptap.min.js', bundle: true,
  minify: true, metafile: true, target: 'es2020', legalComments: 'inline',
  // Escapar los saltos de las cadenas multilínea. Los dos espacios del salto
  // Markdown son datos de la biblioteca y deben sobrevivir al formateo de Git.
  supported: {'template-literal': false},
  banner: { js: '/* Tiptap · npm run build en frontend/fisicarm · Véase LICENCIAS.txt */' },
});

// Conservar las licencias de cada paquete incluido en el JavaScript distribuido.
const carpetas = new Set(Object.keys(resultado.metafile.inputs)
  .map(ruta => ruta.match(/^node_modules\/(?:@[^/]+\/)?[^/]+/)?.[0]).filter(Boolean));
const avisos = new Map();
for (const carpeta of [...carpetas].sort()) {
  const archivo = readdirSync(carpeta).find(n => /^license(\.md|\.txt)?$/i.test(n));
  if (!archivo) throw new Error('Falta el aviso de licencia en ' + carpeta);
  const licencia = readFileSync(carpeta + '/' + archivo, 'utf8').replaceAll('\r\n', '\n').trim();
  const {name, version} = JSON.parse(readFileSync(carpeta + '/package.json', 'utf8'));
  if (!avisos.has(licencia)) avisos.set(licencia, []);
  avisos.get(licencia).push(name + '@' + version);
}
writeFileSync(destino + 'LICENCIAS.txt', [...avisos].map(([texto, paquetes]) =>
  paquetes.join('\n') + '\n\n' + texto).join('\n\n') + '\n');
