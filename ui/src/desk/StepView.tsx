// The real content of the step a bot is on, beside the acting bot in the live panel: the note it reads (its lines, a
// highlight going down them), what it writes (line by line), a web search's query and results, a page it fetched, the
// matches of a vault search, the end of a command's output, and its thinking when the model sends the text. In plain
// words (live.ts plainRows); the exact commands are under Behind the scenes. All of it comes from the run's own stream (core/claude_cli.py _output); while a call is still out, only what it asked for shows.
import { useEffect, useLayoutEffect, useMemo, useRef, useState, type ReactNode } from 'react'
import { hostOf, inWords, plainHead, plainRows, plainText, type Step } from './live'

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

export function StepView({ step, still }: { step: Step; still: boolean }) {
  const { kind, out } = step
  const lines = useMemo(() => plainRows({ kind: step.kind, target: step.target, out: step.out }), [step.kind, step.target, step.out])
  const links = out?.links ?? []
  const n = kind === 'search' ? links.length : lines.length
  const k = useReveal(n, still)

  const { name, place } = plainHead(step)
  const head = !name ? null // the sentence above the picture already says it
    : kind === 'search' || kind === 'scan' ? <span className="act-v-query">{name}{step.status === 'running' && <i className="act-cursor">_</i>}</span>
    : <><b>{name}</b>{place && <span className="mute">{place}</span>}</>

  const thought = useRef<HTMLDivElement>(null)
  useLayoutEffect(() => { if (thought.current) thought.current.scrollTop = thought.current.scrollHeight }, [step.text])

  let body: ReactNode
  if (kind === 'think') {
    body = <div ref={thought} className="act-v-body act-v-think"><p>{plainText(step.text ?? '')}</p></div>
  } else if (!n) {
    body = step.status === 'running'
      ? <div className="act-v-body" aria-hidden="true">{[86, 64, 92, 48].map((w, i) => <i key={i} className="act-v-skel" style={{ width: `${w}%` }} />)}</div>
      : <p className="act-v-none mute">{step.status === 'failed' ? 'That did not work; nothing came back.' : out?.lines?.length ? 'Only figures and code came back, nothing to read here.' : 'Nothing came back.'}</p>
  } else if (kind === 'search') {
    body = <Rows k={k} mode="type" rows={links.map((l) => <><b>{l.title}</b> <span className="mute">{hostOf(l.url)}</span></>)} />
  } else if (kind === 'read') {
    body = <Rows k={k} mode="read" rows={lines.map((r) => r.text)} />
  } else {
    body = <Rows k={k} mode="type" rows={lines.map((r) => <>{r.text}{r.from && <span className="mute"> {r.from}</span>}</>)} />
  }

  return (
    <div className="act-view" data-kind={kind} aria-label={inWords(step)}>
      {head && <p className="act-v-head">{head}</p>}
      {body}
    </div>
  )
}
