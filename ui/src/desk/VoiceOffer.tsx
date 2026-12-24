// What every box you can talk to shows (the Desk, Ask Pip, the Plan tab): the mic, its clock and the one download it needs.
import { Mic } from 'lucide-react'
import type { useVoice } from './useVoice'

type Voice = ReturnType<typeof useVoice>

/** Nothing where the computer cannot do it. While it listens, three bars beside the mic move with the voice. `stop`: what the second
 * press does; `busy`: the box is doing something else. */
export function MicButton({ voice, stop = 'Stop and put the words in the box', busy }: { voice: Voice; stop?: string; busy?: boolean }) {
  if (!voice.status?.supported) return null
  const on = voice.stage === 'listening'
  return (
    <span className="mic" data-on={on || undefined}>
      {on && <span className="mic-bars" ref={voice.bars} aria-hidden="true"><i /><i /><i /></span>}
      <button type="button" ref={voice.button} className="ask-mic" onClick={() => { if (!busy) voice.press() }}
        aria-disabled={busy || voice.stage === 'reading' || voice.stage === 'opening'} aria-pressed={on}
        aria-label={on ? stop : 'Talk instead of typing'} title={on ? `${stop} (Esc throws it away)` : 'Talk'}><Mic size={18} strokeWidth={2} aria-hidden="true" /></button>
    </span>
  )
}

export function Listening({ voice: { seconds }, children }: { voice: Voice; children: string }) {
  return <span><span role="status">Listening.</span> <span className="num">{Math.floor(seconds / 60)}:{String(seconds % 60).padStart(2, '0')}</span> {children}</span>
}

/** The first press of the mic: the download it needs, and how far that is. */
export function VoiceOffer({ voice: { status, download, press } }: { voice: Voice }) {
  if (!status) return null
  const mb = (n: number) => Math.round(n / 1e6)
  if (status.ready) return <span role="status">Ready. <button type="button" className="ak-link" onClick={press}>Close this</button> and press the mic to talk.</span>
  if (status.running) return <span role="status">{status.bytes < status.size ? `Getting the voice model: ${mb(status.bytes)} of ${mb(status.size)} MB.` : 'Preparing it, up to a minute.'} You can keep typing.</span>
  return (
    <span>{status.error ?? `Talking needs one download of ${mb(status.size)} MB. After that it works offline, and what you say stays on this computer.`}{' '}
      <button type="button" className="ak-link" onClick={download}>{status.error ? 'Try again' : 'Download'}</button></span>
  )
}
