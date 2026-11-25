// A concept's teaching card: a few schematic candles with the zone, level or label that is the idea
// (config/concepts.yaml → sketch). Plain SVG in the chart's own colours; units are arbitrary, only the shape matters.
import type { ConceptSketch as Sketch, SketchMark } from '../api'

const W = 280, H = 150, PAD_X = 10, PAD_Y = 16

export function ConceptSketch({ sketch, name }: { sketch: Sketch; name: string }) {
  const bars = sketch.candles
  const marks = sketch.marks ?? []
  const ys = [...bars.flatMap(([, h, l]) => [h, l]), ...marks.flatMap(markYs)]
  const top = Math.max(...ys), bot = Math.min(...ys)
  const slot = (W - 2 * PAD_X) / bars.length
  const x = (i: number) => PAD_X + slot * (i + 0.5)
  const y = (v: number) => PAD_Y + ((top - v) / (top - bot || 1)) * (H - 2 * PAD_Y)
  const anchor = (px: number) => (px < W * 0.25 ? 'start' : px > W * 0.75 ? 'end' : 'middle')
  const body = Math.max(3, slot * 0.56)

  return (
    <figure className="cs">
      <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`${name}, sketch: ${sketch.caption.map(String).join(' ')}`}>
        {marks.filter((m) => m.type === 'band' || m.type === 'box').map((m, k) => {
          const cls = m.tone === 'accent' ? 'cs-zone is-accent' : 'cs-zone'
          if (m.type === 'band') {
            const x0 = x(m.from) - slot / 2, x1 = x(m.to) + slot / 2
            return <g key={`z${k}`}><rect className={cls} x={x0} y={0} width={x1 - x0} height={H} />{m.label && <text className="cs-text" x={x0 + 4} y={11}>{m.label}</text>}</g>
          }
          if (m.type !== 'box') return null
          const x0 = x(m.from) - slot / 2, x1 = x(m.to) + slot / 2, y0 = y(m.hi), y1 = y(m.lo)
          return <g key={`z${k}`}><rect className={cls} x={x0} y={y0} width={x1 - x0} height={Math.max(1, y1 - y0)} />{m.label && <text className={m.tone === 'accent' ? 'cs-text is-accent' : 'cs-text'} x={x1 - 4} y={y0 - 4} textAnchor="end">{m.label}</text>}</g>
        })}
        {bars.map(([o, h, l, c], i) => {
          const up = c >= o
          return (
            <g key={i} className={up ? 'cs-up' : 'cs-down'}>
              <line x1={x(i)} x2={x(i)} y1={y(h)} y2={y(l)} />
              <rect x={x(i) - body / 2} y={y(Math.max(o, c))} width={body} height={Math.max(1, Math.abs(y(o) - y(c)))} />
            </g>
          )
        })}
        {marks.map((m, k) => <Mark key={k} m={m} x={x} y={y} anchor={anchor} />)}
      </svg>
      <figcaption>{sketch.caption.map((l, i) => <span key={i}>{String(l)}</span>)}</figcaption>
    </figure>
  )
}

function markYs(m: SketchMark): number[] {
  switch (m.type) {
    case 'box': return [m.lo, m.hi]
    case 'level': case 'label': return [m.y]
    case 'path': return m.points.map((p) => p[1])
    default: return []
  }
}

function Mark({ m, x, y, anchor }: { m: SketchMark; x: (i: number) => number; y: (v: number) => number; anchor: (px: number) => 'start' | 'end' | 'middle' }) {
  const acc = m.tone === 'accent' ? ' is-accent' : ''
  switch (m.type) {
    case 'level': {
      const x0 = x(m.from), x1 = x(m.to), yy = y(m.y)
      return <g><line className={'cs-line' + acc} x1={x0} x2={x1} y1={yy} y2={yy} strokeDasharray={m.dash ? '4 3' : undefined} />{m.label && <text className={'cs-text' + acc} x={x1} y={yy - 4} textAnchor="end">{m.label}</text>}</g>
    }
    case 'path': {
      const pts = m.points.map(([i, v]) => `${x(i)},${y(v)}`).join(' ')
      const [li, lv] = m.points[m.points.length - 1]
      return <g><polyline className={'cs-line' + acc} points={pts} />{m.label && <text className={'cs-text' + acc} x={x(li)} y={y(lv) - 5} textAnchor={anchor(x(li))}>{m.label}</text>}</g>
    }
    case 'label':
      return <text className={'cs-text' + acc} x={x(m.at)} y={y(m.y)} textAnchor={anchor(x(m.at))} dominantBaseline="middle">{String(m.text)}</text>
    default:
      return null // boxes and bands are drawn under the candles
  }
}
