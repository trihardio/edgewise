// Pip, the Lemma agent (D-202, called Theo until D-222): its chat panel, on every screen; TheoButton.tsx opens it.
// One question = one run of the `lemma` bot on the Claude subscription, streamed like a Desk run; the answer draws with
// the Desk's AnswerView (tiles, price chart, ranges, cases, timeline, then the text). The chat lives as long as the
// window: the panel stays mounted under every screen, so switching screens keeps it.
import { ArrowUp, Maximize2, Minimize2, PenLine, Square, X } from 'lucide-react'
import { useEffect, useRef, useState, type KeyboardEvent, type PointerEvent } from 'react'
import { api, ApiError } from '../api'
import { DeskMarkdown } from '../components/DeskMarkdown'
import { usePresence } from '../components/ui'
import { StepList } from '../desk/Activity'
import { applyEvent, current, finishAll, inWords, type LiveEvent } from '../desk/live'
import { AnswerView } from '../desk/Report'
import { parseAnswer } from '../desk/answer'
import { useElapsed, type Run } from '../desk/runs'
import { useVoice } from '../desk/useVoice'
import { Listening, MicButton, VoiceOffer } from '../desk/VoiceOffer'
import { Actor, Face } from '../desk/Sprite'
import { BOT_NAME } from '../lib/bot'
import { EDGES, fitBox, pullBox, type Box, type Room } from '../lib/box'
import { setState, useStore } from '../lib/store'
import { pointAt, startTour } from '../tour/go'
import { openMark, placeAsked, tourAsked, wayTo } from '../tour/places'
import './theo.css'

