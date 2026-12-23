// The real content of the step a bot is on, beside the acting bot in the live panel: the note it reads (its lines, a
// highlight going down them), what it writes (line by line), a web search's query and results, a page it fetched, the
// matches of a vault search, the end of a command's output, and its thinking when the model sends the text. All of it
// comes from the run's own stream (core/claude_cli.py _output); while a call is still out, only what it asked for shows.
import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from 'react'
import { hostOf, type Step } from './live'

const TICK = 140 // ms between two revealed lines

/** How many rows show: one more every TICK until all `n` do; all at once for people who ask for reduced motion. */
function useReveal(n: number, still: boolean) {
  const [k, setK] = useState(0)
  useEffect(() => {
    if (still || k >= n) return
    const t = setTimeout(() => setK(k + 1), TICK)
    return () => clearTimeout(t)
  }, [k, n, still])
  return still ? n : Math.min(k, n)
}

/** A window on the rows that keeps the newest revealed one in view. `read`: every row shows, the one being read is
 * highlighted and the rest wait dimmed; `type`: rows appear one by one. */
function Rows({ rows, k, mode, mono }: { rows: ReactNode[]; k: number; mode: 'read' | 'type'; mono?: boolean }) {
  const box = useRef<HTMLDivElement>(null)
  const list = useRef<HTMLOListElement>(null)
  useLayoutEffect(() => {
    const b = box.current, l = list.current
    if (!b || !l) return
    const el = l.children[Math.max(0, k - 1)] as HTMLElement | undefined
    const max = Math.max(0, l.scrollHeight - b.clientHeight)
    l.style.transform = `translateY(${-(el ? Math.min(max, Math.max(0, el.offsetTop - b.clientHeight * 0.6)) : 0)}px)`
  }, [k, rows.length])
  return (
    <div ref={box} className="act-v-body">
      <ol ref={list} className={mono ? 'act-v-rows mono' : 'act-v-rows'} data-mode={mode}>
        {rows.map((r, i) => <li key={i} data-state={i < k - 1 ? 'past' : i === k - 1 ? 'cur' : 'next'}>{r}</li>)}
      </ol>
    </div>
  )
}

const noteName = (path: string) => path.split('/').pop()?.replace(/\.md$/, '') ?? path
const folderOf = (path: string) => path.split('/').slice(0, -1).join('/')

export function StepView({ step, still }: { step: Step; still: boolean }) {
  const { kind, out, target = '' } = step
  const lines = out?.lines ?? []
  const links = out?.links ?? []
  const n = kind === 'search' ? links.length : lines.length
  const k = useReveal(n, still)

  const head = kind === 'read' || kind === 'write' ? <><b>{noteName(target)}</b><span className="mute">{folderOf(target)}</span></>
    : kind === 'search' ? <span className="act-v-query">{target}{step.status === 'running' && <i className="act-cursor">_</i>}</span>
    : kind === 'crawl' ? <><b>{hostOf(target) || step.detail}</b><span className="mute">{target.startsWith('http') ? target : ''}</span></>
    : kind === 'scan' ? <span className="act-v-query mono">{target}</span>
    : kind === 'compute' ? <span className="mono act-v-cmd">$ {target || step.detail}</span>
    : null

  const thought = useRef<HTMLDivElement>(null)
  useLayoutEffect(() => { if (thought.current) thought.current.scrollTop = thought.current.scrollHeight }, [step.text])

  let body: ReactNode
  if (kind === 'think') {
    body = <div ref={thought} className="act-v-body act-v-think"><p>{step.text}</p></div>
  } else if (!n) {
    body = step.status === 'running'
      ? <div className="act-v-body" aria-hidden="true">{[86, 64, 92, 48].map((w, i) => <i key={i} className="act-v-skel" style={{ width: `${w}%` }} />)}</div>
      : <p className="act-v-none mute">{step.status === 'failed' ? 'The call failed; nothing came back.' : 'Nothing came back.'}</p>
  } else if (kind === 'search') {
    body = <Rows k={k} mode="type" rows={links.map((l) => <><b>{l.title}</b> <span className="mute">{hostOf(l.url)}</span></>)} />
  } else if (kind === 'read') {
    const start = out?.start ?? 1
    body = <Rows k={k} mode="read" rows={lines.map((t, i) => <><span className="act-v-num">{start + i}</span>{t || ' '}</>)} />
  } else {
    body = <Rows k={k} mode="type" mono={kind === 'compute' || kind === 'scan'} rows={lines.map((t) => t || ' ')} />
  }

  return (
    <div className="act-view" data-kind={kind} aria-label={`${step.label}: ${target || step.detail}`}>
      {head && <p className="act-v-head">{head}</p>}
      {body}
    </div>
  )
}
