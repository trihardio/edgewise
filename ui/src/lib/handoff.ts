// A choice carried from one screen to the next ("open this symbol in Stock analysis"). The target screen reads it
// once when it mounts. It is not cleared by the read (React runs state initialisers twice in development) but it
// expires after a few seconds, so it never leaks into a later visit.
const slots = new Map<string, { value: string; at: number }>()
const FRESH_MS = 5_000

export const handOff = (key: string, value: string) => { slots.set(key, { value, at: Date.now() }) }

export function takeHandoff(key: string): string | null {
  const s = slots.get(key)
  return s && Date.now() - s.at < FRESH_MS ? s.value : null
}
