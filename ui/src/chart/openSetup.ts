// "Open the chart" from the Screener: the symbol, on its strategy's timeframe when there is one. The indicators stay as
// Rassam left them: one turned off stays off whatever symbol is opened (2026-12-20; from 2026-11-28 this turned every layer
// on each time). A scan setup also becomes the plan's long/short box, and the Paper panel opens on it.
import type { Side } from '../api'
import { setPlan, setState } from '../lib/store'
import { clearPlanLevels } from './drawings'
import { prefs } from './prefs'
import { chartHandle, getUi } from './state'

export interface SetupPlan { side: Side; entry: number; stop: number; targets: number[] }

export function openSetup(symbol: string, opts: { tf?: string; plan?: SetupPlan } = {}) {
  if (opts.plan) {
    prefs.set({ panel: 'paper' })
    clearPlanLevels(symbol) // a box saved at an old place would sit off screen; the new one starts at the last candle
    setPlan(symbol, { side: opts.plan.side, entry: String(opts.plan.entry), stop: String(opts.plan.stop), targets: opts.plan.targets.map(String) })
  }
  setState({ symbol, view: 'chart', ...(opts.tf ? { tf: opts.tf } : {}) })
  if (!getUi().scale.auto) chartHandle.current?.toggle('auto') // a chart already open keeps a hand-set zoom: fit the setup
}