const BOT = 'lemma'
const NAME = BOT_NAME
const WIDE = 980
const CONTEXT_TURNS = 3 // earlier answers sent with a new question, so "and gold?" makes sense
const CONTEXT_CHARS = 1200 // of each earlier answer's text (the chart block is left out)
const POS_KEY = 'lemma.theo.panelPos' // where Rassam put the panel and how big (asked 2026-12-21 and 2026-12-22); none = docked at the right
const CHAT_KEY = 'lemma.theo.chat' // this window's chat, so a reload keeps it; a question still being answered is followed again
function storedChat(): Run[] {
  try {
    const turns = JSON.parse(sessionStorage.getItem(CHAT_KEY) ?? '[]') as Run[]
    return turns.map((t) => (t.status === 'running' && !t.live ? { ...t, status: 'error', error: 'The page was reloaded before this question was sent. Ask it again.' } : t))
  } catch { return [] }
}
const room = (): Room => ({ // the bar on top is the app's, or the chart's toolbar: the panel never goes above it
  w: window.innerWidth, h: window.innerHeight, top: (document.querySelector('.site, .cv-top')?.getBoundingClientRect().bottom ?? 0) + 4,
})
function storedBox(): Box | null { // an older version kept only x and y
  try {
    const p = JSON.parse(localStorage.getItem(POS_KEY) ?? 'null')
    return p && Number.isFinite(p.x) && Number.isFinite(p.y) ? { x: p.x, y: p.y, w: Number(p.w) || 520, h: Number(p.h) || 680 } : null
  } catch { return null }
}
const EXAMPLES = [
  'Show me around',
  'Where is the world week?',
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

/** The answer, and a button for the place in the app it names. */
function Answer({ run }: { run: Run }) {
  const { text, place } = openMark(run.result ?? '')
  return (
    <>
      {place ? <DeskMarkdown source={text} /> : <AnswerView run={run} pack={false} />}
      {place && <button type="button" className="btn btn-quiet btn-sm theo-open" onClick={() => pointAt(place)}>Show me {place.name}</button>}
    </>
  )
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
  const [turns, setTurns] = useState<Run[]>(storedChat)
  const [draft, setDraft] = useState('')
  const stage = usePresence(open, 180)
  const scroller = useRef<HTMLDivElement>(null)
  const input = useRef<HTMLTextAreaElement>(null)
  const panel = useRef<HTMLElement>(null)
  const [box, setBox] = useState<Box | null>(storedBox) // null = docked
  const [before, setBefore] = useState<{ box: Box | null } | null>(null) // set while wide: what Narrower goes back to
  const resumed = useRef(false)
  const [, redraw] = useState(0)
  useEffect(() => { // the box is fitted to the window as it is drawn, so a bigger window gives back the size he chose
    const again = () => redraw((n) => n + 1)
    again() // another screen may have a taller bar on top
    window.addEventListener('resize', again)
    return () => window.removeEventListener('resize', again)
  }, [view])
  const shown = box ? fitBox(box, room()) : null

  /** Follow the pointer from a press on the header (move) or on an edge (resize). The panel is styled directly while it
   *  moves, so a long chat is not drawn again at every step. */
  function follow(e: PointerEvent<HTMLElement>, step: (start: Box, dx: number, dy: number) => Box, resize: boolean) {
    const el = panel.current
    if (e.button !== 0 || !el) return
    const r = el.getBoundingClientRect(), grip = e.currentTarget
    const start: Box = { x: r.left, y: r.top, w: r.width, h: box || resize ? r.height : Math.min(680, r.height) } // off the dock: shorter, so there is room to move it
    let last: Box | null = null
    const move = (ev: globalThis.PointerEvent) => {
      last = step(start, ev.clientX - e.clientX, ev.clientY - e.clientY)
      Object.assign(el.style, { left: `${last.x}px`, top: `${last.y}px`, right: 'auto', width: `${last.w}px`, height: `${last.h}px` })
    }
    const up = () => {
      el.classList.remove('is-moving')
      grip.removeEventListener('pointermove', move)
      grip.removeEventListener('pointerup', up)
      grip.removeEventListener('pointercancel', up)
      if (!last) return
      setBox(last)
      if (resize) setBefore(null) // his own size now, no longer the wide one
      if (resize || !before) localStorage.setItem(POS_KEY, JSON.stringify(last))
    }
    grip.setPointerCapture(e.pointerId)
    el.classList.add('is-moving')
    grip.addEventListener('pointermove', move)
    grip.addEventListener('pointerup', up)
    grip.addEventListener('pointercancel', up)
  }
  function grab(e: PointerEvent<HTMLElement>) { // the buttons in the header still click
    if (!(e.target as HTMLElement).closest('button')) follow(e, (b, dx, dy) => fitBox({ ...b, x: b.x + dx, y: b.y + dy }, room()), false)
  }
  function toggleWide() {
    if (before) { setBox(before.box); setBefore(null); return }
    setBefore({ box })
    if (shown) setBox(fitBox({ ...shown, x: shown.x + shown.w - WIDE, w: WIDE }, room())) // grows to the left, like the docked one
  }
  function dock() { setBox(null); setBefore(null); localStorage.removeItem(POS_KEY) }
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
    // where something is, or the walkthrough: answered here at once, without a run on the Claude plan, by going there
    const place = placeAsked(q), tour = !place && tourAsked(q)
    if (place || tour) {
      const now = Date.now()
      setTurns((ts) => [...ts, { key: now, bot: BOT, botName: NAME, task: q, started: now, status: 'done', steps: [], duration: 0,
        result: place ? `**${place.name}** is open now. Next time: ${wayTo(place)}\n\n[open:${place.id}]` : 'Here is the walkthrough. Ask for it again any time with "Show me around".\n\n[open:today]' }])
      setDraft('')
      if (place) pointAt(place); else startTour()
      return
    }
    const run: Run = { key: Date.now(), bot: BOT, botName: NAME, task: q, started: Date.now(), status: 'running', steps: [] }
    const task = taskFor(turns, q)
    setTurns((ts) => [...ts, run])
    setDraft('')
    track(run.key, (on) => api.runBotStream(BOT, task, on))
  }

  function track(key: number, stream: (on: (ev: LiveEvent) => void) => Promise<void>) {
    let ended = false
    const fail = (error: string, hint = '') => patch(key, (r) => ({ status: 'error', error, hint, steps: finishAll(r.steps, Date.now()) }))
    stream((ev) => {
      const now = ev.t ?? Date.now()
      if (ev.type === 'live') patch(key, () => ({ live: ev.key }))
      else if (ev.type === 'start') patch(key, () => ({ runId: ev.run_id }))
      else if (ev.type === 'result') {
        ended = true
        if (ev.ok) patch(key, (r) => ({ status: 'done', result: ev.result, duration: ev.duration_s, steps: finishAll(r.steps, now) }))
        else fail(ev.result || `${NAME} finished without an answer.`)
      } else if (ev.type === 'error') {
        ended = true
        fail(ev.message, ev.status === 499 ? '' : 'Try again. If it repeats, check that `claude` is logged in (run `claude` once in Terminal).')
      } else patch(key, (r) => ({ steps: applyEvent(r.steps, ev, now) }))
    }).then(
      () => { if (!ended) fail(`The run ended before ${NAME} answered.`) },
      (e) => fail(e instanceof Error ? e.message : String(e), e instanceof ApiError && e.status === 0 ? 'Start the backend with `make api`.' : ''),
    )
  }

  useEffect(() => { // after a reload: go on with the question that was being answered
    if (resumed.current) return
    resumed.current = true
    for (const t of turns) if (t.status === 'running' && t.live) track(t.key, (on) => api.followRun(t.live!, on))
  }, []) // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    try { sessionStorage.setItem(CHAT_KEY, JSON.stringify(turns.slice(-20).map((t) => ({ ...t, steps: [], stopping: undefined })))) } catch { /* full or blocked: the chat lives until the next reload */ }
  }, [turns])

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

  const voice = useVoice((text, now) => {
    const all = [draft.trim(), text].filter(Boolean).join(' ')
    if (now && !busy) return ask(all)
    fill(all)
  })
  const listening = voice.stage === 'listening', reading = voice.stage === 'reading'
  useEffect(() => { if (!open) voice.cancel() }, [open]) // eslint-disable-line react-hooks/exhaustive-deps -- a closed panel never listens
  const submit = () => { if (listening) void voice.finish(true); else if (!reading) ask(draft) }

  function onKey(e: KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) {
      e.preventDefault()
      submit()
    }
  }

  const live = turns.find((t) => t.status === 'running')
  const fill = (q: string) => { setDraft(q); input.current?.focus() }

  return (
    <>
      {stage && (
        <section id="theo-panel" ref={panel} className={`theo-panel${before ? ' is-wide' : ''}`} data-state={stage} inert={stage === 'leaving'} aria-label={`${NAME}, the Lemma agent`}
          style={shown ? { left: shown.x, top: shown.y, right: 'auto', width: shown.w, height: shown.h } : undefined}
          onKeyDown={(e) => { if (e.key === 'Escape') { e.stopPropagation(); close() } }}>
          {EDGES.map((edge) => <i key={edge} className={`theo-edge is-${edge}`} aria-hidden="true" onPointerDown={(e) => follow(e, (b, dx, dy) => pullBox(b, edge, dx, dy, room()), true)} />)}
          <header className="theo-head" onPointerDown={grab} onDoubleClick={(e) => { if (!(e.target as HTMLElement).closest('button')) dock() }}
            title={box ? 'Drag to move, pull any edge to resize. Double-click to put it back at the right.' : 'Drag to move it anywhere, pull any edge to resize it.'}>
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
              <button type="button" className="tb-btn tb-icon" onClick={toggleWide} aria-label={before ? 'Narrow panel' : 'Wide panel'} title={before ? 'Back to the size it had' : 'Wider'}>
                {before ? <Minimize2 size={16} strokeWidth={1.6} aria-hidden="true" /> : <Maximize2 size={16} strokeWidth={1.6} aria-hidden="true" />}
              </button>
              <button type="button" className="tb-btn tb-icon" onClick={close} aria-label={`Close ${NAME}`} title="Close (Esc)">
                <X size={18} strokeWidth={1.6} aria-hidden="true" />
              </button>
            </div>
          </header>
          <p className="sr-only" role="status">{turns.at(-1)?.status === 'done' ? `${NAME} has answered.` : ''}</p>
          <div className="theo-log" ref={scroller}>
            {turns.length === 0 && (
              <div className="theo-empty">
                <Actor id={BOT} move="hold" size={132} />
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
                {t.status === 'done' && <Answer run={t} />}
              </article>
            ))}
          </div>
          <form className="theo-ask" onSubmit={(e) => { e.preventDefault(); submit() }} onKeyDown={(e) => { if (e.key === 'Escape' && listening) { e.stopPropagation(); voice.cancel() } }}>
            <div className="ask-box">
              <textarea ref={input} {...voice.box(draft)} onChange={(e) => setDraft(e.target.value)} onKeyDown={onKey} rows={1}
                placeholder={turns.length ? 'Ask a follow-up' : `Ask ${NAME}`} aria-label={`Question for ${NAME}`} aria-describedby="theo-cost" maxLength={2000} />
              <MicButton voice={voice} />
              {live
                ? <button type="button" className="ask-send" onClick={() => stop(live)} disabled={!live.runId || live.stopping} aria-label="Stop" title="Stop"><Square size={13} strokeWidth={2} fill="currentColor" aria-hidden="true" /></button>
                : <button type="submit" className="ask-send" disabled={reading || (!listening && !draft.trim())} aria-label="Ask" title="Ask (Enter)"><ArrowUp size={18} strokeWidth={2} aria-hidden="true" /></button>}
            </div>
            <p id="theo-cost">
              {listening ? <Listening voice={voice}>{busy ? 'Press the mic when you are done.' : 'Press the mic to check the words, or the arrow to ask.'}</Listening>
                : reading ? <span role="status">Writing down what you said.</span>
                : voice.stage === 'offer' ? <VoiceOffer voice={voice} />
                : voice.problem ? <span role="alert">{voice.problem}</span>
                : 'Each question uses your Claude plan. Not financial advice.'}
            </p>
          </form>
        </section>
      )}
    </>
  )
}
