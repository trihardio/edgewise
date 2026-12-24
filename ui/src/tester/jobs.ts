// The tester's running work, kept outside React so a tune job or a stocks run is still there after switching tabs or
// screens: the single backtest, per strategy the free tune job, plus the last IDX and NASDAQ jobs. The two kinds of job run
// on the backend, so their ids also outlive a reload of the page. AI runs are the Desk's (desk/runs.ts, by tag).
import { useEffect, useState, useSyncExternalStore } from 'react'
import { useQuery } from '../api'

/** Polls a job every 2.5 s while its status is "running", then stops; also when the backend no longer knows it. */
export function useJob<T extends { status: string }>(key: string | null, fn: () => Promise<T>) {
  const [live, setLive] = useState(true)
  const q = useQuery<T>(key, fn, live ? 2500 : undefined)
  useEffect(() => { setLive(q.error?.status !== 404 && (!q.data || q.data.status === 'running')) }, [q.data, q.error])
  return q
}

export type TesterTab = 'backtest' | 'idx' | 'us' | 'crypto' | 'forward' | 'build'
export type StockMarket = 'idx' | 'us' | 'crypto'
/** The run bar's backtest: `started` while it runs, `error` once it failed; `spec` is the strategy it tests. */
interface SingleRun { spec: string; name: string; started: number | null; error: string | null }
interface Jobs { tab: TesterTab; run: SingleRun | null; tune: Record<string, string>; batch: Partial<Record<StockMarket, string>> }

const read = (): TesterTab => {
  try { const t = localStorage.getItem('ew.tester.tab'); return t === 'idx' || t === 'us' || t === 'crypto' || t === 'forward' || t === 'build' ? t : 'backtest' } catch { return 'backtest' }
}
const IDS = 'lemma.tester.jobs'
const ids = (): Partial<Pick<Jobs, 'tune' | 'batch'>> => { try { return JSON.parse(sessionStorage.getItem(IDS) ?? '{}') ?? {} } catch { return {} } }
let jobs: Jobs = { tab: read(), run: null, tune: {}, batch: {}, ...ids() }
const listeners = new Set<() => void>()

export function setJobs(patch: Partial<Jobs>) {
  jobs = { ...jobs, ...patch }
  if (patch.tab) try { localStorage.setItem('ew.tester.tab', patch.tab) } catch { /* not saved */ }
  if (patch.tune || patch.batch) try { sessionStorage.setItem(IDS, JSON.stringify({ tune: jobs.tune, batch: jobs.batch })) } catch { /* not saved */ }
  listeners.forEach((l) => l())
}
export const useJobs = () => useSyncExternalStore((l) => { listeners.add(l); return () => listeners.delete(l) }, () => jobs)
export const getJobs = () => jobs
/** Opens a finished run over many stocks or coins in the tab of its market. */
export const openBatch = (r: { market?: string; job_id: string }) => {
  const tab = r.market === 'us' || r.market === 'crypto' ? r.market : 'idx'
  setJobs({ tab, batch: { ...jobs.batch, [tab]: r.job_id } })
}
