// The live view of a bot run: one sentence in plain words for what it is doing right now (live.ts inWords) beside a small
// scene of it (a spider crawling a web for a page it reads, a magnifier sweeping results for a search, a letter sent to a
// teammate...), the stages of the run and the last things it finished. The counts, the helpers, the clock and every step
// are one fold below (Behind). The events come from the Claude CLI's own stream, so it shows
// what the bot really does. The bot acts its step out with a prop (Prop.tsx); once a step has content (a note's lines,
// search results, thinking text), StepView.tsx shows it in place of the scene, and BrainTrail.tsx lights the vault notes
// the run goes through. Motion stops for people who ask the system for reduced motion.
import { Brain, Check, FileText, FolderSearch, Globe, ListChecks, PenLine, Search, Square, Terminal, Users, Wrench, X, type LucideIcon } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import type { Bot } from '../api'
import { current, focusOf, inWords, lanes, lately, phases, prettySub, tally, type Lane, type Phase, type Step, type StepKind } from './live'
import { fmtDuration, stopRun, useNow, type Run } from './runs'
import { BrainTrail } from './BrainTrail'
import { DocReader } from './DocReader'
import { Prop } from './Prop'
import { Sprite } from './Sprite'
import { StepView } from './StepView'
import './activity.css'

const ICON: Record<StepKind, LucideIcon> = {
  crawl: Globe, search: Search, read: FileText, scan: FolderSearch, write: PenLine, delegate: Users, plan: ListChecks,
  compute: Terminal, tool: Wrench, think: Brain, say: PenLine,
}

function useReducedMotion() {
  const [reduced, setReduced] = useState(() => typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches)
  useEffect(() => {
    if (typeof matchMedia !== 'function') return
    const mq = matchMedia('(prefers-reduced-motion: reduce)')
    const on = () => setReduced(mq.matches)
    mq.addEventListener('change', on)
    return () => mq.removeEventListener('change', on)
  }, [])
  return reduced
}

// ── the scenes (320 x 180) ───────────────────────────────────────────────────

const CX = 160, CY = 90
const vertex = (r: number, k: number): [number, number] => [CX + r * Math.cos((k * Math.PI) / 4 - Math.PI / 2), CY + r * Math.sin((k * Math.PI) / 4 - Math.PI / 2)]
const ring = (r: number) => Array.from({ length: 8 }, (_, k) => vertex(r, k).map((v) => v.toFixed(1)).join(',')).join(' ')
const route = (steps: [number, number][]) => `M${CX},${CY} ` + steps.map(([r, k]) => `L${vertex(r, k).map((v) => v.toFixed(1)).join(',')}`).join(' ') + ' Z'
// out along a spoke, then round the web ring by ring, back to the middle
const SPIDER_PATH = route([[72, 0], [72, 1], [72, 2], [54, 2], [54, 3], [54, 4], [36, 4], [36, 5], [36, 6], [18, 6], [18, 7]])

/** A web crawler: a spider walks a web and the pages at its ends light up as it reaches them. */
function Crawl({ still }: { still: boolean }) {
  return (
    <g>
      {[0, 1, 2, 3, 4, 5, 6, 7].map((k) => <line key={k} className="act-web" x1={CX} y1={CY} x2={vertex(72, k)[0]} y2={vertex(72, k)[1]} />)}
      {[18, 36, 54, 72].map((r) => <polygon key={r} className="act-web" points={ring(r)} />)}
      {[0, 1, 2, 3, 4, 5, 6, 7].map((k) => {
        const [x, y] = vertex(72, k)
        return <rect key={k} className="act-page" x={x - 5} y={y - 6} width="10" height="12" rx="2" style={{ animationDelay: `${k * 1.1}s` }} />
      })}
      <g className="act-spider" transform={still ? `translate(${vertex(72, 0)[0]} ${vertex(72, 0)[1]})` : undefined}>
        {!still && <animateMotion dur="9s" repeatCount="indefinite" rotate="auto" path={SPIDER_PATH} />}
        <g transform="scale(1.7)">
          <circle r="4.2" /><circle cx="5.4" r="2.6" />
          {[-1, 1].flatMap((side) => [-3, -1, 1, 3].map((o) => <line key={`${side}${o}`} x1={o} y1="0" x2={o * 2.2} y2={side * 7.5} />))}
        </g>
      </g>
    </g>
  )
}

