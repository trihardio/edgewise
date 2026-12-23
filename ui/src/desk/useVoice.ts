// Talking to a bot on the Desk (D-227): the states of the mic button, from the one download to the words in the box.
import { useEffect, useRef, useState } from 'react'
import { api, type VoiceStatus } from '../api'
import { LONGEST_S, micProblem, record, type Take } from '../lib/voice'

export type VoiceStage = 'off' | 'offer' | 'opening' | 'listening' | 'reading'

/** `onText(text, send)`: the words, and whether the send button ended the recording. */
export function useVoice(onText: (text: string, send: boolean) => void) {
  const [status, setStatus] = useState<VoiceStatus | null>(null) // null: not asked yet, or a backend without voice
  const [stage, setStage] = useState<VoiceStage>('off')
  const [problem, setProblem] = useState('')
  const [seconds, setSeconds] = useState(0)
  const take = useRef<Take | null>(null)
  const turn = useRef(0) // a cancelled recording's late steps are ignored
  const button = useRef<HTMLButtonElement>(null)
  const heard = useRef(onText)
  heard.current = onText

  useEffect(() => { api.voice().then(setStatus, () => {}) }, [])
  useEffect(() => {
    if (!status?.running) return
    const t = setTimeout(() => api.voice().then(setStatus, () => setStatus({ ...status })), 1000)
    return () => clearTimeout(t)
  }, [status])
  useEffect(() => () => { turn.current++; take.current?.cancel() }, [])

  useEffect(() => {
    if (stage !== 'listening') return
    const from = Date.now()
    setSeconds(0)
    const t = setInterval(() => {
      button.current?.style.setProperty('--level', String(take.current?.level() ?? 0))
      const s = Math.floor((Date.now() - from) / 1000)
      setSeconds(s)
      if (s >= LONGEST_S) void finish(false)
    }, 80)
    return () => { clearInterval(t); button.current?.style.removeProperty('--level') }
  }, [stage]) // eslint-disable-line react-hooks/exhaustive-deps

  async function start() {
    setProblem('')
    if (!status?.ready) return setStage('offer')
    const mine = ++turn.current
    setStage('opening')
    try {
      const t = await record()
      if (mine !== turn.current) return t.cancel()
      take.current = t
      setStage('listening')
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
      const { text } = await api.voiceText(await t.stop())
      if (mine !== turn.current) return
      if (text) heard.current(text, send)
      else setProblem('No words heard. Press the mic and try again, a little closer.')
    } catch (e) {
      if (mine === turn.current) setProblem(e instanceof Error ? e.message : String(e))
    }
    if (mine === turn.current) setStage('off')
  }

  function cancel() {
    turn.current++
    take.current?.cancel()
    take.current = null
    setStage('off')
  }

  return {
    status, stage, problem, seconds, button, finish, cancel,
    press: () => { if (stage === 'listening') void finish(false); else if (stage === 'off') void start(); else if (stage === 'offer') setStage('off') },
    download: () => api.voiceSetup().then(setStatus, (e) => setProblem(e instanceof Error ? e.message : String(e))),
  }
}
