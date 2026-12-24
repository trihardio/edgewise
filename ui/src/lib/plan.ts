// The sized and checked plan for a symbol. Chart and Plan views both read it from here.
import { useEffect, useState } from 'react'
import { api, useQuery, type Plan, type PlanRequest } from '../api'
import { marketOf } from './format'
import { planFor, useStore, type PlanDraft } from './store'

const num = (s: string) => { const v = Number(s.replace(/,/g, '')); return s.trim() !== '' && Number.isFinite(v) ? v : null }

/** What is still missing before the plan can be sized, in the order the trader should fill it. */
export function planGaps(draft: PlanDraft, equity: string): string[] {
  const gaps: string[] = []
  const entry = num(draft.entry), stop = num(draft.stop)
  if (entry === null || entry <= 0) gaps.push('an entry price')
  if (stop === null || stop <= 0) gaps.push('a stop price')
  if (entry !== null && stop !== null && entry === stop) gaps.push('a stop that differs from the entry')
  const eq = num(equity)
  if (eq === null || eq <= 0) gaps.push('your account equity')
  return gaps
}

export function toRequest(symbol: string, draft: PlanDraft, equity: string): PlanRequest | null {
  if (planGaps(draft, equity).length) return null
  const targets = draft.targets.map(num).filter((t): t is number => t !== null && t > 0)
  return { symbol, side: draft.side, entry: num(draft.entry)!, stop: num(draft.stop)!, targets, equity: num(equity)! }
}

export interface PlanState {
  draft: PlanDraft
  equity: string
  gaps: string[]
  plan: Plan | undefined // undefined while typing or when something is missing
  error: string | undefined // the backend's reason, e.g. a target on the wrong side
  down: boolean // the error is the backend's own (stopped, stuck or failing), not about these numbers
  loading: boolean
  refresh: () => void
}

export function usePlan(symbol: string): PlanState {
  const draft = useStore((s) => planFor(s, symbol))
  const equity = useStore((s) => s.equity[marketOf(symbol)] ?? '') // a market added after the state was saved has no entry yet
  const req = toRequest(symbol, draft, equity)
  const liveKey = req ? 'plan:' + JSON.stringify(req) : null

  // Wait for typing to pause before asking the backend.
  const [key, setKey] = useState(liveKey)
  useEffect(() => {
    const id = setTimeout(() => setKey(liveKey), 250)
    return () => clearTimeout(id)
  }, [liveKey])

  const q = useQuery<Plan>(key, () => api.plan(JSON.parse(key!.slice(5)) as PlanRequest))
  const settled = key === liveKey
  return {
    draft, equity, gaps: planGaps(draft, equity),
    plan: settled && !q.error ? q.data : undefined,
    error: settled ? q.error?.message : undefined,
    down: settled && !!q.error && (q.error.status <= 0 || q.error.status >= 500),
    loading: liveKey !== null && (!settled || (q.loading && !q.data)),
    refresh: q.refresh,
  }
}