/** A search: a magnifier sweeps down a list of results. */
function SearchScene() {
  return (
    <g>
      {[0, 1, 2, 3, 4].map((k) => (
        <g key={k} className="act-row" style={{ animationDelay: `${k * 0.55}s` }}>
          <rect x="70" y={22 + k * 28} width="150" height="9" rx="3" /><rect x="70" y={34 + k * 28} width="104" height="5" rx="2.5" />
        </g>
      ))}
      <g className="act-lens"><circle r="15" /><line x1="11" y1="11" x2="24" y2="24" /></g>
    </g>
  )
}

/** Reading a note: a highlight moves down the lines and each one brightens as it is read. */
function Read() {
  const widths = [96, 74, 104, 62, 100, 84, 54, 96, 44]
  return (
    <g>
      <path className="act-sheet" d="M100 14h96l24 24v128H100z" />
      <path className="act-sheet" d="M196 14v24h24" />
      {widths.map((w, k) => <rect key={k} className="act-line" x="114" y={50 + k * 12.5} width={w} height="5" rx="2.5" style={{ animationDelay: `${k * 0.42}s` }} />)}
      <rect className="act-hl" x="108" y="46" width="104" height="13" rx="3" />
    </g>
  )
}

/** Searching many files: a beam sweeps a grid and the files that match flash. */
function Scan() {
  return (
    <g>
      {Array.from({ length: 24 }, (_, i) => {
        const c = i % 6, r = Math.floor(i / 6), hit = (i * 7) % 5 < 2
        return <rect key={i} className={hit ? 'act-file act-hit' : 'act-file'} x={52 + c * 38} y={28 + r * 34} width="26" height="22" rx="3" style={{ animationDelay: `${c * 0.5}s` }} />
      })}
      <rect className="act-beam" x="46" y="18" width="3" height="146" rx="1.5" />
    </g>
  )
}

/** A computation: bars rise and fall under a command prompt. */
function Compute() {
  const delays = [0, 0.35, 0.7, 0.2, 0.55, 0.9, 0.1, 0.45]
  return (
    <g>
      <line className="act-base" x1="48" x2="272" y1="136" y2="136" />
      {delays.map((d, k) => <rect key={k} className="act-bar" x={58 + k * 26} y={46} width="16" height="90" rx="2" style={{ animationDelay: `${d}s`, animationDuration: `${1.6 + (k % 3) * 0.4}s` }} />)}
      <text className="act-prompt" x="48" y="162">&gt; working<tspan className="act-cursor">_</tspan></text>
    </g>
  )
}

/** Writing a note: lines are drawn one after another. */
function Write() {
  return (
    <g>
      <rect className="act-sheet" x="96" y="14" width="128" height="152" rx="6" />
      {[0, 1, 2, 3, 4, 5].map((k) => {
        const len = [90, 72, 96, 60, 84, 48][k]
        return <path key={k} className="act-ink" d={`M112 ${46 + k * 20}h${len}`} style={{ ['--len' as string]: len, animationDelay: `${k * 0.6}s` }} />
      })}
      <g className="act-pen"><path d="M0 0l10-10 5 5-10 10-6 1z" /></g>
    </g>
  )
}

