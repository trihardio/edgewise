// Asking on the Desk: the first page (questions to start from, whoever answers), a bot's own page (its job, what you get
// back, its example questions) and the box under both. A question only ever fills the box; the button sends it.
import { ArrowUp, Mic, Square } from 'lucide-react'
import { useEffect, useRef, type FormEvent, type ReactNode } from 'react'
import type { Bot, Meta } from '../api'
import { SymbolInput } from '../components/SymbolInput'
import { Segmented } from '../components/ui'
import { askLabel, asksFor, START, type Ask } from './asks'
import { stopRun, type Run } from './runs'
import { Face, Sprite } from './Sprite'
import { useVoice } from './useVoice'

const FRAMES = ['15m', '1h', '4h', '1d', '1w']
export const framesOf = (meta: Meta) => FRAMES.filter((f) => meta.timeframes.includes(f))
export interface Target { symbol: string; tf: string }
type OnAsk = (bot: string, ask: Ask) => void

/** What the example questions are about. It changes the examples only: your own words are sent as you typed them. */
function About({ meta, target, onTarget }: { meta: Meta; target: Target; onTarget: (t: Target) => void }) {
  return (
    <div className="ak-about">
      <label htmlFor="ak-symbol">Examples about</label>
      <SymbolInput id="ak-symbol" meta={meta} value={target.symbol} onChange={(symbol) => onTarget({ ...target, symbol })} />
      <span>on the chart of</span>
      <Segmented options={framesOf(meta)} value={target.tf} label="Timeframe" show={(f) => ({ '15m': '15 min', '1h': '1 hour', '4h': '4 hours', '1d': '1 day', '1w': '1 week' })[f] ?? f} onChange={(tf) => onTarget({ ...target, tf })} />
    </div>
  )
}

function Question({ bot, ask, symbol, avatar, by, onAsk }: { bot: string; ask: Ask; symbol: string; avatar?: string; by?: string; onAsk: OnAsk }) {
  return (
    <button type="button" className="ak-q" onClick={() => onAsk(bot, ask)}>
      {by && <Face id={bot} avatar={avatar} />}
      <span><b>{askLabel(ask, symbol)}</b>{by && <small>{by}</small>}</span>
    </button>
  )
}

/** The first page: what do you want to know? */
export function StartPage({ bots, avatars, meta, target, onTarget, onAsk }: {
  bots: Bot[]; avatars: Record<string, string>; meta: Meta; target: Target; onTarget: (t: Target) => void; onAsk: OnAsk
}) {
  return (
    <div className="ak-start">
      <h2>What do you want to know?</h2>
      <p className="ak-lead">Type it below in your own words, or start from one of these. A question goes into the box first, so you can change it before you send it.</p>
      <About meta={meta} target={target} onTarget={onTarget} />
      <div className="ak-groups">
        {START.map((g) => {
          const rows = g.asks.flatMap(({ bot, ask }) => { const b = bots.find((x) => x.id === bot), a = asksFor(bot).asks[ask]; return b && a ? [{ b, a }] : [] })
          return rows.length > 0 && (
            <section key={g.title}>
              <h3>{g.title}</h3>
              {rows.map(({ b, a }) => <Question key={b.id + a.label} bot={b.id} ask={a} symbol={target.symbol} avatar={avatars[b.id]} by={b.name} onAsk={onAsk} />)}
            </section>
          )
        })}
      </div>
    </div>
  )
}

/** One bot's page: its job, when to ask, what comes back, its examples, and who works for it. */
export function BotPage({ bot, avatar, meta, target, onTarget, onAsk }: {
  bot: Bot; avatar?: string; meta: Meta; target: Target; onTarget: (t: Target) => void; onAsk: OnAsk
}) {
  const set = asksFor(bot.id)
  return (
    <div className="ak-bot">
      <div className="ak-who">
        <span className="ak-body"><Sprite id={bot.id} scale={4} avatar={avatar} /></span>
        <div>
          <h2>{bot.name}</h2>
          <p className="ak-lead">{set.what ?? bot.role}</p>
          <dl>
            {set.when && <><dt>Ask when</dt><dd>{set.when}</dd></>}
            {set.back && <><dt>You get back</dt><dd>{set.back}</dd></>}
            <dt>It takes</dt><dd>{set.took ? `${set.took.charAt(0).toUpperCase()}${set.took.slice(1)}.` : 'Several minutes, usually. There are no past runs to time it from.'}</dd>
          </dl>
        </div>
      </div>
      <section className="ak-try">
        <h3>Questions to start from</h3>
        {set.target && <About meta={meta} target={target} onTarget={onTarget} />}
        <div className="ak-rows">{set.asks.map((a) => <Question key={a.label} bot={bot.id} ask={a} symbol={target.symbol} onAsk={onAsk} />)}</div>
      </section>
      <details className="more ak-team">
        <summary>{bot.subagents.length ? `How it works, and its ${bot.subagents.length} helper${bot.subagents.length === 1 ? '' : 's'}` : 'How it works'}</summary>
        <div className="more-body wide">
          <p>{bot.role}</p>
          {bot.subagents.length
            ? <dl>{bot.subagents.map((s) => <div key={s.name}><dt>{s.name.replace(/[-.]/g, ' ')}</dt><dd>{s.description}</dd></div>)}</dl>
            : <p>It works alone, with no helpers.</p>}
        </div>
      </details>
    </div>
  )
}

