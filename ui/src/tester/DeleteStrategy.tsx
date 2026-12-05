// Asks before a strategy is deleted. The server moves its file to data/cache/strategy-trash/ (nothing is erased; moving it
// back into strategies/ restores it); it leaves the Tester, the Screener and the grades, its saved tests and notes stay.
import { useState } from 'react'
import { api, ApiError, type Strategy } from '../api'
import { Dialog } from '../chart/Dialog'
import { useDialogExit } from './useDialogExit'

export function DeleteStrategy({ s, onClose: leave, onDeleted }: { s: Strategy; onClose: () => void; onDeleted: () => void }) {
  const [open, onClose] = useDialogExit(leave)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  async function remove() {
    setBusy(true); setError(null)
    try {
      await api.deleteStrategy(s.path)
      onDeleted() // the list reloads without it and the Tester picks the next strategy
      onClose()
    } catch (e) {
      setError(e instanceof ApiError ? e.message : String(e))
      setBusy(false)
    }
  }
  return (
    <Dialog open={open} onClose={onClose} label={`Delete ${s.name}`} className="ts-del">
      <header className="ts-edit-head"><h2>Delete strategy</h2><span className="mute num">{s.path}</span></header>
      <div className="ts-del-body">
        <p>Delete “{s.name}”? Its file moves to <code>data/cache/strategy-trash/</code>: nothing is erased, and moving it back
          into <code>strategies/</code> restores it. It leaves the Tester, the Screener and the grades; its saved tests and notes stay.</p>
        {error && <p role="alert" className="ts-err">{error}</p>}
      </div>
      <footer className="ts-edit-foot">
        <button type="button" className="btn btn-quiet" onClick={onClose}>Cancel</button>
        <button type="button" className="btn btn-primary" disabled={busy} onClick={remove}>{busy ? 'Deleting…' : 'Delete'}</button>
      </footer>
    </Dialog>
  )
}
