// Theo, the Lemma agent (D-202): its chat panel, on every screen; TheoButton.tsx opens it.
// One question = one run of the `lemma` bot on the Claude subscription, streamed like a Desk run; the answer draws with
// the Desk's AnswerView (tiles, price chart, ranges, cases, timeline, then the text). The chat lives as long as the
// window: the panel stays mounted under every screen, so switching screens keeps it.
import { ArrowUp, Maximize2, Minimize2, PenLine, Square, X } from 'lucide-react'
import { useEffect, useRef, useState, type KeyboardEvent, type PointerEvent } from 'react'
import { api, ApiError } from '../api'
import { usePresence } from '../components/ui'
import { StepList } from '../desk/Activity'
import { applyEvent, current, finishAll, inWords } from '../desk/live'
import { AnswerView } from '../desk/Report'
import { parseAnswer } from '../desk/answer'
import { useElapsed, type Run } from '../desk/runs'
import { Face, Sprite } from '../desk/Sprite'
import { setState, useStore } from '../lib/store'
import './theo.css'

const BOT = 'lemma'
const NAME = 'Theo'
const CONTEXT_TURNS = 3 // earlier answers sent with a new question, so "and gold?" makes sense
const CONTEXT_CHARS = 1200 // of each earlier answer's text (the chart block is left out)
const POS_KEY = 'lemma.theo.panelPos' // where Rassam dragged the panel (asked 2026-12-21: it covered the chart); none = docked at the right
type Pos = { x: number; y: number }
/** The lowest edge of the bar on top (the app's, or the chart's toolbar): the panel never goes above it. */
const underBar = () => (document.querySelector('.site, .cv-top')?.getBoundingClientRect().bottom ?? 0) + 4
function storedPos(): Pos | null {
  try { const p = JSON.parse(localStorage.getItem(POS_KEY) ?? 'null'); return p && Number.isFinite(p.x) && Number.isFinite(p.y) ? p : null } catch { return null }
}
const EXAMPLES = [
  'Will the US dollar strengthen or weaken over the next year?',
  'Where could gold trade in a year, and what drives it?',
  'What does the bond market say about a recession?',
]

function taskFor(turns: Run[], question: string): string {
  const past = turns.filter((t) => t.status === 'done' && t.result).slice(-CONTEXT_TURNS)
  if (!past.length) return question
  const lines = past.map((t) => `Q: ${t.task}\nA: ${parseAnswer(t.result ?? '').body.slice(0, CONTEXT_CHARS)}`)
  return `Earlier in this chat:\n${lines.join('\n\n')}\n\nNew question: ${question}`
}

function Working({ run }: { run: Run }) {
  const elapsed = useElapsed(run.started)
  const cur = current(run.steps)
  return (
    <div className="theo-working">
      <Face id={BOT} />
      <span>
        {/* only the sentence is announced: the clock changes every second */}
        <span className="theo-step" role="status">{run.stopping ? 'Stopping' : cur ? inWords(cur) : 'Getting started'}</span>
        <small className="num">{elapsed} so far</small>
      </span>
      {run.steps.length > 0 && <details className="more"><summary>Every step so far</summary><StepList steps={run.steps} follow /></details>}
    </div>
  )
}

