const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path');
(async () => {
  const files = process.argv.slice(2);
  const browser = await chromium.launch();
  let bad = 0;
  for (const inFile of files) {
    const outFile = inFile.replace(/\.drawio$/, '.png');
    const xml = fs.readFileSync(inFile, 'utf8');
    const page = await browser.newPage({ deviceScaleFactor: 2 });
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    await page.route('**/*', r => (r.request().url().startsWith('file://') || r.request().url().startsWith('data:')) ? r.continue() : r.abort());
    const viewer = 'file://' + path.resolve(__dirname, 'viewer-static.min.js');
    fs.writeFileSync(path.join(__dirname, 'page.html'), `<!doctype html><html><body style="margin:0;background:#fff"><div id="d"></div><script>window.mxLoadResources=false;window.mxLoadStylesheets=false;</script><script src="${viewer}"></script></body></html>`);
    await page.goto('file://' + path.join(__dirname, 'page.html'));
    await page.evaluate((x) => { const d = document.getElementById('d'); d.className='mxgraph'; d.setAttribute('data-mxgraph', JSON.stringify({nav:false, resize:true, toolbar:'', xml:x})); GraphViewer.processElements(); }, xml);
    await page.waitForTimeout(1200);
    const svg = await page.$('#d svg');
    if (!svg) { console.log(inFile, 'NO SVG', errors); bad++; continue; }
    await page.evaluate(() => { const s = document.querySelector('#d svg'); s.style.background = '#ffffff'; });
    await svg.screenshot({ path: outFile });
    const boxes = await page.evaluate(() => [...document.querySelectorAll('#d svg foreignObject')].map(fo => { const inner = fo.querySelector('div div div') || fo; const r = inner.getBoundingClientRect(); return { t: inner.textContent.trim(), x: r.x, y: r.y, w: r.width, h: r.height }; }).filter(b => b.t && b.w > 0));
    const hits = [];
    for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
      const a = boxes[i], b = boxes[j], t = 1;
      if (a.x + t < b.x + b.w && b.x + t < a.x + a.w && a.y + t < b.y + b.h && b.y + t < a.y + a.h) hits.push(`"${a.t.slice(0,40)}" x "${b.t.slice(0,40)}"`);
    }
    console.log(path.basename(inFile), hits.length ? 'LABEL OVERLAPS:\n  ' + hits.join('\n  ') : 'no label overlaps', errors.length ? errors : '');
    if (hits.length) bad++;
    await page.close();
  }
  await browser.close();
  process.exit(bad ? 2 : 0);
})();
