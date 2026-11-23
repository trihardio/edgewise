// Usage: node scripts/pull_tradingview_drawings.mjs config/tradingview/drawings-YYYY-MM-DD.json SYMBOL [SYMBOL ...]
// Needs the TradingView web chart open in a Chrome started with --remote-debugging-port=9222 and a separate profile
// (TradingView Desktop rejects that flag). TradingView allows one session per account: opening it elsewhere ends this one.
// Pull every drawing, with its saved (raw) points, for a list of symbols from the TradingView web chart in a debug Chrome (CDP :9222).
// Raw points = the chart model's saved state: time_t (unix s), offset (bars past it), the timeframe it was drawn on, and price.
import fs from 'node:fs';
import path from 'node:path';

const OUT = process.argv[2];
const SYMBOLS = process.argv.slice(3);

const targets = await (await fetch('http://localhost:9222/json/list')).json();
const t = targets.find((x) => x.type === 'page' && x.url.includes('tradingview.com/chart'));
if (!t) throw new Error('no tradingview chart tab on port 9222');
const ws = new WebSocket(t.webSocketDebuggerUrl);
await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
let id = 0;
const pending = new Map();
ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } };
const send = (method, params) => new Promise((r) => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
async function js(expr) {
  const m = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
  if (m.result.exceptionDetails) throw new Error(JSON.stringify(m.result.exceptionDetails).slice(0, 400));
  return m.result.result.value;
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const readTools = () => js(`(() => {
  const step = (iv) => { iv = String(iv || '1D'); const n = parseInt(iv, 10) || 1;
    if (/^\\d+$/.test(iv)) return n * 60; if (/S$/i.test(iv)) return n; if (/D$/i.test(iv)) return n * 86400;
    if (/W$/i.test(iv)) return n * 604800; if (/M$/i.test(iv)) return n * 2592000; return 60; };
  const model = window.TradingViewApi.activeChart()._chartWidget.model();
  return model.dataSources().filter((d) => d && typeof d.toolname === 'string' && /^LineTool/.test(d.toolname)).map((d) => {
    const st = d.state(false);
    return { id: st.id, tool: d.toolname,
      points: (st.points || []).map((p) => ({ t: p.time_t + (p.offset || 0) * step(p.interval), price: p.price, interval: p.interval, offset: p.offset || 0 })),
      props: st.state }; });
})()`);
const setSymbol = (sym) => js(`(async () => { const c = window.TradingViewApi.activeChart();
  await Promise.race([new Promise((r) => c.setSymbol(${JSON.stringify(sym)}, r)), new Promise((r) => setTimeout(r, 15000))]);
  return c.symbol(); })()`);

const start = await js(`({ symbol: window.TradingViewApi.activeChart().symbol(), resolution: window.TradingViewApi.activeChart().resolution() })`);
const result = { pulledAt: new Date().toISOString(), source: 'tradingview.com chart via CDP, raw saved points (time_t + offset)', startedOn: start, symbols: {} };

try {
  for (const sym of SYMBOLS) {
    const got = await setSymbol(sym);
    await sleep(3500);
    let shapes = await readTools();
    await sleep(1500);
    const again = await readTools();
    if (again.length !== shapes.length) { await sleep(3000); shapes = await readTools(); } else shapes = again;
    const si = await js(`(() => { const i = window.TradingViewApi.activeChart()._chartWidget.model().mainSeries().symbolInfo(); return { mintick: i.minmov / i.pricescale, symbol: i.full_name || i.ticker || null }; })()`);
    result.symbols[sym] = { loadedAs: got, mintick: si.mintick, count: shapes.length, shapes };
    console.log(sym.padEnd(24), 'loaded', String(got).padEnd(24), shapes.length, 'drawings');
  }
} finally {
  await setSymbol(start.symbol);
  ws.close();
}
fs.mkdirSync(path.dirname(OUT), { recursive: true });
fs.writeFileSync(OUT, JSON.stringify(result));
console.log('total', Object.values(result.symbols).reduce((n, s) => n + s.count, 0), '->', OUT);
