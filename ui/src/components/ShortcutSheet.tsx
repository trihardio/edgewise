// The ⌘/ sheet, generated from KEYMAP so the list and the bindings never disagree.
import { Dialog } from '../chart/Dialog'
import { KEYMAP, type Group } from '../lib/keymap'
import { setState, useStore } from '../lib/store'
import './symbol-input.css'

// two columns: the long Chart list on its own, the rest stacked beside it
const COLUMNS: Group[][] = [['Chart'], ['Drawings', 'Watchlist', 'App', 'Not yet']]

export function ShortcutSheet() {
  const open = useStore((s) => s.shortcutsOpen)
  const close = () => setState({ shortcutsOpen: false })
  return (
    <Dialog open={open} onClose={close} label="Keyboard shortcuts" className="ks">
      <div className="ks-box">
        <header className="ks-head">
          <h2 className="label">Keyboard shortcuts</h2>
          <button type="button" className="btn btn-quiet btn-sm" autoFocus onClick={close}>Close</button>
        </header>
        <div className="ks-cols">
          {COLUMNS.map((col) => (
            <div key={col[0]}>
              {col.map((g) => (
                <section key={g} aria-label={g}>
                  <h3 className="label ks-group">{g}</h3>
                  <dl>
                    {KEYMAP.filter((k) => k.group === g).map((k) => (
                      <div key={k.id} className="ks-row">
                        <dt>{k.keys.map((x) => <kbd key={x}>{x}</kbd>)}</dt>
                        <dd>{k.desc}{k.note && <span className="mute"> {k.note}</span>}</dd>
                      </div>
                    ))}
                  </dl>
                </section>
              ))}
            </div>
          ))}
        </div>
        <p className="ks-foot mute">Order keys (⇧ B, ⇧ S, ⇧ ⌥ B, ⇧ ⌥ S) do nothing here: this app never places an order.</p>
      </div>
    </Dialog>
  )
}
