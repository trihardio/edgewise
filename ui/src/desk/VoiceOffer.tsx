import type { useVoice } from './useVoice'

/** The first press of the mic: the download it needs, and how far that is. */
export function VoiceOffer({ voice: { status, download, press } }: { voice: ReturnType<typeof useVoice> }) {
  if (!status) return null
  const mb = (n: number) => Math.round(n / 1e6)
  if (status.ready) return <span role="status">Ready. <button type="button" className="ak-link" onClick={press}>Close this</button> and press the mic to talk.</span>
  if (status.running) return <span role="status">{status.bytes < status.size ? `Getting the voice model: ${mb(status.bytes)} of ${mb(status.size)} MB.` : 'Preparing it, up to a minute.'} You can keep typing.</span>
  return (
    <span>{status.error ?? `Talking needs one download of ${mb(status.size)} MB. After that it works offline, and what you say stays on this computer.`}{' '}
      <button type="button" className="ak-link" onClick={download}>{status.error ? 'Try again' : 'Download'}</button></span>
  )
}
