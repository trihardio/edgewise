// Talking to a bot on the Desk (D-227): the states of the mic button, from the one download to the words in the box.
import { useEffect, useRef, useState } from 'react'
import { api, type VoiceStatus } from '../api'
import { assetOf } from '../lib/format'
import { getState } from '../lib/store'
import { LONGEST_S, micProblem, record, seconds as lengthOf, toPcm, type Take } from '../lib/voice'

const pause = (ms: number) => new Promise((done) => setTimeout(done, ms))
const join = (...words: string[]) => words.map((w) => w.trim()).filter(Boolean).join(' ')
/** What is on screen is what people talk about: it goes along as a spelling hint. */
const near = () => { const s = getState(); return [...new Set([s.symbol, ...s.extraSymbols].map(assetOf))].join(',') }

export type VoiceStage = 'off' | 'offer' | 'opening' | 'listening' | 'reading'

/** `onText(text, send, rough)`: the words, and whether the send button ended the recording. `rough`: the last reading failed, so
 * these are the words as they stood in the box; they are never sent by themselves. */
export function useVoice(onText: (text: string, send: boolean, rough?: boolean) => void) {
  const [status, setStatus] = useState<VoiceStatus | null>(null) // null: not asked yet, or a backend without voice
  const [stage, setStage] = useState<VoiceStage>('off')
  const [problem, setProblem] = useState('')
  const [seconds, setSeconds] = useState(0)
  const [live, setLive] = useState('') // the words so far, while the person talks
  const take = useRef<Take | null>(null)
  const turn = useRef(0) // a cancelled recording's late steps are ignored
  const button = useRef<HTMLButtonElement>(null)
  const bars = useRef<HTMLSpanElement>(null)
  const heard = useRef(onText)
  heard.current = onText
  const words = useRef('')
  words.current = live

  useEffect(() => { api.voice().then(setStatus, () => {}) }, [])
  useEffect(() => {
    if (!status?.running) return
    const t = setTimeout(() => api.voice().then(setStatus, () => setStatus({ ...status })), 1000)
    return () => clearTimeout(t)
  }, [status])
  useEffect(() => () => { turn.current++; take.current?.cancel() }, [])

  useEffect(() => {
    if (stage !== 'listening') return
    const from = Date.now(), heights = [0, 0, 0]
    setSeconds(0)
    const t = setInterval(() => {
      const now = take.current?.level() ?? 0
      heights[1] = now; heights[0] += (now - heights[0]) * 0.5; heights[2] += (now - heights[2]) * 0.3 // the outer two trail the middle one
      bars.current?.querySelectorAll('i').forEach((b, i) => { b.style.transform = `scaleY(${0.22 + 0.78 * heights[i]})` })
      const s = Math.floor((Date.now() - from) / 1000)
      setSeconds(s)
      if (s >= LONGEST_S) void finish(false)
    }, 80)
    return () => clearInterval(t)
  }, [stage]) // eslint-disable-line react-hooks/exhaustive-deps

  // the box follows the words: the newest ones stay in view
  useEffect(() => {
    const box = live ? button.current?.closest('form')?.querySelector<HTMLElement>('textarea, input') : null
    if (box) { box.scrollTop = box.scrollHeight; box.scrollLeft = box.scrollWidth }
  }, [live])

  /** Reads what was said so far, again and again. Every 20 seconds the finished sentences are kept, so a long talk stays quick. */
  async function follow(t: Take, mine: number) {
    let from = 0, kept = ''
    while (mine === turn.current && take.current === t) {
      const piece = t.since(from)
      if (lengthOf(piece.length) < 0.6) { await pause(150); continue }
      try {
        const { text, parts = [] } = await api.voiceText(toPcm(piece), near(), true)
        if (mine !== turn.current || take.current !== t) return
        setLive(join(kept, text))
        if (lengthOf(piece.length) > 20 && parts.length > 1) {
          const done = parts.slice(0, -1)
          kept = join(kept, ...done.map(([words]) => words))
          from += Math.round(done[done.length - 1][1] / lengthOf(1))
        }
      } catch { await pause(1000) } // the last reading still gets everything
      await pause(200)
    }
  }

  async function start() {
    setProblem('')
    setLive('')
    if (!status?.ready) return setStage('offer')
    const mine = ++turn.current
    setStage('opening')
    api.voiceText(new ArrayBuffer(0), '', true).catch(() => {}) // wakes the reader up while the microphone opens
    try {
      const t = await record()
      if (mine !== turn.current) return t.cancel()
      take.current = t
      setStage('listening')
      void follow(t, mine)
    } catch (e) {
      if (mine === turn.current) { setProblem(micProblem(e)); setStage('off') }
    }
  }

  async function finish(send: boolean) {
    const t = take.current, mine = turn.current
    if (!t) return
    take.current = null
    setStage('reading')
    try {
      const { text } = await api.voiceText(toPcm(t.stop()), near())
      if (mine !== turn.current) return
      if (text) heard.current(text, send)
      else setProblem('No words heard. Press the mic and try again, a little closer.')
    } catch (e) {
      if (mine === turn.current) {
        setProblem(e instanceof Error ? e.message : String(e))
        if (words.current) heard.current(words.current, false, true)
      }
    }
    if (mine === turn.current) { setStage('off'); setLive('') }
  }

  function cancel() {
    turn.current++
    take.current?.cancel()
    take.current = null
    setStage('off')
    setLive('')
  }

  const hearing = stage === 'listening' || stage === 'reading'
  return {
    /** For the box: what was typed, with the words so far behind it while someone talks. */
    box: (typed: string) => ({ value: hearing ? join(typed, live) : typed, readOnly: hearing, 'data-hearing': hearing || undefined }),
    status, stage, problem, seconds, button, bars, finish, cancel,
    press: () => { if (stage === 'listening') void finish(false); else if (stage === 'off') void start(); else if (stage === 'offer') setStage('off') },
    download: () => api.voiceSetup().then(setStatus, (e) => setProblem(e instanceof Error ? e.message : String(e))),
  }
}