/** Asking a teammate: a letter travels from the bot to the teammate. */
function Delegate({ who, still }: { who: string; still: boolean }) {
  const name = prettySub(who)
  return (
    <g>
      <rect className="act-box" x="26" y="58" width="84" height="64" rx="8" />
      <text className="act-boxtext" x="68" y="94" textAnchor="middle">the bot</text>
      <rect className="act-box act-pulse" x="210" y="58" width="84" height="64" rx="8" />
      <text className="act-boxtext" x="252" y="94" textAnchor="middle">{name.length > 13 ? name.slice(0, 12) + '…' : name}</text>
      <line className="act-wire" x1="114" y1="90" x2="206" y2="90" />
      <g className="act-letter" transform={still ? 'translate(150 90)' : undefined}>
        {!still && <animateMotion dur="2.4s" repeatCount="indefinite" path="M114,90 L206,90" />}
        <rect x="-9" y="-6" width="18" height="12" rx="2" /><polyline points="-9,-6 0,1 9,-6" />
      </g>
    </g>
  )
}

function Think() {
  return (
    <g>
      <circle className="act-bubble" cx="104" cy="128" r="3" style={{ animationDelay: '0s' }} />
      <circle className="act-bubble" cx="116" cy="116" r="5" style={{ animationDelay: '0.25s' }} />
      <ellipse className="act-cloud" cx="170" cy="86" rx="62" ry="32" />
      {[0, 1, 2].map((k) => <circle key={k} className="act-dot" cx={146 + k * 24} cy="86" r="5" style={{ animationDelay: `${k * 0.25}s` }} />)}
    </g>
  )
}

function Plan() {
  return (
    <g>
      {[0, 1, 2, 3].map((k) => (
        <g key={k}>
          <rect className="act-check-box" x="84" y={32 + k * 34} width="20" height="20" rx="4" />
          <path className="act-tick" d={`M88 ${43 + k * 34}l5 5 8-10`} style={{ animationDelay: `${k * 0.8}s` }} />
          <rect className="act-line" x="116" y={38 + k * 34} width={[110, 86, 100, 70][k]} height="7" rx="3.5" />
        </g>
      ))}
    </g>
  )
}

function Gear() {
  return (
    <g className="act-gear">
      {Array.from({ length: 8 }, (_, k) => <rect key={k} x={CX - 6} y={CY - 40} width="12" height="14" rx="2" transform={`rotate(${k * 45} ${CX} ${CY})`} />)}
      <circle cx={CX} cy={CY} r="30" /><circle cx={CX} cy={CY} r="11" />
    </g>
  )
}

function Scene({ kind, who }: { kind: StepKind; who: string }) {
  const still = useReducedMotion()
  return (
    <svg className="act-svg" viewBox="0 0 320 180" role="img" aria-hidden="true" data-kind={kind}>
      {kind === 'crawl' && <Crawl still={still} />}
      {kind === 'search' && <SearchScene />}
      {kind === 'read' && <Read />}
      {kind === 'scan' && <Scan />}
      {kind === 'compute' && <Compute />}
      {(kind === 'write' || kind === 'say') && <Write />}
      {kind === 'delegate' && <Delegate who={who} still={still} />}
      {kind === 'plan' && <Plan />}
      {kind === 'tool' && <Gear />}
      {kind === 'think' && <Think />}
    </svg>
  )
}

// ── the step list ────────────────────────────────────────────────────────────

export function StepList({ steps, follow = false }: { steps: Step[]; follow?: boolean }) {
  const box = useRef<HTMLOListElement>(null)
  useEffect(() => { if (follow && box.current) box.current.scrollTop = box.current.scrollHeight }, [steps.length, follow])
  if (!steps.length) return null
  return (
    <ol className="act-steps" ref={box}>
      {steps.map((s) => {
        const Icon = ICON[s.kind]
        return (
          <li key={s.id} className="act-step" data-status={s.status}>
            <span className="act-ico"><Icon size={15} strokeWidth={1.7} aria-hidden="true" /></span>
            <span className="act-what">
              {s.sub && <em className="act-sub">{prettySub(s.sub)}</em>}
              <span className="act-label">{s.label}</span>
              {s.detail && <span className="act-detail mono mute">{s.detail}</span>}
            </span>
            <span className="act-state">
              {s.status === 'running' ? <i className="act-spin" role="img" aria-label="in progress" />
                : s.status === 'failed' ? <><X size={14} strokeWidth={2} aria-hidden="true" /><span className="sr-only">failed</span></>
                : <><Check size={14} strokeWidth={2} aria-hidden="true" /><span className="sr-only">done</span></>}
              {s.end && <span className="num mute">{fmtDuration((s.end - s.at) / 1000)}</span>}
            </span>
          </li>
        )
      })}
    </ol>
  )
}

