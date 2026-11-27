// One-time, read-only export of Rassam's TradingView drawing templates (GET only) through TradingView Desktop's CDP.
import { writeFileSync } from 'node:fs'
const out = process.argv[2]
const pages = await (await fetch('http://127.0.0.1:9222/json')).json()
const page = pages.find((p) => p.type === 'page' && p.url.includes('tradingview.com/chart'))
if (!page) throw new Error('no chart page')
const ws = new WebSocket(page.webSocketDebuggerUrl)
await new Promise((r) => ws.addEventListener('open', r))
let id = 0
const call = (expression) => new Promise((res) => {
  const my = ++id
  ws.addEventListener('message', function h(ev) { const m = JSON.parse(ev.data); if (m.id === my) { ws.removeEventListener('message', h); res(m.result) } })
  ws.send(JSON.stringify({ id: my, method: 'Runtime.evaluate', params: { expression, awaitPromise: true, returnByValue: true } }))
})
const TOOLS = ['LineToolTrendLine','LineToolRay','LineToolInfoLine','LineToolExtended','LineToolTrendAngle','LineToolHorzLine','LineToolHorzRay','LineToolVertLine','LineToolCrossLine',
  'LineToolParallelChannel','LineToolRegressionTrend','LineToolFlatBottom','LineToolDisjointAngle','LineToolPitchfork','LineToolSchiffPitchfork','LineToolPitchfan',
  'LineToolFibRetracement','LineToolTrendBasedFibExtension','LineToolFibChannel','LineToolFibTimeZone','LineToolFibSpeedResistanceFan','LineToolTrendBasedFibTime','LineToolFibCircles','LineToolFibSpiral','LineToolFibSpeedResistanceArcs','LineToolFibWedge',
  'LineToolGannSquare','LineToolGannFixed','LineToolGannComplex','LineToolGannFan',
  'LineToolBrush','LineToolHighlighter','LineToolArrowMarker','LineToolArrow','LineToolArrowMarkUp','LineToolArrowMarkDown','LineToolRectangle','LineToolRotatedRectangle','LineToolPath','LineToolCircle','LineToolEllipse','LineToolPolyline','LineToolTriangle','LineToolArc','LineToolBezierQuadro','LineToolBezierCubic',
  'LineToolText','LineToolTextAbsolute','LineToolNote','LineToolNoteAbsolute','LineToolPriceNote','LineToolPriceLabel','LineToolCallout','LineToolComment','LineToolBalloon','LineToolSignpost','LineToolFlagMark','LineToolTable',
  'LineTool5PointsPattern','LineToolCypherPattern','LineToolHeadAndShoulders','LineToolABCD','LineToolTrianglePattern','LineToolThreeDrivers',
  'LineToolElliottImpulse','LineToolElliottCorrection','LineToolElliottTriangle','LineToolElliottDoubleCombo','LineToolElliottTripleCombo',
  'LineToolCircleLines','LineToolTimeCycles','LineToolSineLine',
  'LineToolRiskRewardLong','LineToolRiskRewardShort','LineToolPrediction','LineToolDateRange','LineToolPriceRange','LineToolDateAndPriceRange','LineToolBarsPattern','LineToolGhostFeed','LineToolProjection','LineToolFixedRangeVolumeProfile','LineToolAnchoredVWAP']
const expr = `(async () => {
  const tools = ${JSON.stringify(TOOLS)}, all = {}
  for (const t of tools) {
    const r = await fetch('/drawing-templates/' + t + '/', { credentials: 'include' })
    if (!r.ok) continue
    const names = await r.json()
    if (!Array.isArray(names) || !names.length) continue
    all[t] = {}
    for (const n of names) {
      const q = await fetch('/drawing-template/' + t + '/?templateName=' + encodeURIComponent(n), { credentials: 'include' })
      const body = q.ok ? await q.json() : { error: q.status }
      all[t][n] = body && typeof body.content === 'string' ? JSON.parse(body.content) : body
    }
  }
  return all
})()`
const r = await call(expr)
ws.close()
if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails).slice(0, 400))
const data = r.result.value
writeFileSync(out, JSON.stringify({ exported_at: new Date().toISOString(), source: 'TradingView Desktop, /drawing-templates (read-only GET), one-time export', templates: data }, null, 2))
for (const [t, v] of Object.entries(data)) console.log(t, Object.keys(v).length, Object.keys(v).join(' | ').slice(0, 160))
