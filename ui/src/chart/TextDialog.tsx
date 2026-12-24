// The text box for the Text tool: a new text where the chart was clicked, or an existing one opened by double-click.
import { useEffect, useState } from 'react'
import { getState } from '../lib/store'
import { Dialog } from './Dialog'
import { addDrawing, afterDrawing, draw, updateDrawing } from './drawings'

export function TextDialog() {
  const ask = draw.use((s) => s.textAsk)
  const [value, setValue] = useState('')
  useEffect(() => { setValue(ask?.value ?? '') }, [ask])

  const close = () => draw.set({ textAsk: null, ...(ask && !ask.id ? afterDrawing() : {}) }) // Cancel puts the Text tool down too
  const commit = () => {
    const text = value.trim()
    if (ask && text) {
      if (ask.id) updateDrawing(getState().symbol, ask.id, { text })
      else draw.set({ selected: addDrawing(getState().symbol, { kind: 'shape', shape: 'text', pts: [ask.anchor], text }) })
    }
    close()
  }

  return (
    <Dialog open={!!ask} onClose={close} label={ask?.id ? 'Edit text' : 'Add text'} className="td">
      <form className="td-box" onSubmit={(e) => { e.preventDefault(); commit() }}>
        <label htmlFor="td-input" className="label">{ask?.id ? 'Edit text' : 'Text on the chart'}</label>
        <input id="td-input" className="input" autoFocus autoComplete="off" spellCheck={false} maxLength={120} value={value} onChange={(e) => setValue(e.target.value)} />
        <div className="td-act">
          <button type="button" className="btn btn-quiet btn-sm" onClick={close}>Cancel</button>
          <button type="submit" className="btn btn-primary btn-sm" disabled={!value.trim()}>{ask?.id ? 'Save' : 'Add'}</button>
        </div>
      </form>
    </Dialog>
  )
}
