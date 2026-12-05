// The strategy's own targets (config/targets.yaml), beside the backtest gates: met / missed against this result's
// out-of-sample trades, with an editor to add, change and delete them. Targets are Rassam's pass marks; the gates in
// config/risk.yaml still decide whether a strategy may go to a forward test.
import { Plus, X } from 'lucide-react'
import { useState } from 'react'
import { api, ApiError, invalidate, useQuery, type TargetResult, type TargetRule } from '../api'
import { Select } from '../components/Select'
import { Info, Seal } from '../components/ui'
import { fmtNum } from '../lib/format'

const shown = (v: number | null, unit: string) => (v === null ? 'n/a' : `${fmtNum(v, Math.abs(v) >= 100 ? 0 : 2)}${unit === '%' ? '%' : unit === 'R' ? 'R' : ''}`)

export function Targets({ spec, results, onSaved }: { spec: string; results: TargetResult[] | undefined; onSaved: () => void }) {
  const [edit, setEdit] = useState<TargetRule[] | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)
  const file = useQuery('targets', api.targets)
  const metrics = file.data?.metrics ?? {}
  const rows = results ?? []

  async function save() {
    if (!edit) return
    setBusy(true); setError(null)
    try {
      await api.saveTargets(spec, edit.map((r) => ({ ...r, value: Number(r.value) })))
      invalidate('targets'); file.refresh(); setEdit(null); onSaved()
    } catch (e) { setError(e instanceof ApiError ? e.message : String(e)) } finally { setBusy(false) }
  }
  const set = (i: number, patch: Partial<TargetRule>) => setEdit((rs) => rs!.map((r, j) => (j === i ? { ...r, ...patch } : r)))

  return (
    <section className="tg" aria-label="Your targets for this strategy">
      <div className="ts-head">
        <h2 className="label panel-title">Your targets</h2>
        {!edit && <button type="button" className="btn btn-quiet btn-sm" disabled={!file.data}
          onClick={() => setEdit((file.data?.targets[spec] ?? []).map((r) => ({ ...r })))}>Edit</button>}
      </div>
      {!edit ? (
        rows.length ? (
          <ul className="tg-list arrive-fade">
            {rows.map((r, i) => (
              <li key={i} title={r.note}>
                {r.pass === null ? <span className="tg-na" aria-label="Not measured">–</span> : <Seal on={r.pass} />}
                <span>{r.label} {r.op === '>=' ? '≥' : '≤'} {shown(r.value, r.unit)}</span>
                <b className="num">{shown(r.actual, r.unit)}</b>
              </li>
            ))}
          </ul>
        ) : <p className="side-note mute">No targets yet. Press Edit to add pass marks.</p>
      ) : (
        <div className="tg-edit arrive-fade">
          {edit.map((r, i) => (
            <div key={i} className="tg-row">
              <Select aria-label={`Target ${i + 1} measure`} value={r.metric} onChange={(v) => set(i, { metric: v })}
                options={Object.entries(metrics).map(([k, m]) => ({ value: k, label: m.label, hint: m.unit }))} />
              <Select aria-label={`Target ${i + 1} comparison`} value={r.op} onChange={(v) => set(i, { op: v as TargetRule['op'] })}
                options={[{ value: '>=', label: '≥ at least' }, { value: '<=', label: '≤ at most' }]} />
              <input className="input num" type="number" step="any" aria-label={`Target ${i + 1} value`} value={Number.isFinite(r.value) ? r.value : ''}
                onChange={(e) => set(i, { value: e.target.value === '' ? NaN : Number(e.target.value) })} />
              <button type="button" className="btn btn-quiet btn-sm" aria-label={`Delete target ${i + 1}`} onClick={() => setEdit((rs) => rs!.filter((_, j) => j !== i))}>
                <X size={14} strokeWidth={1.6} aria-hidden="true" />
              </button>
            </div>
          ))}
          <button type="button" className="btn btn-quiet btn-sm" disabled={edit.length >= 20}
            onClick={() => setEdit((rs) => [...rs!, { metric: 'avg_win_pct', op: '>=', value: 10 }])}>
            <Plus size={14} strokeWidth={1.6} aria-hidden="true" />Add target
          </button>
          {error && <p role="alert" className="ts-err">{error}</p>}
          <div className="tg-actions">
            <button type="button" className="btn btn-primary btn-sm" disabled={busy || edit.some((r) => !Number.isFinite(r.value))} onClick={save}>{busy ? 'Saving…' : 'Save'}</button>
            <button type="button" className="btn btn-quiet btn-sm" disabled={busy} onClick={() => { setEdit(null); setError(null) }}>Cancel</button>
            <Info label="What targets are">Measured on out-of-sample trades. Targets are your pass marks; the gates above still decide a forward test.</Info>
          </div>
        </div>
      )}
    </section>
  )
}
