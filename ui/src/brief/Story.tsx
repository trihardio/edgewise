// Brief → Today in the IHSG: what happened and what moved with it, the stance, the candle and swing structure, the
// levels several methods agree on with their simulated odds, and an up and a down scenario
// (src/lemma/brief/story.py). Built by rule from the brief's numbers; nothing here is a forecast of direction.
import type { Brief, BriefLevel, BriefScenario } from '../api'
import { Info, More } from '../components/ui'
import { fmtNum } from '../lib/format'
import { pct, rate } from './fmt'
import { Chip, Lead, Section } from './parts'

function Levels({ rows }: { rows: BriefLevel[] }) {
  return (
    <table className="rep-table">
      <caption className="sr-only">Levels around the close, nearest resistance to nearest support</caption>
      <thead><tr><th scope="col" className="bf-left">Level</th><th scope="col">From close</th><th scope="col" className="bf-left">Named by</th>
        <th scope="col">Close beyond it tomorrow</th><th scope="col">Within 5 sessions</th></tr></thead>
      <tbody>{rows.map((g) => (
        <tr key={`${g.side}${g.price}`}>
          <th scope="row" className="bf-left bf-level"><span className="num">{fmtNum(g.price, 0)}</span> <span className="mute">{g.side}</span></th>
          <td className={`num ${g.pct > 0 ? 'up' : 'dn'}`}>{pct(g.pct)}</td>
          <td className="bf-left">{g.kinds.join(' + ')}{g.methods > 1 ? <> <Chip>{g.methods} methods</Chip></> : null}</td>
          <td className="num">{rate(g.reach_1d)}</td><td className="num">{rate(g.reach_5d)}</td>
        </tr>))}</tbody>
    </table>
  )
}

function Scenario({ title, s, tone }: { title: string; s: BriefScenario; tone: 'up' | 'dn' }) {
  return (
    <div className="bf-scen">
      <h3><Chip tone={tone}>{title}</Chip><Info label={`What would cause it: ${title}`}><b>What would cause it:</b> {s.causes.join('; ')}.</Info></h3>
      <p className="selectable">{s.text}</p>
      {s.targets.length > 0 && <p className="bf-fine selectable">Odds of a close beyond: {s.targets.map((t) => `${fmtNum(t.price, 0)} ${rate(t.reach_1d)} tomorrow, ${rate(t.reach_5d)} in 5 sessions`).join(' · ')}.</p>}
    </div>
  )
}

export function StorySection({ brief }: { brief: Brief }) {
  const s = brief.story
  if (!s) return null
  const w = s.why
  const rows = [...[...s.levels.resistances].reverse(), ...s.levels.supports]
  return (
    <Section title="Today in the IHSG" aside="known at 16:30"
      info="What happened, why, the levels and two scenarios. Built by rule from the brief's numbers and known at 16:30 Jakarta; nothing here is a forecast of direction.">
      <div className="bf-cols">
      <div className="bf-col">
      <Lead text={s.summary} />
      <dl className="bf-kv bf-read selectable">
        <dt>Stance</dt><dd><Chip tone={s.stance.label === 'Bullish' ? 'up' : s.stance.label === 'Bearish' ? 'dn' : undefined}>{s.stance.label}</Chip>{' '}
          {s.stance.reasons.join(' · ')}.</dd>
        <dt>Candle</dt><dd><Lead className="" text={`${s.candle.text}${s.candle.patterns.length > 0 ? ` Named pattern: ${s.candle.patterns.join(', ')}.` : ''}`} /></dd>
        <dt>Structure</dt><dd><Lead className="" text={`The confirmed swings show ${s.structure.dow}. ${s.structure.leg?.text ?? ''} Elliott: ${s.structure.elliott}`} /></dd>
      </dl>
      {w.rows.length > 0 && (
        <table className="rep-table">
          <caption className="sr-only">What moved with the IHSG today</caption>
          <thead><tr><th scope="col" className="bf-left">Outside link</th><th scope="col">Its move</th><th scope="col">Usual link with the IHSG <Info label="What the usual link is">The correlation over the last {fmtNum(w.sessions, 0)} sessions. It shows what moved together, not what caused what.</Info></th><th scope="col">Share of today's move</th></tr></thead>
          <tbody>
            {w.rows.map((r) => (
              <tr key={r.key}><th scope="row" className="bf-left">{r.label}</th><td className={`num ${r.move > 0 ? 'up' : r.move < 0 ? 'dn' : ''}`}>{pct(r.move)}</td>
                <td className="num">{fmtNum(r.corr, 2)}</td><td className={`num ${r.effect_pct > 0 ? 'up' : r.effect_pct < 0 ? 'dn' : ''}`}>{pct(r.effect_pct)}</td></tr>))}
            <tr><th scope="row" className="bf-left">Local (not explained by these)</th><td /><td />
              <td className={`num ${(w.local_pct ?? 0) > 0 ? 'up' : 'dn'}`}>{pct(w.local_pct)}</td></tr>
          </tbody>
        </table>)}
      {s.context.length > 0 && (
        <p className="bf-fine selectable"><b>Backdrop:</b> {s.context.map((c) => `${c.label} ${c.unit === '%' ? pct(c.value, 1) : c.unit === 'pts' ? `${c.value > 0 ? '+' : '−'}${fmtNum(Math.abs(c.value), 2)} pts` : fmtNum(c.value, 1)}`).join(' · ')}.
</p>)}
      </div>
      <div className="bf-col">
      <Levels rows={rows} />
      </div>
      </div>
      <div className="bf-scens">
        <Scenario title="If it goes up" s={s.scenarios.up} tone="up" />
        <Scenario title="If it goes down" s={s.scenarios.down} tone="dn" />
      </div>
      <More label="Which levels matter"><p>{s.level_finding} {s.structure.note} {s.caveat}</p></More>
    </Section>
  )
}
