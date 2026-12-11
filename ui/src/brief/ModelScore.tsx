// Round 12 live scorecard: a call's champion against its shadow challengers (src/edgewise/brief/tournament.py), and a
// range band's live share held, the model's band against the live correction (src/edgewise/brief/conformal.py).
// Chart first, three tiles, one sentence; the rule, the design figures and the spent-period looks sit behind Info.
import type { BandLive, Tournament } from '../api'
import { Info } from '../components/ui'
import { fmtNum } from '../lib/format'
import { rate } from './fmt'
import { Tile } from './parts'
import './modelscore.css'

type Row = { label: string; v: number | null; ci: [number, number] | null; n: number; ghost?: number | null; tag?: string }
const W = 360, ROW = 22, LEFT = 104, RIGHT = 22, LO = 0.3, HI = 1

/** Dots with 95% whiskers on a shared 30-100% axis; `mark` draws the bar to beat. `ghost`: the model's own figure. */
function Plot({ rows, mark, label }: { rows: Row[]; mark: number | null; label: string }) {
  const x = (v: number) => LEFT + ((Math.min(HI, Math.max(LO, v)) - LO) / (HI - LO)) * (W - LEFT - RIGHT)
  const h = rows.length * ROW + 18
  return (
    <svg className="ms-plot num" viewBox={`0 0 ${W} ${h}`} role="img" aria-label={label}>
      {[0.4, 0.6, 0.8, 1].map((t) => <line key={t} className="ms-grid" x1={x(t)} x2={x(t)} y1={4} y2={h - 16} />)}
      {mark != null && <line className="ms-mark" x1={x(mark)} x2={x(mark)} y1={2} y2={h - 14} />}
      {rows.map((r, i) => {
        const y = 12 + i * ROW
        return (
          <g key={r.label} data-tag={r.tag}>
            <text x={LEFT - 6} y={y + 4} textAnchor="end">{r.label}</text>
            {r.ghost != null && <circle className="ms-ghost" cx={x(r.ghost)} cy={y} r={4} />}
            {r.v == null
              ? <text className="ms-none" x={LEFT + 4} y={y + 4}>no live outcome yet</text>
              : <>
                {r.ci && <line className="ms-ci" x1={x(r.ci[0])} x2={x(r.ci[1])} y1={y} y2={y} />}
                <circle className="ms-dot" cx={x(r.v)} cy={y} r={4.5} />
                <title>{`${r.label}: ${rate(r.v, 1)} of ${fmtNum(r.n, 0)}${r.ci ? `, 95% interval ${rate(r.ci[0])} to ${rate(r.ci[1])}` : ''}${r.ghost != null ? `; model's own band ${rate(r.ghost, 1)}` : ''}`}</title>
              </>}
          </g>
        )
      })}
      {[0.4, 0.6, 0.8, 1].map((t) => <text key={t} x={x(t)} y={h - 3} textAnchor="middle">{fmtNum(t * 100, 0)}%</text>)}
    </svg>
  )
}

const NAME: Record<string, string> = { champion: 'Champion', rupiah_ecb: 'Rupiah (ECB)', nickel_coal: 'Nickel + coal', bagged: 'Bagged', regime: 'Regime', dvol: 'DVOL' }
const name = (k: string) => NAME[k] ?? k

/** `t`: the call's tournament. `bands`: the range bands' live record (crypto). `title` names the call. */
export function ModelScore({ title, t, bands, level = 0.8 }: { title: string; t?: Tournament | null; bands?: BandLive[] | null; level?: number }) {
  if (!t && !bands?.length) return null
  const champ = t?.champion
  const hits: Row[] = t ? [{ label: name('champion'), v: champ?.hit ?? null, ci: champ?.ci ?? null, n: champ?.n ?? 0, tag: 'champion' },
    ...t.challengers.map((c) => ({ label: `${name(c.model)}${c.status === 'promoted' ? ' ★' : ''}`, v: c.hit, ci: c.ci, n: c.n, tag: c.status })),
    // a challenger in shadow with no logged call yet still gets its row
    ...t.shadow.filter((m) => !t.challengers.some((c) => c.model === m)).map((m) => ({ label: name(m), v: null, ci: null, n: 0, tag: 'shadow' }))] : []
  const bandRows: Row[] = (bands ?? []).map((b) => ({ label: b.h ? `+${b.h}h close` : (b.what ?? 'band'), v: b.adjusted_held, ci: b.adjusted_ci, n: b.n, ghost: b.model_held }))
  const b0 = bands?.[0]
  const commoner = champ?.up_share != null ? Math.max(champ.up_share, 1 - champ.up_share) : null
  const promoted = t?.promoted
  return (
    <div className="ms" role="group" aria-label={`${title}: live scorecard`}>
      <h4 className="ms-title">{title}</h4>
      <ul className="rep-tiles ms-tiles">
        {t && <Tile label="Live hit rate" value={champ?.n ? rate(champ.hit, 1) : '—'}
          note={champ?.n ? `${fmtNum(champ.n, 0)} calls · 95%: ${rate(champ.ci?.[0])}–${rate(champ.ci?.[1])}` : 'no live outcome yet'}
          info={`The ${promoted ? `promoted ${name(promoted)}` : 'champion'}'s calls logged before the outcome and scored after it. Always the commoner side on the same rows: ${rate(commoner, 1)}.`} />}
        {b0 && <Tile label={`Range held live${b0.h ? ', +1h' : ''}`} value={b0.n ? rate(b0.adjusted_held, 1) : '—'}
          note={b0.n ? `model's own ${rate(b0.model_held, 1)} · ${fmtNum(b0.n, 0)}` : 'no live outcome yet'}
          info={`Built to hold ${rate(level)}. The band is widened after misses and narrowed after hits (adaptive conformal, round 12); the hollow dot is the model's own band.`} />}
        {t && <Tile label="Challengers" value={promoted ? `${name(promoted)} promoted` : `${t.shadow.length} in shadow`}
          note={t.not_admitted.length ? `${t.not_admitted.length} failed design` : `${fmtNum(t.min_n, 0)} live calls before any can take over`}
          info={t.rule} />}
      </ul>
      <div className="ms-plots">
        {hits.length > 0 && <figure><figcaption>Right side of the move, live <Info label="About the challengers">
          <p>{t!.rule}</p>
          {t!.challengers.map((c) => (
            <p key={c.model}><b>{name(c.model)}</b>: {c.n ? `${rate(c.hit, 1)} of ${fmtNum(c.n, 0)} against the champion's ${rate(c.champion_hit, 1)} (right where it was wrong ${c.right_where_champion_wrong}, the reverse ${c.wrong_where_champion_right}; p ${fmtNum(c.p_holm, 3)} after Holm).` : 'no live outcome yet.'}
              {c.history?.spent && ` History, ${c.history.spent.label}: ${rate(c.history.spent.hit_challenger, 1)} against ${rate(c.history.spent.hit_champion, 1)}.`}</p>))}
          {t!.not_admitted.length > 0 && <p>Failed design and not run: {t!.not_admitted.map(name).join(', ')}.</p>}
        </Info></figcaption>
          <Plot rows={hits} mark={commoner} label={`${title}: live hit rate of the champion and each challenger, with 95% intervals`} /></figure>}
        {bandRows.length > 0 && <figure><figcaption>Range held, live</figcaption>
          <Plot rows={bandRows} mark={level} label={`${title}: live share inside the range, adjusted and the model's own`} /></figure>}
      </div>
    </div>
  )
}
