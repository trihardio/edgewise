// A small bell, drawn with the Web Audio API: two strikes, each a tone with one overtone that fades out.
let ctx: AudioContext | null = null

/** Browsers allow sound only after a click or a key: the first one in the window readies the bell. */
export function readyDing() {
  const ready = () => { ctx ??= new AudioContext(); void ctx.resume() }
  addEventListener('pointerdown', ready, { once: true })
  addEventListener('keydown', ready, { once: true })
}

export function ding() {
  try {
    ctx ??= new AudioContext()
    void ctx.resume()
    for (const [at, hz] of [[0, 1318.5], [0.17, 1760]] as const) {
      for (const [mult, loud] of [[1, 0.22], [2.76, 0.05]] as const) {
        const t = ctx.currentTime + at
        const osc = ctx.createOscillator()
        const gain = ctx.createGain()
        osc.frequency.value = hz * mult
        gain.gain.setValueAtTime(0.0001, t)
        gain.gain.exponentialRampToValueAtTime(loud, t + 0.006)
        gain.gain.exponentialRampToValueAtTime(0.0001, t + 1.3 / mult)
        osc.connect(gain).connect(ctx.destination)
        osc.start(t)
        osc.stop(t + 1.4)
      }
    }
  } catch { /* no sound in this window: the pop-up still shows */ }
}
