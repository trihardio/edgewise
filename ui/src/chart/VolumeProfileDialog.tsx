// Settings of Volume Profile / Fixed Range (volprofile.ts), in TradingView's dialog (ProfileDialog.tsx). "Profile width"
// and the candle range are the app's own.
import { ColorButton } from './DrawControls'
import { prefs, setVp } from './prefs'
import { Check, Num, ProfileDialog, Row } from './ProfileDialog'
import { RangeRow } from './RangeRow'
import { VP_DEFAULTS, VP_LIMITS, type VpColors } from './volprofile'

export function VolumeProfileDialog({ open, onClose, symbol, tf, tz }: { open: boolean; onClose: () => void; symbol: string; tf: string; tz: string }) {
  const o = prefs.use((p) => p.vp)
  const num = (label: string, k: keyof typeof VP_LIMITS) => <Num label={label} value={o[k]} limits={VP_LIMITS[k]} onCommit={(n) => setVp({ [k]: n })} />
  const color = (label: string, k: keyof VpColors) => <ColorButton label={label} value={o.colors[k]} onChange={(c) => setVp({ colors: { ...o.colors, [k]: c } })} />
  const check = (label: string, k: 'pocLabel' | 'boxes' | 'labels' | 'lines' | 'statusInputs', title?: string) => (
    <Check label={label} on={o[k]} set={(on) => setVp({ [k]: on })} title={title} />
  )
  return (
    <ProfileDialog open={open} id="vp" title="Volume Profile / Fixed Range" vis={o.vis} onVis={(vis) => setVp({ vis })} onClose={onClose}
      onReset={() => setVp({ ...VP_DEFAULTS, on: o.on, vis: undefined })}
      inputs={<>
        <Row label="Number of Bars">{num('Number of Bars', 'bars')}</Row>
        <Row label="Row Size">{num('Row Size', 'rows')}</Row>
        <Row label="Value Area Volume %">{num('Value Area Volume %', 'va')}</Row>
        <Row label="POC Color">{color('POC Color', 'poc')}<span className="dw-lbl">Width</span>{num('POC width', 'pocWidth')}</Row>
        <Row label="Value Area Up">{color('Value Area Up', 'vaUp')}</Row>
        <Row label="Value Area Down">{color('Value Area Down', 'vaDown')}</Row>
        <Row label="UP Volume">{color('UP Volume', 'up')}</Row>
        <Row label="Down Volume">{color('Down Volume', 'down')}</Row>
        {check('Show POC Label', 'pocLabel', 'Needs Pane labels (Style tab)')}
        <Row label="Profile width % of the range">{num('Profile width % of the range', 'width')}</Row>
        <RangeRow symbol={symbol} tf={tf} tz={tz} onClose={onClose} />
      </>}
      style={<>
        {check('Boxes', 'boxes')}
        {check('Pane labels', 'labels')}
        {check('Lines', 'lines')}
        {check('Inputs in status line', 'statusInputs')}
      </>} />
  )
}
