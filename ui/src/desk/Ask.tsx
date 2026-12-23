// Asking on the Desk: the box, the first page (questions to start from, whoever answers), a bot's own page (its job, its
// questions, how it works) and the symbol the examples are about. A question only ever fills the box; the button sends it.
import { ArrowLeft, ArrowUp, Mic, Square } from 'lucide-react'
import { useEffect, useRef, type FormEvent, type ReactNode } from 'react'
import type { Bot, Meta } from '../api'
import { SymbolInput } from '../components/SymbolInput'
import { Panel, Segmented } from '../components/ui'
import type { Level } from './answer'
import { askLabel, asksFor, START, type Ask } from './asks'
import { HelperList, Track, TrackKey } from './Flows'
import { LevelsChart } from './ReportVisuals'
import { stopRun, type Run } from './runs'
import { Face } from './Sprite'
import { useVoice } from './useVoice'
import { VoiceOffer } from './VoiceOffer'

const FRAMES = ['15m', '1h', '4h', '1d', '1w']
export const framesOf = (meta: Meta) => FRAMES.filter((f) => meta.timeframes.includes(f))
export interface Target { symbol: string; tf: string }
type OnAsk = (bot: string, ask: Ask) => void

const NO_LEVELS: Level[] = [] // one array for good: a new one each render would rebuild the chart

/** What the example questions are about, with its chart. It changes the examples only: your own words are sent as you typed them. */
export function About({ meta, target, onTarget }: { meta: Meta; target: Target; onTarget: (t: Target) => void }) {
  return (
    <Panel title="What the questions are about" className="ab" plain="Pick a stock or coin and the questions are written about it. What you type yourself is sent as you typed it.">
      <div className="ab-pick">
        <label className="sr-only" htmlFor="ak-symbol">Stock or coin</label>
        <SymbolInput id="ak-symbol" meta={meta} value={target.symbol} onChange={(symbol) => onTarget({ ...target, symbol })} />
        <Segmented options={framesOf(meta)} value={target.tf} label="Timeframe" show={(f) => ({ '15m': '15 min', '1h': '1 hour', '4h': '4 hours', '1d': '1 day', '1w': '1 week' })[f] ?? f} onChange={(tf) => onTarget({ ...target, tf })} />
      </div>
      <LevelsChart symbol={target.symbol} tf={target.tf} levels={NO_LEVELS} />
    </Panel>
  )
}

function Question({ bot, ask, symbol, by, onAsk }: { bot: string; ask: Ask; symbol: string; by?: string; onAsk: OnAsk }) {
  return (
    <button type="button" className="ak-q" onClick={() => onAsk(bot, ask)}>
      <b>{askLabel(ask, symbol)}</b>{by && <small>{by}</small>}
    </button>
  )
}

/** The first page: questions by what you are trying to do. */
export function StartPage({ bots, target, onAsk }: { bots: Bot[]; target: Target; onAsk: OnAsk }) {
  return (
    <div className="bd">
      {START.map((g) => {
        const rows = g.asks.flatMap(({ bot, ask }) => { const b = bots.find((x) => x.id === bot), a = asksFor(bot).asks[ask]; return b && a ? [{ b, a }] : [] })
        return rows.length > 0 && (
          <Panel key={g.title} title={g.title}>
            {rows.map(({ b, a }) => <Question key={b.id + a.label} bot={b.id} ask={a} symbol={target.symbol} by={b.name} onAsk={onAsk} />)}
          </Panel>
        )
      })}
    </div>
  )
}

/** One bot's page: its job, when to ask, what comes back, its questions, then its steps and who works for it. */
export function BotPage({ bot, bots, target, onAsk, onBack }: { bot: Bot; bots: Bot[]; target: Target; onAsk: OnAsk; onBack: () => void }) {
  const set = asksFor(bot.id)
  return (
    <div className="bp">
      <Panel title={bot.name} note={<button type="button" className="desk-link" onClick={onBack}><ArrowLeft size={13} strokeWidth={1.8} aria-hidden="true" />All questions</button>}>
        <p className="bp-lead">{set.what ?? bot.role}</p>
        <dl className="bp-facts">
          {set.when && <><dt>Ask when</dt><dd>{set.when}</dd></>}
          {set.back && <><dt>You get back</dt><dd>{set.back}</dd></>}
          <dt>It takes</dt><dd>{set.took ? `${set.took.charAt(0).toUpperCase()}${set.took.slice(1)}.` : 'Several minutes, usually. There are no past runs to time it from.'}</dd>
        </dl>
      </Panel>
      <Panel title="Questions to start from">
        {set.asks.map((a) => <Question key={a.label} bot={bot.id} ask={a} symbol={target.symbol} onAsk={onAsk} />)}
      </Panel>
      <Panel title="How it works" className="bp-how" note={bot.steps.length > 0 && <TrackKey />}>
        <p className="bp-role">{bot.role}</p>
        {bot.steps.length > 0 && <Track steps={bot.steps} bots={bots} own={bot} />}
        {bot.subagents.length > 0
          ? <><h3>Its {bot.subagents.length === 1 ? 'helper' : `${bot.subagents.length} helpers`}</h3><HelperList bot={bot} /></>
          : <p className="bp-role">It works alone, with no helpers.</p>}
      </Panel>
    </div>
  )
}

/** The box: who answers, the question, and what sending it costs. `focusKey` puts the cursor at the end when it changes. */
export function Composer({ title, tight, bot, avatar, value, onChange, onSend, running, focusKey, extra }: {
  title: string; tight: boolean; bot: Bot; avatar?: string; value: string; onChange: (t: string) => void; onSend: (text?: string) => void; running: Run | undefined; focusKey: number; extra?: ReactNode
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
    <form className="panel ak-ask" data-tight={tight || undefined} onSubmit={send} onKeyDown={(e) => { if (e.key === 'Escape' && listening) { e.stopPropagation(); voice.cancel() } }}>
      <h2 className="panel-head">{title}<small>A question you pick lands in the box first, so you can change it.</small></h2>
      <div className="ask-box">
        <Face id={bot.id} avatar={avatar} />
        <textarea ref={box} rows={1} value={value} aria-label={`Your question for ${bot.name}`} aria-describedby="ak-cost" placeholder="Type your question"
          onChange={(e) => onChange(e.target.value)}
          onKeyDown={(e) => { if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { e.preventDefault(); submit() } }} />
        {voice.status?.supported && (
          <button type="button" ref={voice.button} className={`ask-mic${listening ? ' is-on' : ''}`} onClick={voice.press} aria-disabled={reading || voice.stage === 'opening'}
            aria-pressed={listening} aria-label={listening ? 'Stop and put the words in the box' : 'Talk instead of typing'} title={listening ? 'Stop (Esc throws it away)' : 'Talk'}><Mic size={18} strokeWidth={2} aria-hidden="true" /></button>
        )}
        {running
          ? <button type="button" className="btn btn-primary ak-send" onClick={() => stopRun(running.key)} disabled={!running.runId || running.stopping} aria-label={`Stop ${running.botName}`}><Square size={12} strokeWidth={2} fill="currentColor" aria-hidden="true" />Stop</button>
          : <button type="submit" className="btn btn-primary ak-send" disabled={reading || (!listening && !value.trim())} aria-label={`Send to ${bot.name}`} title="Send (⌘ Enter)"><ArrowUp size={15} strokeWidth={2} aria-hidden="true" />Send</button>}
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
      {extra}
    </form>
  )
}
