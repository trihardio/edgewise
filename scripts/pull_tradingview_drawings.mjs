// Usage: node scripts/pull_tradingview_drawings.mjs config/tradingview/drawings-YYYY-MM-DD.json SYMBOL [SYMBOL ...]
//        node scripts/pull_tradingview_drawings.mjs config/tradingview/drawings-YYYY-MM-DD.json --all
//   --all: every symbol that has saved drawings, from TradingView's own drawings index (the counter behind the plan's
//   drawing limit), read through TradingView's own chart storage (loadLineToolsAndGroups, read-only) without switching
//   the chart's symbol. Works in TradingView Desktop started with CDP on 9222 (TradingView MCP tv_launch).
//   Tick sizes are not known this way: they are carried over from an older export when it has the symbol.
// Needs the TradingView web chart open in a Chrome started with --remote-debugging-port=9222 and a separate profile
// (TradingView Desktop rejects that flag). TradingView allows one session per account: opening it elsewhere ends this one.
// Pull every drawing, with its saved (raw) points, for a list of symbols from the TradingView web chart in a debug Chrome (CDP :9222).
// Raw points = the chart model's saved state: time_t (unix s), offset (bars past it), the timeframe it was drawn on, and price.
import fs from 'node:fs';
import path from 'node:path';

const OUT = process.argv[2];
let SYMBOLS = process.argv.slice(3);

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

let expected = {}, owner = null; // owner: drawing id -> its symbol, from TradingView's drawings index
if (SYMBOLS[0] === '--all') {
  owner = await js(`Object.fromEntries([...window.TradingViewApi._activeChartWidgetWV.value()._chartWidget._drawingsCounter._storageDrawings.entries()].map(([id, v]) => [id, v.symbol]))`);
  for (const s of Object.values(owner)) expected[s] = (expected[s] || 0) + 1;
  SYMBOLS = Object.keys(expected).sort();
  if (process.env.LIMIT) SYMBOLS = SYMBOLS.slice(0, Number(process.env.LIMIT)); // a trial run
  console.log(SYMBOLS.length, 'symbols,', Object.values(expected).reduce((a, b) => a + b, 0), 'drawings in the index');
}
const save = () => { fs.mkdirSync(path.dirname(OUT), { recursive: true }); fs.writeFileSync(OUT, JSON.stringify(result)); };

