import { useRef } from 'react'
import type { Query } from '../api'

/** A query over a list the user edits (the watchlist's prices): its key is the whole list, so adding or removing one symbol
 *  asks for a new answer. The old list's answer stays until that one lands, and the symbols that stay keep their prices. */
export function useHeld<T>(q: Query<T>): Query<T> {
  const last = useRef(q.data)
  if (q.data !== undefined) last.current = q.data
  return { ...q, data: last.current }
}
