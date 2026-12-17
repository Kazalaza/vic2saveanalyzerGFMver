// Cesium's workers as one embedded script: CesiumWorkers["name"]() starts that worker inside the blob the page hands to Cesium
import { build } from 'esbuild';
import fs from 'fs';
fs.mkdirSync('dist', {recursive: true});
const names = (process.argv[2] || 'transferTypedArrayTest,createVerticesFromHeightmap,incrementallyBuildTerrainPicker').split(',');
let out = 'var CESIUM_WORKER_SRC = {\n';
for (const n of names) {
  const r = await build({entryPoints: ['node_modules/@cesium/engine/Source/Workers/' + n + '.js'], bundle: true, minify: true, format: 'iife', platform: 'browser', write: false, legalComments: 'none', logLevel: 'error'});
  out += JSON.stringify(n) + ': ' + JSON.stringify(r.outputFiles[0].text) + ',\n';
  console.log(n, r.outputFiles[0].text.length);
}
out += '};\n';
fs.writeFileSync('dist/workers.js', out);
console.log('workers.js', out.length);
