// A clock that re-renders its component every `everyMs`.
import { useEffect, useState } from 'react'
import { sessions } from '../lib/sessions'
import { marketOf } from '../lib/format'

export function useNow(everyMs: number) {
  const [now, setNow] = useState(() => new Date())
  useEffect(() => {
    const id = setInterval(() => setNow(new Date()), everyMs)
    return () => clearInterval(id)
  }, [everyMs])
  return now
}

const LABEL = { idx: 'IDX', us: 'NYSE', crypto: 'Crypto', forex: 'FX', commodity: 'CME' } as const

/** Whether the symbol's market is in its regular session now (lib/sessions.ts: weekday hours only, no holidays). */
export function marketOpen(symbol: string, tz: string, now: Date): boolean {
  return sessions(tz, now).find((s) => s.label === LABEL[marketOf(symbol)])?.open ?? false
}
