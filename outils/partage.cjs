// Image affichée quand un lien du site est partagé. Usage : python3 build.py --preview && node outils/partage.cjs
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const R = path.join(__dirname, '..'), A = path.join(R, 'src/assets');
const carte = fs.readFileSync(path.join(R, 'src/_partials/carte.html'), 'utf8');
const logo = fs.readFileSync(path.join(A, 'topo_seul_inverse.svg'), 'utf8');
const page_html = `<!doctype html><meta charset="utf-8"><base href="file://${A}/"><link rel="stylesheet" href="polices.css"><link rel="stylesheet" href="topo.css">
<style>body{width:1200px;height:630px;overflow:hidden;background:#1b4a4a}.hero{width:1200px;height:630px}.hero svg.carte{display:block;opacity:1}
.t{position:absolute;left:72px;top:72px;bottom:72px;width:620px;display:flex;flex-direction:column;justify-content:space-between;color:#f4f1eb}
.t svg{width:230px;height:auto}.t h1{font-size:72px}.t p{font:500 30px "Fira Sans",sans-serif;margin:0;color:#9fb8b0}</style>
<div class="hero">${carte}<div class="t">${logo}<h1>Passer de l’intention à l’action.</h1><p>Stratégies vélo · topovelo.fr</p></div></div>`;
(async () => {
  const tmp = path.join(require('os').tmpdir(), 'partage.html'); fs.writeFileSync(tmp, page_html);
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  await p.goto('file://' + tmp); await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(A, 'partage.png') }); await b.close();
})();
