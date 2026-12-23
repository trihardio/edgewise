// The microphone for speech to text (D-227): record, then hand over what whisper reads, 16-bit mono at 16 kHz. The
// browser's own speech recognition is no use here: Electron refuses it, and Chrome sends the recording to Google.
const RATE = 16_000
export const LONGEST_S = 115 // the backend takes two minutes

export interface Take { level: () => number; stop: () => Promise<ArrayBuffer>; cancel: () => void }

export function toPcm(samples: Float32Array): ArrayBuffer {
  const out = new DataView(new ArrayBuffer(samples.length * 2))
  samples.forEach((s, i) => out.setInt16(i * 2, Math.round(Math.max(-1, Math.min(1, s)) * 32767), true))
  return out.buffer as ArrayBuffer
}

/** Why the microphone did not open, in words. */
export function micProblem(e: unknown): string {
  const name = e instanceof Error ? e.name : ''
  if (name === 'NotAllowedError') return 'The microphone is blocked. Allow it in your computer\'s privacy settings under Microphone, then press the mic again.'
  if (name === 'NotFoundError') return 'No microphone found. Connect one, then press the mic again.'
  return `The microphone did not start${e instanceof Error && e.message ? `: ${e.message}` : '.'}`
}

export async function record(): Promise<Take> {
  const stream = await navigator.mediaDevices.getUserMedia({ audio: { channelCount: 1 } })
  const ctx = new AudioContext({ sampleRate: RATE }) // decoding below resamples to this rate
  const ear = ctx.createAnalyser()
  ctx.createMediaStreamSource(stream).connect(ear)
  const wave = new Float32Array(ear.fftSize)
  const rec = new MediaRecorder(stream)
  const parts: Blob[] = []
  rec.ondataavailable = (e) => parts.push(e.data)
  const ended = new Promise<void>((done) => { rec.onstop = () => done() })
  rec.start()
  const release = () => { stream.getTracks().forEach((t) => t.stop()); void ctx.close() } // the microphone light goes off
  return {
    level: () => { ear.getFloatTimeDomainData(wave); return Math.min(1, Math.max(...wave.map(Math.abs)) * 3) },
    stop: async () => {
      try {
        if (rec.state !== 'inactive') rec.stop()
        await ended
        return toPcm((await ctx.decodeAudioData(await new Blob(parts, { type: rec.mimeType }).arrayBuffer())).getChannelData(0))
      } finally { release() }
    },
    cancel: () => { if (rec.state !== 'inactive') rec.stop(); release() },
  }
}
