// Settings of the computed structure map (research/structure_map.py): one checkbox per layer, so the chart shows
// only the drawings ticked here (Rassam, 2026-11-29: "only trendline and elliot wave, nothing else"). Changes show at once.
import { Dialog } from './Dialog'
import { prefs, STRUCTURE_LAYERS } from './prefs'

export function StructureDialog({ open, onClose }: { open: boolean; onClose: () => void }) {
  const off = prefs.use((p) => p.structureOff)
  const tick = (id: string, on: boolean) => prefs.set({ structureOff: on ? off.filter((x) => x !== id) : [...off, id] })
  return (
    <Dialog open={open} onClose={onClose} label="Structure map settings" className="td">
      <form className="td-box dfp smc" onSubmit={(e) => { e.preventDefault(); onClose() }}>
        <strong>Structure map</strong>
        <div className="dfp-grid smc-grid">
          {STRUCTURE_LAYERS.map((l) => (
            <label key={l.id} className="dfp-check smc-wide">
              <input type="checkbox" checked={!off.includes(l.id)} onChange={(e) => tick(l.id, e.target.checked)} />{l.label}
            </label>
          ))}
        </div>
        <p className="mute dfp-note">Computed from confirmed swings on closed bars. With Smart Money Concepts on, its own structure and gaps replace these.</p>
        <div className="td-act">
          <button type="button" className="btn btn-quiet btn-sm" onClick={() => prefs.set({ structureOff: [] })}>Reset</button>
          <button type="submit" className="btn btn-primary btn-sm">Done</button>
        </div>
      </form>
    </Dialog>
  )
}