export default function Theo() {
  const open = useStore((s) => s.theoOpen)
  const asked = useStore((s) => s.theoAsk)
  const view = useStore((s) => s.view)
  const close = () => { // the keyboard goes back to the button that opened it
    setState({ theoOpen: false })
    document.querySelector<HTMLElement>('[aria-controls="theo-panel"]')?.focus()
  }
  const [wide, setWide] = useState(false)
  const [turns, setTurns] = useState<Run[]>([])
  const [draft, setDraft] = useState('')
  const stage = usePresence(open, 180)
  const scroller = useRef<HTMLDivElement>(null)
  const input = useRef<HTMLTextAreaElement>(null)
  const panel = useRef<HTMLElement>(null)
  const [pos, setPos] = useState<Pos | null>(storedPos)
  const keep = (p: Pos): Pos => { // the whole panel stays on screen
    const el = panel.current, w = el?.offsetWidth ?? 560, h = el?.offsetHeight ?? 400
    return { x: Math.round(Math.min(Math.max(8, p.x), window.innerWidth - w - 8)), y: Math.round(Math.max(underBar(), Math.min(p.y, window.innerHeight - h - 8))) }
  }
  useEffect(() => { // a smaller window, or the wide panel, never leaves it half off screen; another screen may have a taller bar
    const fit = () => setPos((p) => (p ? keep(p) : p))
    fit()
    window.addEventListener('resize', fit)
    return () => window.removeEventListener('resize', fit)
  }, [wide, stage, view])

  function grab(e: PointerEvent<HTMLElement>) { // drag the panel by its header; the buttons still click
    if (e.button !== 0 || (e.target as HTMLElement).closest('button') || !panel.current) return
    const r = panel.current.getBoundingClientRect(), dx = e.clientX - r.left, dy = e.clientY - r.top
    const head = e.currentTarget
    head.setPointerCapture(e.pointerId)
    head.classList.add('is-dragging')
    let last: Pos | null = null
    const move = (ev: globalThis.PointerEvent) => { last = keep({ x: ev.clientX - dx, y: ev.clientY - dy }); setPos(last) }
    const up = () => {
      head.classList.remove('is-dragging')
      head.removeEventListener('pointermove', move)
      head.removeEventListener('pointerup', up)
      head.removeEventListener('pointercancel', up)
      if (last) localStorage.setItem(POS_KEY, JSON.stringify(last))
    }
    head.addEventListener('pointermove', move)
    head.addEventListener('pointerup', up)
    head.addEventListener('pointercancel', up)
  }
  function dock() { setPos(null); localStorage.removeItem(POS_KEY) }
  const busy = turns.some((t) => t.status === 'running')

  useEffect(() => { if (open) input.current?.focus() }, [open])
  useEffect(() => { // a new question, and the top of a landed answer (its verdict), scroll into view
    const el = scroller.current, last = el?.querySelector<HTMLElement>('.theo-turn:last-child')
    if (el && last) el.scrollTop += last.getBoundingClientRect().top - el.getBoundingClientRect().top - 8
  }, [turns.length, turns[turns.length - 1]?.status, stage])

  const patch = (key: number, f: (r: Run) => Partial<Run>) => setTurns((ts) => ts.map((t) => (t.key === key ? { ...t, ...f(t) } : t)))

  function ask(question: string) {
    const q = question.trim()
    if (!q || busy) return
    const run: Run = { key: Date.now(), bot: BOT, botName: NAME, task: q, started: Date.now(), status: 'running', steps: [] }
    const task = taskFor(turns, q)
    setTurns((ts) => [...ts, run])
    setDraft('')
    let ended = false
    const fail = (error: string, hint = '') => patch(run.key, (r) => ({ status: 'error', error, hint, steps: finishAll(r.steps, Date.now()) }))
    api.runBotStream(BOT, task, (ev) => {
      const now = Date.now()
      if (ev.type === 'start') patch(run.key, () => ({ runId: ev.run_id }))
      else if (ev.type === 'result') {
        ended = true
        if (ev.ok) patch(run.key, (r) => ({ status: 'done', result: ev.result, duration: ev.duration_s, steps: finishAll(r.steps, now) }))
        else fail(ev.result || `${NAME} finished without an answer.`)
      } else if (ev.type === 'error') {
        ended = true
        fail(ev.message, ev.status === 499 ? '' : 'Try again. If it repeats, check that `claude` is logged in (run `claude` once in Terminal).')
      } else patch(run.key, (r) => ({ steps: applyEvent(r.steps, ev, now) }))
    }).then(
      () => { if (!ended) fail(`The run ended before ${NAME} answered.`) },
      (e) => fail(e instanceof Error ? e.message : String(e), e instanceof ApiError && e.status === 0 ? 'Start the backend with `make api`.' : ''),
    )
  }

  useEffect(() => { // a question typed on another screen (the hub's box); while an answer is running it waits in the box here
    if (!asked) return
    setState({ theoAsk: null, theoOpen: true })
    if (busy) setDraft(asked)
    else ask(asked)
  }, [asked]) // eslint-disable-line react-hooks/exhaustive-deps

  function stop(run: Run) {
    if (!run.runId) return
    patch(run.key, () => ({ stopping: true }))
    api.stopBotRun(run.runId).catch(() => patch(run.key, () => ({ stopping: false })))
  }

  function onKey(e: KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) {
      e.preventDefault()
      ask(draft)
    }
  }

  const live = turns.find((t) => t.status === 'running')
  const fill = (q: string) => { setDraft(q); input.current?.focus() }

  return (
    <>
      {stage && (
        <section id="theo-panel" ref={panel} className={`theo-panel${wide ? ' is-wide' : ''}${pos ? ' is-floating' : ''}`} data-state={stage} inert={stage === 'leaving'} aria-label={`${NAME}, the Lemma agent`}
          style={pos ? { left: pos.x, top: pos.y, right: 'auto', bottom: 'auto' } : undefined}
          onKeyDown={(e) => { if (e.key === 'Escape') { e.stopPropagation(); close() } }}>
          <header className="theo-head" onPointerDown={grab} onDoubleClick={(e) => { if (!(e.target as HTMLElement).closest('button')) dock() }}
            title={pos ? 'Drag to move. Double-click to put it back at the right.' : 'Drag to move it anywhere.'}>
            <Face id={BOT} />
            <div>
              <h2>{NAME}</h2>
              <p className="mute">Answers from the app's own numbers and the web</p>
            </div>
            <div className="theo-tools">
              {turns.length > 0 && (
                <button type="button" className="tb-btn tb-icon" onClick={() => setTurns([])} disabled={busy} aria-label="New chat" title="New chat: clears this one">
                  <PenLine size={16} strokeWidth={1.6} aria-hidden="true" />
                </button>
              )}
              <button type="button" className="tb-btn tb-icon" onClick={() => setWide((w) => !w)} aria-label={wide ? 'Narrow panel' : 'Wide panel'} title={wide ? 'Narrower' : 'Wider'}>
                {wide ? <Minimize2 size={16} strokeWidth={1.6} aria-hidden="true" /> : <Maximize2 size={16} strokeWidth={1.6} aria-hidden="true" />}
              </button>
              <button type="button" className="tb-btn tb-icon" onClick={close} aria-label={`Close ${NAME}`} title="Close (Esc)">
                <X size={18} strokeWidth={1.6} aria-hidden="true" />
              </button>
            </div>
          </header>
          <p className="sr-only" role="status">{turns.at(-1)?.status === 'done' ? 'Theo has answered.' : ''}</p>
          <div className="theo-log" ref={scroller}>
            {turns.length === 0 && (
              <div className="theo-empty">
                <Sprite id={BOT} scale={3} />
                <h3>What do you want to know about the markets?</h3>
                <p>{NAME} checks the app's numbers first, then the news, and tells you what matters in plain words. Start from one of these, or write your own.</p>
                {EXAMPLES.map((q) => (
                  <button key={q} type="button" className="theo-example" onClick={() => fill(q)}>{q}</button>
                ))}
              </div>
            )}
            {turns.map((t) => (
              <article key={t.key} className="theo-turn">
                <p className="run-q selectable"><span className="sr-only">You asked: </span>{t.task}</p>
                {t.status === 'running' && <Working run={t} />}
                {t.status === 'error' && (
                  <p className="theo-error" role="alert">{t.error}{t.hint ? <small>{t.hint}</small> : null}</p>
                )}
                {t.status === 'done' && <AnswerView run={t} pack={false} />}
              </article>
            ))}
          </div>
          <form className="theo-ask" onSubmit={(e) => { e.preventDefault(); ask(draft) }}>
            <div className="ask-box">
              <textarea ref={input} value={draft} onChange={(e) => setDraft(e.target.value)} onKeyDown={onKey} rows={1}
                placeholder={turns.length ? 'Ask a follow-up' : `Ask ${NAME}`} aria-label={`Question for ${NAME}`} aria-describedby="theo-cost" maxLength={2000} />
              {live
                ? <button type="button" className="ask-send" onClick={() => stop(live)} disabled={!live.runId || live.stopping} aria-label="Stop" title="Stop"><Square size={13} strokeWidth={2} fill="currentColor" aria-hidden="true" /></button>
                : <button type="submit" className="ask-send" disabled={!draft.trim()} aria-label="Ask" title="Ask (Enter)"><ArrowUp size={18} strokeWidth={2} aria-hidden="true" /></button>}
            </div>
            <p id="theo-cost">Each question uses your Claude plan. Not financial advice.</p>
          </form>
        </section>
      )}
    </>
  )
}
