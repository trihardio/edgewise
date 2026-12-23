// The live view of a bot run: one sentence in plain words for what it is doing right now (live.ts inWords), and under it a
// stage as wide as the panel: a moving picture of that work (Theatre.tsx: a spider on a web of the sites it found, a book,
// a brain, columns, handwriting, its helpers in orbit) with the real text of the step beside it (StepView.tsx). Then the
// stages of the run and the last things it finished. The counts, the helpers, the clock and every step are one fold below
// (Behind). The events come from the Claude CLI's own stream, so it shows what the bot really does. The bot acts its step
// out with a prop (Prop.tsx), and BrainTrail.tsx lights the vault notes the run goes through. Motion stops for people who
// ask the system for reduced motion.
import { Brain, Check, FileText, FolderSearch, Globe, ListChecks, PenLine, Search, Square, Terminal, Users, Wrench, X, type LucideIcon } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import type { Bot } from '../api'
import { catches, current, focusOf, inWords, lanes, lately, notesTouched, pageText, phases, plainRows, prettySub, tally, type Lane, type Phase, type Step, type StepKind } from './live'
import { fmtDuration, stopRun, useNow, type Run } from './runs'
import { BrainTrail } from './BrainTrail'
import { DocReader } from './DocReader'
import { Prop } from './Prop'
import { Sprite } from './Sprite'
import { StepView } from './StepView'
import { Theatre } from './Theatre'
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
              {s.detail && <span className="act-detail mono mute" title={s.target}>{s.detail}</span>}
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
  const own = cur?.kind === 'write' ? plainRows(cur).map((r) => r.text) : undefined
  const toWrite = own?.length ? own : [run.task.slice(0, 200), ...lately(run.steps, 8).reverse()] // the writing scene's words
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
        {done.length > 0 && <ul className="act-done" aria-label="Just finished">{done.map((w) => <li key={w}><Check size={13} strokeWidth={2.2} aria-hidden="true" /><span>{w}</span></li>)}</ul>}
      </div>
      {running && (
        <div className="act-theatre">
          <Theatre kind={kind} pane={!!focus} still={still} catches={catches(run.steps)}
            notes={notesTouched(run.steps).map((n) => n.path.split('/').pop()!.replace(/\.md$/, ''))}
            helpers={lanes(run.steps, run.bot, bot?.subagents.map((s) => s.name) ?? [])} words={toWrite} page={pageText(run.steps)} />
          {focus && <StepView key={focus.id} step={focus} still={still} />}
        </div>
      )}
      {reading && docsStep && <DocReader step={docsStep} live />}
      {running && <PhaseStrip list={phases(run.steps, run.status, (bot?.subagents.length ?? 0) > 0)} />}
      <Behind run={run} bot={bot} />
    </section>
  )
}
