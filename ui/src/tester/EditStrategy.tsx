// Rename or edit a strategy: a name field plus its whole YAML. The server checks a save before it writes (parses,
// loads, every rule evaluates on synthetic bars, the name is free) and backs the old file up; refusals list each reason.
import { useEffect, useState } from 'react'
import { api, ApiError, type Strategy } from '../api'
import { Dialog } from '../chart/Dialog'
import { useDialogExit } from './useDialogExit'

/** The text with its top-level `name:` line set to `name` (the server does the same; quotes keep a colon safe). */
const withName = (text: string, name: string) => {
  const line = `name: ${/[:#'"\-[\]{},&*!|>%@`]/.test(name) || name !== name.trim() ? JSON.stringify(name.trim()) : name.trim()}`
  return /^name:.*$/m.test(text) ? text.replace(/^name:.*$/m, line) : `${line}\n${text}`
}

export function EditStrategy({ s, onClose: leave, onSaved }: { s: Strategy; onClose: () => void; onSaved: () => void }) {
  const [open, onClose] = useDialogExit(leave)
  const [text, setText] = useState<string | null>(null)
  const [name, setName] = useState(s.name)
  const [saving, setSaving] = useState(false)
  const [errors, setErrors] = useState<string[]>([])
  const [done, setDone] = useState<string | null>(null)
  useEffect(() => {
    api.strategySource(s.path).then((r) => setText(r.text), (e) => setErrors([e instanceof ApiError ? e.message : String(e)]))
  }, [s.path])

  async function save() {
    if (text === null) return
    setSaving(true); setErrors([]); setDone(null)
    try {
      const out = await api.saveStrategySource(s.path, withName(text, name))
      setDone(`Saved as "${out.name}". The old version is in ${out.backup}.`)
      onSaved()
    } catch (e) {
      setErrors(e instanceof ApiError ? (e.errors.length ? e.errors : [e.message]) : [String(e)])
    } finally {
      setSaving(false)
    }
  }

  return (
    <Dialog open={open} onClose={onClose} label={`Edit ${s.name}`} className="ts-edit">
      <header className="ts-edit-head">
        <h2>Edit strategy</h2>
        <span className="mute num">{s.path}</span>
      </header>
      <div className="ts-edit-body">
        <label className="field">
          <span>Name</span>
          <input className="input" value={name} onChange={(e) => setName(e.target.value)} maxLength={120} />
        </label>
        <label className="field ts-edit-yaml">
          <span>Rules, exits, risk and everything else (YAML; the DSL is in docs/strategy-dsl.md)</span>
          <textarea className="input mono" spellCheck={false} value={text ?? 'Loading…'} disabled={text === null}
            onChange={(e) => { setText(e.target.value); setDone(null) }} />
        </label>
        <p className="mute ts-note">
          The file keeps its path, so its grade and saved tests stay with it; tests run before a rename keep the old name in
          their title. Each save is checked first and the previous version is backed up.
        </p>
        {errors.length > 0 && (
          <div role="alert" className="ts-err"><b>Not saved:</b><ul>{errors.map((e) => <li key={e}>{e}</li>)}</ul></div>
        )}
        {done && <p role="status" className="ts-ok">{done}</p>}
      </div>
      <footer className="ts-edit-foot">
        <button type="button" className="btn btn-quiet" onClick={onClose}>{done ? 'Close' : 'Cancel'}</button>
        <button type="button" className="btn btn-primary" disabled={text === null || saving || !name.trim()} onClick={save}>
          {saving ? 'Checking…' : 'Save'}
        </button>
      </footer>
    </Dialog>
  )
}
