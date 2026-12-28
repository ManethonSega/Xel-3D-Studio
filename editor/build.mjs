import { build } from 'esbuild';
import { readFileSync, writeFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
const dir = 'node_modules/occt-import-js/dist/';
const script = readFileSync(dir + 'occt-import-js.js', 'utf8').replaceAll('\r\n', '\n');
await build({
  entryPoints: ['index.js'],
  bundle: true,
  format: 'iife',
  minify: true,
  charset: 'ascii',
  banner: { js: script },
  outfile: '../native/bundle.gen.js',
});
if (/<\/script/i.test(readFileSync('../native/bundle.gen.js', 'utf8')))
  throw Error('Unsafe script boundary');
writeFileSync('../build/occt.wasm.gz', gzipSync(readFileSync(dir + 'occt-import-js.wasm'), { level: 9 }));
const notices = [
  'Local editor components. See editor/package-lock.json for exact dependency versions.',
  'occt-import-js 0.0.23 and Open CASCADE are distributed under their respective LGPL terms.',
  'The unmodified STEP reader is replaceable. Rebuild the editor with a matching module and glue script.',
  'Source and build instructions: https://github.com/kovacsv/occt-import-js and https://github.com/Open-Cascade-SAS/OCCT',
  'The editor build script is in https://github.com/ManethonSega/Xel-3D-Studio/tree/main/editor',
];
for (const file of [
  'three/LICENSE',
  'fflate/LICENSE',
  'dxf-parser/LICENSE',
  'loglevel/LICENSE-MIT',
  'occt-import-js/dist/license.occt-import-js.txt',
  'occt-import-js/dist/license.occt.txt',
]) {
  notices.push(file, readFileSync('node_modules/' + file, 'utf8'));
}
writeFileSync('../build/EDITOR-LICENSES.txt', notices.join('\n\n').replaceAll('\r\n', '\n'));