if (owner) { // storage mode: no symbol switching
  const loadOne = (sym) => js(`(async () => {
    const step = (iv) => { iv = String(iv || '1D'); const n = parseInt(iv, 10) || 1;
      if (/^\\d+$/.test(iv)) return n * 60; if (/S$/i.test(iv)) return n; if (/D$/i.test(iv)) return n * 86400;
      if (/W$/i.test(iv)) return n * 604800; if (/M$/i.test(iv)) return n * 2592000; return 60; };
    const s = window.TradingViewApi._activeChartWidgetWV.value()._chartWidget.lineToolsSynchronizer();
    const st = await s._options.chartStorage(), out = new Map();
    for (const mode of [0, 1, 2]) {
      const r = await st.loadLineToolsAndGroups(s._origin.layoutId, s._origin.chartId,
        { requestType: 'mainSeriesLineTools', seriesSourceId: s._chartModel.mainSeries().id(), symbol: ${JSON.stringify(sym)}, brokerName: '', sharingMode: mode });
      for (const [id, d] of (r && r.sources) || []) if (d && d.state) out.set(id, { id, tool: d.state.type, sharingMode: mode,
        points: (d.state.points || []).map((p) => ({ t: p.time_t + (p.offset || 0) * step(p.interval), price: p.price, interval: p.interval, offset: p.offset || 0 })),
        props: d.state.state });
    }
    return [...out.values()];
  })()`);
  const old = (() => { try { const f = fs.readdirSync(path.dirname(OUT)).filter((x) => /^drawings-.*\.json$/.test(x) && path.join(path.dirname(OUT), x) !== OUT).sort().reverse()[0];
    return f ? JSON.parse(fs.readFileSync(path.join(path.dirname(OUT), f), 'utf8')).symbols ?? {} : {}; } catch { return {}; } })();
  const result = { pulledAt: new Date().toISOString(), source: "TradingView chart storage via CDP (loadLineToolsAndGroups, read-only), every symbol in TradingView's drawings index", symbols: {} };
  let n = 0;
  for (const sym of SYMBOLS) {
    try {
      const shapes = await loadOne(sym);
      result.symbols[sym] = { loadedAs: sym, mintick: old[sym]?.mintick ?? null, count: shapes.length, expected: expected[sym], shapes };
      if (shapes.length !== expected[sym]) console.log(sym.padEnd(26), shapes.length, 'of', expected[sym], 'drawings');
    } catch (e) {
      result.symbols[sym] = { error: String(e.message || e).slice(0, 200), count: 0, expected: expected[sym], shapes: [] };
      console.log(sym.padEnd(26), 'FAILED', String(e.message || e).slice(0, 120));
    }
    if (++n % 100 === 0) { console.log(n, 'symbols read'); fs.writeFileSync(OUT, JSON.stringify(result)); }
  }
  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  fs.writeFileSync(OUT, JSON.stringify(result));
  const got = Object.values(result.symbols).reduce((a, x) => a + x.count, 0);
  console.log('total', got, 'of', Object.values(expected).reduce((a, b) => a + b, 0), 'drawings on', SYMBOLS.length, 'symbols ->', OUT);
  ws.close();
  process.exit(0);
}

const start = await js(`({ symbol: window.TradingViewApi.activeChart().symbol(), resolution: window.TradingViewApi.activeChart().resolution() })`);
const result = { pulledAt: new Date().toISOString(), source: 'tradingview.com chart via CDP, raw saved points (time_t + offset)', startedOn: start, symbols: {} };

try {
  for (const sym of SYMBOLS) {
    try {
    const got = await setSymbol(sym);
    let shapes;
    if (owner) { // keep only this symbol's drawings (by id) and wait until all the index lists have loaded, or 20 s
      const mine = async () => (await readTools()).filter((d) => owner[d.id] === sym)
      const until = Date.now() + 20000;
      do { await sleep(600); shapes = await mine(); } while (shapes.length < expected[sym] && Date.now() < until);
    } else {
      await sleep(3500);
      shapes = await readTools();
      await sleep(1500);
      const again = await readTools();
      if (again.length !== shapes.length) { await sleep(3000); shapes = await readTools(); } else shapes = again;
    }
    const si = await js(`(() => { const i = window.TradingViewApi.activeChart()._chartWidget.model().mainSeries().symbolInfo(); return i ? { mintick: i.minmov / i.pricescale, symbol: i.full_name || i.ticker || null } : { mintick: null, symbol: null }; })()`);
    result.symbols[sym] = { loadedAs: got, mintick: si.mintick, count: shapes.length, ...(expected[sym] ? { expected: expected[sym] } : {}), shapes };
    console.log(sym.padEnd(24), 'loaded', String(got).padEnd(24), shapes.length, expected[sym] ? `of ${expected[sym]}` : '', 'drawings');
    if (Object.keys(result.symbols).length % 25 === 0) save();
    } catch (e) { // a delisted or unloadable symbol: note it and go on
      result.symbols[sym] = { error: String(e.message || e).slice(0, 200), count: 0, ...(expected[sym] ? { expected: expected[sym] } : {}), shapes: [] };
      console.log(sym.padEnd(24), 'FAILED', String(e.message || e).slice(0, 120));
    }
  }
} finally {
  await setSymbol(start.symbol);
  ws.close();
}
save();
console.log('total', Object.values(result.symbols).reduce((n, s) => n + s.count, 0), '->', OUT);
