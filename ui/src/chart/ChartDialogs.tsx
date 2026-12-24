// The dialogs a chart opens on its own: an indicator's settings (its legend line), an alert (the "+" by the price axis) and a
// drawing's settings (a double-click). Mounted wherever PriceChart is: the Chart screen and the Watchlist screen.
import type { Meta } from '../api'
import { AlertDialog } from './AlertDialog'
import { DeltaFlowDialog } from './DeltaFlowDialog'
import { DrawingDialog } from './DrawingDialog'
import { IndicatorDialog } from './IndicatorDialog'
import { SmcDialog } from './SmcDialog'
import { setUi, useUi } from './state'
import { StructureDialog } from './StructureDialog'
import { VolumeProfileDialog } from './VolumeProfileDialog'

const close = () => setUi({ indDialog: null })

export function ChartDialogs({ meta, symbol, tf }: { meta: Meta; symbol: string; tf: string }) {
  const dlg = useUi((u) => u.indDialog)
  return (
    <>
      <DeltaFlowDialog open={dlg === 'dfp'} onClose={close} symbol={symbol} tf={tf} tz={meta.display_timezone} />
      <VolumeProfileDialog open={dlg === 'vp'} onClose={close} symbol={symbol} tf={tf} tz={meta.display_timezone} />
      <SmcDialog open={dlg === 'smc'} onClose={close} />
      <StructureDialog open={dlg === 'structure'} onClose={close} />
      {/* every other indicator's settings: double-click its name in the chart legend */}
      <IndicatorDialog id={dlg} tfs={meta.timeframes} onClose={close} />
      <AlertDialog />
      <DrawingDialog />
    </>
  )
}
