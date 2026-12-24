// The microphone for speech to text (D-227): record, then hand over what whisper reads, 16-bit mono at 16 kHz. The
// browser's own speech recognition is no use here: Electron refuses it, and Chrome sends the recording to Google.
const RATE = 16_000
export const LONGEST_S = 115 // the backend takes two minutes

/** `since(from)`: the samples from number `from` on, while it still records. */
export interface Take { level: () => number; since: (from: number) => Float32Array; stop: () => Float32Array; cancel: () => void }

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

// Its own thread, so a busy page (the 3D room) never drops a word. In a string: the browser wants a file, and a blob is one.
const EAR = `registerProcessor('ear', class extends AudioWorkletProcessor {
  constructor() { super(); this.buf = new Float32Array(1024); this.n = 0 }
  process([[ch]]) {
    for (const s of ch ?? []) { this.buf[this.n++] = s; if (this.n === 1024) { this.port.postMessage(this.buf.slice()); this.n = 0 } }
    return true
  }
})`

export async function record(): Promise<Take> {
  const stream = await navigator.mediaDevices.getUserMedia({ audio: { channelCount: 1 } })
  const ctx = new AudioContext({ sampleRate: RATE }) // the browser resamples the microphone to what whisper reads
  const release = () => { stream.getTracks().forEach((t) => t.stop()); if (ctx.state !== 'closed') void ctx.close() } // the microphone light goes off
  const parts: Float32Array[] = []
  let loud = 0
  try {
    const file = URL.createObjectURL(new Blob([EAR], { type: 'text/javascript' }))
    try { await ctx.audioWorklet.addModule(file) } finally { URL.revokeObjectURL(file) }
    const ear = new AudioWorkletNode(ctx, 'ear', { numberOfOutputs: 0 })
    ear.port.onmessage = (e: MessageEvent<Float32Array>) => {
      parts.push(e.data)
      loud = e.data.reduce((m, x) => Math.max(m, Math.abs(x)), 0)
    }
    ctx.createMediaStreamSource(stream).connect(ear)
  } catch (e) { release(); throw e }
  const since = (from: number) => {
    const skip = Math.floor(from / 1024), out = new Float32Array(Math.max(0, parts.length - skip) * 1024)
    parts.slice(skip).forEach((p, i) => out.set(p, i * 1024))
    return out.subarray(from - skip * 1024)
  }
  return { level: () => Math.min(1, loud * 3), since, stop: () => { release(); return since(0) }, cancel: release }
}

export const seconds = (n: number) => n / RATE
