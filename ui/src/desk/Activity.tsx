// The live view of a bot run: an animated stage for what it is doing right now (a spider crawling a web for a page it
// reads, a magnifier sweeping results for a search, a beam scanning a note, bars growing for a computation, a letter sent
// to a teammate...), and under it every step as it happens. The events come from the Claude CLI's own stream, so it shows
// what the bot really does. Motion stops for people who ask the system for reduced motion.
import { Brain, Check, FileText, FolderSearch, Globe, ListChecks, PenLine, Search, Terminal, Users, Wrench, X, type LucideIcon } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import type { Bot } from '../api'
import { current, prettySub, type Step, type StepKind } from './live'
import { fmtDuration, useElapsed, type Run } from './runs'
import { Sprite } from './Sprite'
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
              {s.status === 'running' ? <i className="act-spin" role="status" aria-label="in progress" />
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

// ── the live panel ───────────────────────────────────────────────────────────

export function Activity({ run, bot, avatar }: { run: Run; bot?: Bot; avatar?: string }) {
  const elapsed = useElapsed(run.started)
  const cur = current(run.steps)
  const kind: StepKind = cur?.kind ?? 'think'
  const sub = cur?.sub
  const team = bot?.subagents.map((s) => s.name) ?? []
  return (
    <section className="act" aria-label="What the bot is doing right now">
      <div className="act-stage">
        <div className="act-bot">
          <Sprite id={run.bot} scale={3} avatar={avatar} />
          <span className="act-who">{run.botName}</span>
        </div>
        <Scene kind={kind} who={cur?.detail || 'a teammate'} />
        <div className="act-now" aria-live="polite">
          <p className="act-title">
            {sub && <em className="act-sub">{prettySub(sub)}</em>}
            {cur ? cur.label : 'Getting started'}
          </p>
          {cur?.detail && kind !== 'delegate' && <p className="act-where mono mute">{cur.detail}</p>}
          <p className="act-meta mute"><span className="num">{elapsed}</span> · {run.steps.length} step{run.steps.length === 1 ? '' : 's'}{team.length > 0 && !run.steps.length ? ` · team: ${team.map(prettySub).join(', ')}` : ''}</p>
        </div>
      </div>
      <StepList steps={run.steps} follow />
    </section>
  )
}