// ── the run at a glance ──────────────────────────────────────────────────────

const IDLE_AFTER = 45 // seconds without an event before the stage says so

/** Gathering the data → planning → helpers at work → answer, with the current one lit. */
function PhaseStrip({ list }: { list: Phase[] }) {
  return (
    <ol className="act-phases" aria-label="Where the run is">
      {list.map((p) => (
        <li key={p.id} className="act-phase" data-status={p.status}>
          <span className="act-phase-dot" aria-hidden="true">{p.status === 'done' ? <Check size={11} strokeWidth={3} /> : p.status === 'failed' ? <X size={11} strokeWidth={3} /> : null}</span>
          <span className="act-phase-label">{p.label}</span>
          {p.note && <span className="act-phase-note num mute">{p.note}</span>}
          <span className="sr-only">{p.status === 'active' ? '(now)' : `(${p.status})`}</span>
        </li>
      ))}
    </ol>
  )
}

/** Counters for the work done so far: one number per kind, team-wide. */
function Tiles({ steps }: { steps: Step[] }) {
  const t = tally(steps)
  const tiles: [string, number, string][] = [
    ['Web searches', t.search, 'web'], ['Pages read', t.crawl, 'web'], ['Notes and files', t.read + t.write, 'files'],
    ['Commands', t.compute, 'cmd'],
  ]
  return (
    <dl className="act-tiles">
      {tiles.map(([label, n, k]) => (
        <div key={label} className="act-tile" data-k={k}><dt>{label}</dt><dd className="num">{n}</dd></div>
      ))}
      {t.failed > 0 && <div className="act-tile" data-k="failed"><dt>Refused or failed</dt><dd className="num">{t.failed}</dd></div>}
    </dl>
  )
}

const LANE_STATE: Record<Lane['status'], string> = { waiting: 'Waiting', working: 'Working', done: 'Done', failed: 'Failed', unused: 'Not used' }

/** One card per teammate: waiting, working on what, or done in how long, and how much it fetched. */
function Lanes({ list, now }: { list: Lane[]; now: number }) {
  return (
    <ul className="act-lanes" aria-label="The team">
      {list.map((l) => {
        const took = l.at ? fmtDuration(((l.end ?? now) - l.at) / 1000) : ''
        const bits = [l.tally.search && `${l.tally.search} search${l.tally.search === 1 ? '' : 'es'}`, l.tally.crawl && `${l.tally.crawl} page${l.tally.crawl === 1 ? '' : 's'}`,
          (l.tally.read + l.tally.write) && `${l.tally.read + l.tally.write} file${l.tally.read + l.tally.write === 1 ? '' : 's'}`, l.tally.compute && `${l.tally.compute} command${l.tally.compute === 1 ? '' : 's'}`].filter(Boolean)
        return (
          <li key={l.key} className="act-lane" data-status={l.status}>
            <p className="act-lane-head">
              <span className="act-lane-dot" aria-hidden="true" />
              <span className="act-lane-name">{l.name}</span>
              <span className="act-lane-state num">{LANE_STATE[l.status]}{took && ` ${took}`}</span>
            </p>
            <p className="act-lane-doing mute">
              {l.status === 'waiting' ? 'Not asked yet' : l.status === 'unused' ? 'Not needed for this question' : l.doing ? inWords(l.doing) : 'Starting'}
            </p>
            {bits.length > 0 && <p className="act-lane-tally num mute">{bits.join(', ')}</p>}
          </li>
        )
      })}
    </ul>
  )
}

