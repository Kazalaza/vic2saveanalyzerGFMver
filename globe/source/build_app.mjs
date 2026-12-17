import { build } from 'esbuild';
import fs from 'fs';
fs.mkdirSync('dist', {recursive: true});
const minify = process.env.MIN !== '0';
// Cesium's credit display wants its logo from Assets/ (we ship no Assets folder, and the credit container is hidden anyway): a 1x1 gif keeps file:// quiet
const quietLogo = {name: 'quiet-logo', setup(b) {
  b.onLoad({filter: /CreditDisplay\.js$/}, a => ({contents: fs.readFileSync(a.path, 'utf8').replace('buildModuleUrl("Assets/Images/ion-credit.png")', '"data:image/gif;base64,R0lGODlhAQABAAAAACwAAAAAAQABAAA="'), loader: 'js'}));
}};
await build({plugins: [quietLogo], entryPoints: ['src/app.js'], bundle: true, minify, format: 'iife', platform: 'browser', outfile: 'dist/app.js', loader: {'.css': 'text', '.png': 'dataurl', '.jpg': 'dataurl', '.woff2': 'dataurl'}, logLevel: 'warning', legalComments: 'none'});
console.log('app bundle bytes', fs.statSync('dist/app.js').size);
