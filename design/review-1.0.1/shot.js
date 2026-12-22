const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  await Promise.all(['icons', 'screens-1', 'screens-2', 'screens-3'].map(async n => {
    const p = await b.newPage({ deviceScaleFactor: 2, viewport: { width: 2000, height: 1200 } });
    await p.goto('file://' + __dirname + '/' + n + '.html');
    await (await p.$('body')).screenshot({ path: __dirname + '/' + n + '.png' });
  }));
  await b.close();
})();