const TONE: Record<StepKind, string> = {
  search: 'web', crawl: 'web', compute: 'cmd', tool: 'cmd', read: 'files', scan: 'files', write: 'files', plan: 'files',
  delegate: 'brief', think: 'quiet', say: 'quiet',
}

/** Who did what, when: one row for the bot and one per teammate, each step a bar on a shared clock. */
function Timeline({ run, list, now }: { run: Run; list: Lane[]; now: number }) {
  const end = run.status === 'running' ? now : Math.max(run.started + 1000, ...run.steps.map((s) => s.end ?? s.at))
  const span = Math.max(10_000, end - run.started)
  const x = (t: number) => `${(((t - run.started) / span) * 100).toFixed(2)}%`
  const w = (a: number, b: number) => `${Math.max(0.5, ((b - a) / span) * 100).toFixed(2)}%`
  const rows: { key: string; name: string; steps: Step[]; brief?: Lane }[] = [
    { key: 'lead', name: run.botName, steps: run.steps.filter((s) => !s.sub && s.kind !== 'delegate') },
    ...list.map((l) => ({ key: l.key, name: l.name, steps: run.steps.filter((s) => s.sub === l.key), brief: l })),
  ]
  const ticks = [0, 0.25, 0.5, 0.75, 1]
  return (
    <figure className="act-tl">
      <figcaption className="act-tl-legend mute">
        <span data-k="web">Web</span><span data-k="cmd">Commands</span><span data-k="files">Notes and files</span><span data-k="quiet">Thinking and writing</span>
      </figcaption>
      <div className="act-tl-rows" role="img" aria-label={`Timeline of the run: ${rows.map((r) => `${r.name}, ${r.steps.length} steps`).join('; ')}`}>
        {rows.map((r) => (
          <div key={r.key} className="act-tl-row">
            <span className="act-tl-name">{r.name}</span>
            <span className="act-tl-track">
              {r.brief?.at && <i className="act-tl-brief" style={{ left: x(r.brief.at), width: w(r.brief.at, r.brief.end ?? end) }} />}
              {r.steps.map((s) => (
                <i key={s.id} className="act-tl-bar" data-k={TONE[s.kind]} data-status={s.status}
                  style={{ left: x(s.at), width: w(s.at, s.end ?? end) }} title={`${s.label}${s.detail ? ': ' + s.detail : ''}`} />
              ))}
            </span>
          </div>
        ))}
        <div className="act-tl-row act-tl-axis" aria-hidden="true">
          <span />
          <span className="act-tl-track">{ticks.map((f) => <b key={f} style={{ left: `${f * 100}%` }}>{fmtDuration((span * f) / 1000)}</b>)}</span>
        </div>
      </div>
    </figure>
  )
}

// ── the technical side, folded ───────────────────────────────────────────────

/** What a reader can skip: counts, one card per helper, who did what when, the company pages, the vault notes, every step. */
export function Behind({ run, bot }: { run: Run; bot?: Bot }) {
  const now = useNow()
  const running = run.status === 'running'
  const laneList = lanes(run.steps, run.bot, bot?.subagents.map((s) => s.name) ?? [], running)
  const docsStep = run.steps.find((s) => s.id === 'docs' && s.docs?.length)
  const pagesRead = docsStep?.docs?.filter((d) => !d.error).length ?? 0
  const marked = docsStep?.docs?.reduce((n, d) => n + (d.found ?? 0), 0) ?? 0
  return (
    <details className="act-log more">
      <summary>{running ? 'Behind the scenes' : 'How it got here'} <span className="num">{run.steps.length} step{run.steps.length === 1 ? '' : 's'}</span></summary>
      <div className="act-behind">
        <Tiles steps={run.steps} />
        {laneList.length > 0 && <Lanes list={laneList} now={now} />}
        {run.steps.length > 0 && <Timeline run={run} list={laneList} now={now} />}
        <BrainTrail steps={run.steps} running={running} />
        {docsStep && marked > 0 && (
          <details className="more">
            <summary>Company documents: {pagesRead} page{pagesRead === 1 ? '' : 's'}, {marked} lines marked</summary>
            <DocReader step={docsStep} live={false} />
          </details>
        )}
        <StepList steps={run.steps} follow={running} />
      </div>
    </details>
  )
}

