// The tester's running work, kept outside React so a tune job, an AI run or a stocks run is still there after switching
// tabs or screens: per strategy the free tune job and the AI improve run, plus the last build run and the last IDX and NASDAQ jobs.
import { useEffect, useState, useSyncExternalStore } from 'react'
import { useQuery } from '../api'

/** Polls a job every 2.5 s while its status is "running", then stops. */
export function useJob<T extends { status: string }>(key: string | null, fn: () => Promise<T>) {
  const [live, setLive] = useState(true)
  const q = useQuery<T>(key, fn, live ? 2500 : undefined)
  useEffect(() => { setLive(!q.data || q.data.status === 'running') }, [q.data])
  return q
}

export type TesterTab = 'backtest' | 'idx' | 'us' | 'crypto' | 'forward' | 'build'
export type StockMarket = 'idx' | 'us' | 'crypto'
interface Jobs { tab: TesterTab; tune: Record<string, string>; improve: Record<string, number>; build: number | null; batch: Partial<Record<StockMarket, string>> }

const read = (): TesterTab => {
  try { const t = localStorage.getItem('ew.tester.tab'); return t === 'idx' || t === 'us' || t === 'crypto' || t === 'forward' || t === 'build' ? t : 'backtest' } catch { return 'backtest' }
}
let jobs: Jobs = { tab: read(), tune: {}, improve: {}, build: null, batch: {} }
const listeners = new Set<() => void>()

export function setJobs(patch: Partial<Jobs>) {
  jobs = { ...jobs, ...patch }
  if (patch.tab) try { localStorage.setItem('ew.tester.tab', patch.tab) } catch { /* not saved */ }
  listeners.forEach((l) => l())
}
export const useJobs = () => useSyncExternalStore((l) => { listeners.add(l); return () => listeners.delete(l) }, () => jobs)
export const getJobs = () => jobs
