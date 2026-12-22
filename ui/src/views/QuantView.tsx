// Quant: the section that replaced the Heatmap tab (the view id is still 'heatmap', so saved state, hashes and
// shortcuts keep working). The tabs are grouped by the question they answer; the treemap heatmap is "Market map".
import { useRef, useState, type KeyboardEvent } from 'react'
import { api, useQuery, type Meta } from '../api'
import { PageBar } from '../components/ui'
import { Arbitrage } from '../quant/Arbitrage'
import { Calendar } from '../quant/Calendar'
import { PanelSkeletons, Ready } from '../quant/charts'
import { Models } from '../quant/lab/Models'
import { Macro } from '../quant/Macro'
import { saved } from '../quant/format'
import { Overview } from '../quant/Overview'
import { Positioning } from '../quant/Positioning'
import { Risk } from '../quant/Risk'
import { Seasonality } from '../quant/Seasonality'
import { Sectors } from '../quant/Sectors'
import { Stochastic } from '../quant/Stochastic'
import { Tests } from '../quant/Tests'
import { Volatility } from '../quant/Volatility'
import HeatmapView from './HeatmapView'
import './quant.css'

const GROUPS = [
  { name: 'The market now', tabs: ['Overview', 'Macro', 'Positioning', 'Calendar', 'Sectors', 'Market map'] },
  { name: 'Volatility and risk', tabs: ['Volatility', 'Stochastic', 'Risk'] },
  { name: 'Patterns and models', tabs: ['Seasonality', 'Tests', 'Arbitrage', 'Models'] },
] as const
type Tab = (typeof GROUPS)[number]['tabs'][number]
const TABS: readonly Tab[] = GROUPS.flatMap((g): readonly Tab[] => g.tabs) // the arrow keys walk them in the order they show
/** One sentence for the open tab, shown in Explain mode. */
const PLAIN: Record<Tab, string> = {
  Overview: 'Where the big markets stand today. Start with the figures on top, then open any panel below.',
  Macro: 'The economy behind the prices: interest rates, lending, and how cautious investors are.',
  Positioning: 'Which way large traders are betting, from the weekly US futures report.',
  Calendar: 'Economic announcements due this week that can move prices.',
  Sectors: 'Which industries and companies move the Indonesian index.',
  'Market map': 'Every stock or coin as a box: bigger is a bigger company, the colour shows up or down.',
  Volatility: 'How large price swings are expected to be. It says nothing about direction.',
  Stochastic: 'Mathematical models of how prices and their swings behave.',
  Risk: 'How much one market or stock has lost on bad days, and how deep it has fallen.',
  Seasonality: 'What the same months and weekdays did in past years.',
  Tests: 'Statistical checks on whether a market’s past moves say anything about the next one.',
  Arbitrage: 'Trades that try to earn from a price gap between linked things, and whether they worked.',
  Models: 'Research tools for one market at a time. None of them is a tested trading signal here.',
}
const isTab = (v: unknown): v is Tab => TABS.includes(v as Tab)
/** What a tab looks like while the asset list loads: panels shaped like its own, never one tall slab. */
const SHAPE: Partial<Record<Tab, number>> = { Overview: 6, Stochastic: 4, Risk: 6, Tests: 4, Seasonality: 4, Positioning: 4 }
const shape = (t: Tab) => <div className="q-grid"><PanelSkeletons n={SHAPE[t] ?? 3} blocks={[140, 100]} /></div>

export default function QuantView({ meta }: { meta: Meta }) {
  const [init, save] = saved<Tab>('tab', 'Overview', isTab)
  const [tab, setTab] = useState(init)
  const [market, setMarket] = useState<string | null>(null) // COT market handed over from the Overview's bars
  const q = useQuery('q:meta', api.quant.meta)
  const refs = useRef<(HTMLButtonElement | null)[]>([])
  const go = (t: Tab) => { setTab(t); save(t) }
  const onKey = (e: KeyboardEvent) => {
    const i = TABS.indexOf(tab)
    const j = e.key === 'ArrowRight' ? (i + 1) % TABS.length : e.key === 'ArrowLeft' ? (i + TABS.length - 1) % TABS.length
      : e.key === 'Home' ? 0 : e.key === 'End' ? TABS.length - 1 : -1
    if (j < 0) return
    e.preventDefault(); go(TABS[j]); refs.current[j]?.focus()
  }
  const at = TABS.indexOf(tab)
  return (
    <div className="page q">
      <PageBar title="Quant" />
      <div className="q-nav" role="tablist" aria-label="Quant tabs" onKeyDown={onKey}>
        {GROUPS.map((g) => (
          <div key={g.name} className="q-group" role="presentation">
            <span className="q-group-name" aria-hidden="true">{g.name}</span>
            <div className="q-group-tabs" role="presentation">
              {g.tabs.map((t) => {
                const i = TABS.indexOf(t)
                return (
                  <button key={t} ref={(el) => { refs.current[i] = el }} type="button" role="tab" id={`q-tab-${i}`} aria-controls="q-panel"
                    aria-selected={tab === t} tabIndex={tab === t ? 0 : -1} onClick={() => go(t)}>{t}</button>)
              })}
            </div>
          </div>))}
      </div>
      <p className="plain q-tabplain">{PLAIN[tab]}</p>
      <div key={tab} className={tab === 'Market map' ? 'page-body is-map' : 'page-body'} role="tabpanel" id="q-panel" aria-labelledby={`q-tab-${at}`}>
        {tab === 'Market map' ? <HeatmapView meta={meta} />
          : tab === 'Sectors' ? <Sectors />
          : tab === 'Calendar' ? <Calendar tz={meta.display_timezone} />
          : tab === 'Volatility' ? <Volatility />
          : tab === 'Arbitrage' ? <Arbitrage />
          : tab === 'Models' ? <Models />
          : tab === 'Macro' ? <Macro />
          : (
            <Ready q={q} h={420} fallback={shape(tab)}>{(m) => (
              tab === 'Overview' ? <Overview meta={m} tz={meta.display_timezone} onOpenCot={(k) => { setMarket(k); go('Positioning') }} />
                : tab === 'Seasonality' ? <Seasonality meta={m} />
                : tab === 'Stochastic' ? <Stochastic meta={m} />
                : tab === 'Risk' ? <Risk meta={m} />
                : tab === 'Tests' ? <Tests meta={m} />
                : <Positioning meta={m} market={market} onMarket={setMarket} />)}</Ready>)}
      </div>
    </div>
  )
}