// ── the live panel ───────────────────────────────────────────────────────────

export function Activity({ run, bot, avatar }: { run: Run; bot?: Bot; avatar?: string }) {
  const now = useNow()
  const still = useReducedMotion()
  const cur = current(run.steps)
  const kind: StepKind = cur?.kind ?? 'think'
  const running = run.status === 'running'
  const focus = running ? focusOf(run.steps, cur) : undefined
  const idle = running && run.lastAt ? Math.floor((now - run.lastAt) / 1000) : 0
  // the company's own pages (Research Analyst runs): they hold the stage from the first page read until the bot's first tool call
  const docsAt = run.steps.findIndex((s) => s.id === 'docs')
  const docsStep = docsAt >= 0 && run.steps[docsAt].docs?.length ? run.steps[docsAt] : undefined
  const reading = running && !!docsStep && !run.steps.slice(docsAt + 1).some((s) => s.kind !== 'think' && s.kind !== 'say')
  // once the run has ended the card says so and its clock stops (it used to keep "Writing the answer" and keep counting)
  const endedAt = run.lastAt ?? run.started
  const took = running ? (now - run.started) / 1000 : (run.duration ?? (endedAt - run.started) / 1000)
  const stopped = run.status === 'error' && (run.error ?? '').startsWith('You stopped')
  const title = running ? (cur ? inWords(cur) : 'Getting started') : run.status === 'done' ? 'Finished' : stopped ? 'Stopped' : 'Failed'
  const done = running ? lately(run.steps) : []
  return (
    <section className="act" aria-label="What the bot is doing right now" data-running={running || undefined}>
      <div className="act-stage">
        <span className="act-actor" data-act={running ? kind : undefined}>
          <Sprite id={run.bot} scale={3} avatar={avatar} idle={running} />
          {running && <Prop kind={kind} />}
        </span>
        <div className="act-now">
          {/* only the sentence is announced: the clock beside it changes every second */}
          <p className="act-title" role="status">{title}</p>
          <p className="act-meta mute">
            {running && cur?.sub && <>By its {prettySub(cur.sub)} helper. </>}
            {running ? <><span className="num">{fmtDuration(Math.max(0, took))}</span> so far</>
              : <>Took <span className="num">{fmtDuration(Math.max(0, took))}</span>, ended at <span className="num">{new Date(endedAt).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span></>}
          </p>
          {idle >= IDLE_AFTER && (
            <p className="act-idle">No new activity for <span className="num">{fmtDuration(idle)}</span>. A run that stays silent for 10 minutes is stopped on its own.</p>
          )}
          {running && (
            <button type="button" className="btn btn-quiet btn-sm act-stop" onClick={() => stopRun(run.key)} disabled={!run.runId || run.stopping}>
              <Square size={11} strokeWidth={2} fill="currentColor" aria-hidden="true" />{run.stopping ? 'Stopping…' : 'Stop'}
            </button>
          )}
        </div>
        {running && (focus ? <StepView key={focus.id} step={focus} still={still} /> : <Scene kind={kind} who={cur?.detail || 'a helper'} />)}
        {reading && docsStep && <DocReader step={docsStep} live />}
      </div>
      {running && <PhaseStrip list={phases(run.steps, run.status, (bot?.subagents.length ?? 0) > 0)} />}
      {done.length > 0 && <ul className="act-done" aria-label="Just finished">{done.map((w) => <li key={w}><Check size={13} strokeWidth={2.2} aria-hidden="true" />{w}</li>)}</ul>}
      <Behind run={run} bot={bot} />
    </section>
  )
}
