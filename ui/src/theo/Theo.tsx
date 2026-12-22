// Theo, the Lemma agent (D-202): the round button at the bottom right of every screen and its chat panel.
// One question = one run of the `lemma` bot on the Claude subscription, streamed like a Desk run; the answer draws with
// the Desk's AnswerView (tiles, price chart, ranges, cases, timeline, then the text). The chat lives as long as the
// window: the panel stays mounted under every screen, so switching screens keeps it.
import { Maximize2, MessageCircle, Minimize2, RotateCcw, Square, X } from 'lucide-react'
import { useEffect, useRef, useState, type KeyboardEvent, type PointerEvent } from 'react'
import { api, ApiError } from '../api'
import { usePresence } from '../components/ui'
import { applyEvent, finishAll } from '../desk/live'
import { AnswerView } from '../desk/Report'
import { parseAnswer } from '../desk/answer'
import { useElapsed, type Run } from '../desk/runs'
import './theo.css'

const BOT = 'lemma'
const NAME = 'Theo'
const CONTEXT_TURNS = 3 // earlier answers sent with a new question, so "and gold?" makes sense
const CONTEXT_CHARS = 1200 // of each earlier answer's text (the chart block is left out)
const POS_KEY = 'lemma.theo.panelPos' // where Rassam dragged the panel (asked 2026-12-21: it covered the chart); none = bottom right
type Pos = { x: number; y: number }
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

function Working({ run, onStop }: { run: Run; onStop: () => void }) {
  const elapsed = useElapsed(run.started)
  const last = [...run.steps].reverse().find((s) => s.kind !== 'think') ?? run.steps[run.steps.length - 1]
  return (
    <div className="theo-working" role="status" aria-live="polite">
      <span className="theo-dot" aria-hidden="true" />
      <span className="theo-step">{last ? `${last.label}${last.detail ? ` · ${last.detail}` : ''}` : 'Starting'}</span>
      <span className="mute num">{elapsed}</span>
      <button type="button" className="btn btn-quiet btn-sm" onClick={onStop} disabled={!run.runId || run.stopping}>
        <Square size={12} strokeWidth={1.6} aria-hidden="true" />{run.stopping ? 'Stopping' : 'Stop'}
      </button>
    </div>
  )
}

export default function Theo() {
  const [open, setOpen] = useState(false)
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
    return { x: Math.round(Math.min(Math.max(8, p.x), window.innerWidth - w - 8)), y: Math.round(Math.min(Math.max(8, p.y), window.innerHeight - h - 8)) }
  }
  useEffect(() => { // a smaller window, or the wide panel, never leaves it half off screen
    const fit = () => setPos((p) => (p ? keep(p) : p))
    fit()
    window.addEventListener('resize', fit)
    return () => window.removeEventListener('resize', fit)
  }, [wide, stage])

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
  useEffect(() => { // a new question or a landed answer scrolls into view
    const el = scroller.current
    if (el) el.scrollTop = el.scrollHeight
  }, [turns.length, turns[turns.length - 1]?.status])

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

  return (
    <>
      <button type="button" className={`theo-fab${open ? ' is-open' : ''}`} onClick={() => setOpen((o) => !o)}
        aria-expanded={open} aria-controls="theo-panel" aria-label={open ? `Close ${NAME}` : `Ask ${NAME}, the Lemma agent`}>
        {open ? <X size={18} strokeWidth={1.6} aria-hidden="true" /> : <MessageCircle size={18} strokeWidth={1.6} aria-hidden="true" />}
        <span>{NAME}</span>
        {busy && !open && <span className="theo-dot" aria-hidden="true" />}
      </button>
      {stage && (
        <section id="theo-panel" ref={panel} className={`theo-panel${wide ? ' is-wide' : ''}`} data-state={stage} aria-label={`${NAME}, the Lemma agent`}
          style={pos ? { left: pos.x, top: pos.y, right: 'auto', bottom: 'auto' } : undefined}
          onKeyDown={(e) => { if (e.key === 'Escape') setOpen(false) }}>
          <header className="theo-head" onPointerDown={grab} onDoubleClick={(e) => { if (!(e.target as HTMLElement).closest('button')) dock() }}
            title="Drag to move. Double-click to put it back in the corner.">
            <div>
              <h2>{NAME}</h2>
              <p className="mute">Reads the app's data and the web. Runs on your Claude subscription. Not financial advice.</p>
            </div>
            <div className="theo-tools">
              {turns.length > 0 && (
                <button type="button" className="btn btn-quiet btn-sm" onClick={() => setTurns([])} disabled={busy} aria-label="New chat">
                  <RotateCcw size={14} strokeWidth={1.6} aria-hidden="true" />
                </button>
              )}
              <button type="button" className="btn btn-quiet btn-sm" onClick={() => setWide((w) => !w)} aria-label={wide ? 'Narrow panel' : 'Wide panel'}>
                {wide ? <Minimize2 size={14} strokeWidth={1.6} aria-hidden="true" /> : <Maximize2 size={14} strokeWidth={1.6} aria-hidden="true" />}
              </button>
              <button type="button" className="btn btn-quiet btn-sm" onClick={() => setOpen(false)} aria-label={`Close ${NAME}`}>
                <X size={14} strokeWidth={1.6} aria-hidden="true" />
              </button>
            </div>
          </header>
          <div className="theo-log" ref={scroller}>
            {turns.length === 0 && (
              <div className="theo-empty">
                <p>Ask anything about the markets. {NAME} checks the app's numbers first, then the news, and tells you what matters in plain words.</p>
                {EXAMPLES.map((q) => (
                  <button key={q} type="button" className="theo-example" onClick={() => ask(q)}>{q}</button>
                ))}
              </div>
            )}
            {turns.map((t) => (
              <article key={t.key} className="theo-turn">
                <p className="theo-q selectable">{t.task}</p>
                {t.status === 'running' && <Working run={t} onStop={() => stop(t)} />}
                {t.status === 'error' && (
                  <p className="theo-error" role="alert">{t.error}{t.hint ? ` ${t.hint}` : ''}</p>
                )}
                {t.status === 'done' && <div className="theo-a"><AnswerView run={t} pack={false} /></div>}
              </article>
            ))}
          </div>
          <form className="theo-ask" onSubmit={(e) => { e.preventDefault(); ask(draft) }}>
            <textarea ref={input} value={draft} onChange={(e) => setDraft(e.target.value)} onKeyDown={onKey} rows={2}
              placeholder={busy ? `${NAME} is working…` : 'Ask Theo…'} aria-label={`Question for ${NAME}`} maxLength={2000} />
            <button type="submit" className="btn btn-primary btn-sm" disabled={busy || !draft.trim()}>Ask</button>
          </form>
        </section>
      )}
    </>
  )
}
