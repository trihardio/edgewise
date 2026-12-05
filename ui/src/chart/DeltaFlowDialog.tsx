// Settings of the Delta Flow Profile (deltaflow.ts), in TradingView's dialog (ProfileDialog.tsx). The candle range is the
// app's own. TradingView's "Normalized" is left out: what it changes is not known.
import { Select } from '../components/Select'
import { DFP_DEFAULTS, DFP_LIMITS, type DfpOpts, type LabelSize, type Level, type Polarity, type RowText } from './deltaflow'
import { ColorButton } from './DrawControls'
import { prefs, setDfp } from './prefs'
import { Check, Num, ProfileDialog, Row } from './ProfileDialog'
import { RangeRow } from './RangeRow'

type Flag = { [K in keyof DfpOpts]-?: DfpOpts[K] extends boolean ? K : never }[keyof DfpOpts]

export function DeltaFlowDialog({ open, onClose, symbol, tf, tz }: { open: boolean; onClose: () => void; symbol: string; tf: string; tz: string }) {
  const o = prefs.use((p) => p.dfp)
  const num = (label: string, k: keyof typeof DFP_LIMITS) => (
    <Row label={label}><Num label={label} value={o[k]} limits={DFP_LIMITS[k]} onCommit={(n) => setDfp({ [k]: n })} /></Row>
  )
  const color = (label: string, k: 'flowColor' | 'upColor' | 'downColor' | 'levelColor' | 'rangeVaColor' | 'rangePocColor') => (
    <ColorButton label={label} value={o[k]} onChange={(c) => setDfp({ [k]: c })} />
  )
  const check = (label: string, k: Flag, title?: string) => <Check label={label} on={o[k]} set={(on) => setDfp({ [k]: on })} title={title} />
  return (
    <ProfileDialog open={open} id="dfp" title="Delta Flow Profile" vis={o.vis} onVis={(vis) => setDfp({ vis })} onClose={onClose}
      onReset={() => setDfp({ ...DFP_DEFAULTS, on: o.on, vis: undefined })}
      inputs={<>
        <Row label={check('Money Flow Profile', 'money')}>{color('Money flow colour', 'flowColor')}</Row>
        {check('Delta Profile', 'delta', 'Net buying or selling per row, estimated from each candle, not from real trades')}
        <Row label="Polarity Method">
          <Select aria-label="Polarity method" value={o.polarity} onChange={(v) => setDfp({ polarity: v as Polarity })}
            options={[{ value: 'bar', label: 'Bar Polarity' }, { value: 'pressure', label: 'Bar Buying/Selling Pressure' }]} />
          {color('Buying colour', 'upColor')}{color('Selling colour', 'downColor')}
        </Row>
        <Row label={check('Level of Significance', 'levelOn', 'On the Style tab, Developing needs Polylines, Level needs Lines and Row needs Boxes')}>
          <Select aria-label="Level of significance" value={o.level} onChange={(v) => setDfp({ level: v as Level })}
            options={[{ value: 'developing', label: 'Developing' }, { value: 'level', label: 'Level' }, { value: 'row', label: 'Row' }]} />
          {color('Level colour', 'levelColor')}
        </Row>
        {num('Lookback Length / Fixed Range', 'lookback')}
        {num('Number of Rows', 'rows')}
        {num('Profile Width %', 'width')}
        {num('Profile Horizontal Offset', 'offset')}
        <Row label="Profile Text">
          <Select aria-label="Profile text" value={o.text} onChange={(v) => setDfp({ text: v as RowText })}
            options={[{ value: 'auto', label: 'Auto' }, { value: 'tiny', label: 'Tiny' }, { value: 'small', label: 'Small' }, { value: 'none', label: 'None' }]} />
          {check('Currency', 'currency')}
        </Row>
        <Row label={check('Profile Price Levels', 'priceLevels', 'Needs Pane labels (Style tab)')}>
          <Select aria-label="Price level size" value={o.priceSize} onChange={(v) => setDfp({ priceSize: v as LabelSize })}
            options={[{ value: 'tiny', label: 'Tiny' }, { value: 'small', label: 'Small' }, { value: 'normal', label: 'Normal' }]} />
        </Row>
        <Row label="Range Profile Side">
          <Select aria-label="Range profile side" value={o.rangeSide} onChange={(v) => setDfp({ rangeSide: v as DfpOpts['rangeSide'] })}
            options={[{ value: 'right', label: 'Right' }, { value: 'left', label: 'Left' }]} />
        </Row>
        {num('Range Profile Width %', 'rangeWidth')}
        <Row label={check('Range Value Area %', 'rangeVaOn', 'Its rows bright, the rest dim, with a line at its high and low')}>
          <Num label="Range value area %" value={o.rangeVa} limits={DFP_LIMITS.rangeVa} onCommit={(n) => setDfp({ rangeVa: n })} />
          {color('Value area line colour', 'rangeVaColor')}
        </Row>
        <Row label="Range POC Line">{color('Range POC line colour', 'rangePocColor')}</Row>
        <RangeRow symbol={symbol} tf={tf} tz={tz} onClose={onClose} />
      </>}
      style={<>
        {check('Boxes', 'boxes')}
        {check('Pane labels', 'labels')}
        {check('Lines', 'lines')}
        {check('Polylines', 'polylines')}
        {check('Inputs in status line', 'statusInputs')}
      </>} />
  )
}