/** The first press of the mic: the download it needs, and how far that is. */
function VoiceOffer({ voice: { status, download, press } }: { voice: ReturnType<typeof useVoice> }) {
  if (!status) return null
  const mb = (n: number) => Math.round(n / 1e6)
  if (status.ready) return <span role="status">Ready. <button type="button" className="ak-link" onClick={press}>Close this</button> and press the mic to talk.</span>
  if (status.running) return <span role="status">{status.bytes < status.size ? `Getting the voice model: ${mb(status.bytes)} of ${mb(status.size)} MB.` : 'Preparing it, up to a minute.'} You can keep typing.</span>
  return (
    <span>{status.error ?? `Talking needs one download of ${mb(status.size)} MB. After that it works offline, and what you say stays on this computer.`}{' '}
      <button type="button" className="ak-link" onClick={download}>{status.error ? 'Try again' : 'Download'}</button></span>
  )
}

/** The box: who answers, the question, and what sending it costs. `focusKey` puts the cursor at the end when it changes. */
export function Composer({ bot, avatar, value, onChange, onSend, running, focusKey, extra }: {
  bot: Bot; avatar?: string; value: string; onChange: (t: string) => void; onSend: (text?: string) => void; running: Run | undefined; focusKey: number; extra?: ReactNode
}) {
  const box = useRef<HTMLTextAreaElement>(null)
  useEffect(() => {
    const el = box.current
    if (!el || !focusKey) return
    el.focus()
    const gap = el.value.match(/_{3,}/) // an example with a blank to fill in: select the first one, so typing replaces it
    if (gap) return el.setSelectionRange(gap.index!, gap.index! + gap[0].length)
    el.setSelectionRange(el.value.length, el.value.length)
    el.scrollTop = el.scrollHeight
  }, [focusKey])
  const spokenTo = useRef(bot.id)
  const voice = useVoice((text, now) => {
    const all = [box.current?.value.trim(), text].filter(Boolean).join(' ')
    if (now && !running && spokenTo.current === bot.id) return onSend(all) // another bot was opened meanwhile: leave it in the box
    onChange(all)
    box.current?.focus()
  })
  const listening = voice.stage === 'listening', reading = voice.stage === 'reading'
  const submit = () => {
    if (!listening) { if (!reading) onSend(); return }
    spokenTo.current = bot.id
    void voice.finish(true)
  }
  const send = (e: FormEvent) => { e.preventDefault(); submit() }
  const took = asksFor(bot.id).took
  return (
    <form className="ak-ask" onSubmit={send} onKeyDown={(e) => { if (e.key === 'Escape' && listening) { e.stopPropagation(); voice.cancel() } }}>
      {extra}
      <div className="ask-box">
        <Face id={bot.id} avatar={avatar} />
        <textarea ref={box} rows={1} value={value} aria-label={`Your question for ${bot.name}`} aria-describedby="ak-cost" placeholder={`Ask ${bot.name}`}
          onChange={(e) => onChange(e.target.value)}
          onKeyDown={(e) => { if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { e.preventDefault(); submit() } }} />
        {voice.status?.supported && (
          <button type="button" ref={voice.button} className={`ask-mic${listening ? ' is-on' : ''}`} onClick={voice.press} aria-disabled={reading || voice.stage === 'opening'}
            aria-pressed={listening} aria-label={listening ? 'Stop and put the words in the box' : 'Talk instead of typing'} title={listening ? 'Stop (Esc throws it away)' : 'Talk'}><Mic size={18} strokeWidth={2} aria-hidden="true" /></button>
        )}
        {running
          ? <button type="button" className="ask-send" onClick={() => stopRun(running.key)} disabled={!running.runId || running.stopping} aria-label={`Stop ${running.botName}`} title={`Stop ${running.botName}`}><Square size={13} strokeWidth={2} fill="currentColor" aria-hidden="true" /></button>
          : <button type="submit" className="ask-send" disabled={reading || (!listening && !value.trim())} aria-label={`Send to ${bot.name}`} title="Send (⌘ Enter)"><ArrowUp size={18} strokeWidth={2} aria-hidden="true" /></button>}
      </div>
      <p className="ak-cost" id="ak-cost">
        {listening ? <span><span role="status">Listening.</span> <span className="num">{Math.floor(voice.seconds / 60)}:{String(voice.seconds % 60).padStart(2, '0')}</span> {running ? 'Press the mic when you are done.' : 'Press the mic to check the words first, or send to ask right away.'}</span>
          : reading ? <span role="status">Writing down what you said.</span>
          : voice.stage === 'offer' ? <VoiceOffer voice={voice} />
          : voice.problem ? <span role="alert">{voice.problem}</span>
          : running ? `${running.botName} is working. One question at a time: yours can wait in the box.`
          : /_{3,}/.test(value) ? 'Fill in the blanks first, so it does not have to ask or guess.'
          : <>{bot.name} answers. Sending uses your Claude plan{took ? '' : ' and can take several minutes'}.{took && <> It took {took}.</>}</>}
        <span><kbd>⌘</kbd> <kbd>Enter</kbd> sends</span>
      </p>
    </form>
  )
}
