// A drawing's settings, laid out like TradingView's dialogs (Rassam's screenshots, 2026-11-27): the tool's name (rename
// with the pencil), tabs Style / Text / Coordinates / Visibility (the position: Inputs / Style), Template on the left of the
// footer, Cancel and Ok on the right. Every change shows on the chart at once; Cancel puts the drawing back as it was.
// The position box edits the trade plan draft (entry, stop, target), the same values as dragging it. Nothing is sent.
import { Pencil, X } from 'lucide-react'
import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from 'react'
import { Select } from '../components/Select'
import { fmtNum, marketOf, priceDecimals, typedNumber } from '../lib/format'
import { getState, setPlan, useStore } from '../lib/store'
import { Dialog } from './Dialog'
import { ColorButton, LineButton, TemplateMenu } from './DrawControls'
import {
  CAPS, ELLIOTT_DEGREES, FONT_SIZES, isElliott, isFibLike, isNote, isPattern, isPitchfork, isVolumeProfile, ruleOf, UNIT_RANGE, UNITS, type HAlign, type Style, type StyleKey, type Unit, type VAlign, type Vis, type VisRule,
} from './drawstyle'
import {
  closeEditor, draw, findDrawing, POSITION, positionUnits, posStyle, setPosStyle, setStyle, styleKey, styleOf, updateDrawing, type Anchor, type Drawing, type EditTab,
} from './drawings'
import { freePrice, logicalOfTime, timeOfLogical } from './geometry'
import { pickImage, planText } from './input'
import { idxTick } from './paperlayer'
import { chartBars } from './primitive'
import { SHAPE_LABEL } from './shapes'

const TITLE: Record<StyleKey, string> = {
  ...SHAPE_LABEL,
  trend: 'Trendline', hline: 'Horizontal line', ray: 'Ray', hray: 'Horizontal ray', rect: 'Rectangle', circle: 'Circle', fib: 'Fib retracement',
  channel: 'Parallel channel', path: 'Path', brush: 'Brush', elliott5: 'Elliott impulse wave', elliottabc: 'Elliott correction wave', text: 'Text',
  prange: 'Price range', emoji: 'Icon', long: 'Long position', short: 'Short position',
  xabcd: 'XABCD pattern', cypher: 'Cypher pattern', hs: 'Head and shoulders', abcd: 'ABCD pattern', tripattern: 'Triangle pattern',
  threedrives: 'Three drives pattern', elliotttri: 'Elliott triangle wave', elliottwxy: 'Elliott double combo wave',
  elliottwxyxz: 'Elliott triple combo wave', cyclic: 'Cyclic lines', timecycles: 'Time cycles', sine: 'Sine line',
  trendangle: 'Trend angle', vline: 'Vertical line', crossline: 'Cross line', regression: 'Regression trend', flatbottom: 'Flat top/bottom',
  disjoint: 'Disjoint channel', pitchfork: 'Pitchfork', schiff: 'Schiff pitchfork', modschiff: 'Modified Schiff pitchfork', insidepf: 'Inside pitchfork',
}
const TAB_LABEL: Record<EditTab, string> = { inputs: 'Inputs', style: 'Style', text: 'Text', coords: 'Coordinates', vis: 'Visibility' }
const UNIT_LABEL: Record<Unit, string> = { ticks: 'Ticks', seconds: 'Seconds', minutes: 'Minutes', hours: 'Hours', days: 'Days', weeks: 'Weeks', months: 'Months', ranges: 'Ranges' }
const H: [HAlign, string][] = [['left', 'Left'], ['center', 'Center'], ['right', 'Right']]
const V: [VAlign, string][] = [['top', 'Top'], ['middle', 'Middle'], ['bottom', 'Bottom']]

// ── small parts ──────────────────────────────────────────────────────────────

const Row = ({ label, children }: { label: ReactNode; children: ReactNode }) => (
  <div className="dw-row"><span className="dw-lbl">{label}</span><div className="dw-ctl">{children}</div></div>
)
const Check = ({ label, checked, onChange }: { label: string; checked: boolean; onChange: (v: boolean) => void }) => (
  <label className="dfp-check"><input type="checkbox" checked={checked} onChange={(e) => onChange(e.target.checked)} />{label}</label>
)
function Sel<T extends string | number>({ label, value, options, onChange }: { label: string; value: T; options: [T, string][]; onChange: (v: T) => void }) {
  return (
    <Select className="dw-sel" aria-label={label} value={String(value)} options={options.map(([v, l]) => ({ value: String(v), label: l }))}
      onChange={(s) => onChange(options.find(([v]) => String(v) === s)![0])} />
  )
}
const Toggle = ({ label, on, onChange, children }: { label: string; on: boolean; onChange: (v: boolean) => void; children: ReactNode }) => (
  <button type="button" className="tb-btn dw-tog" aria-label={label} title={label} aria-pressed={on} onClick={() => onChange(!on)}>{children}</button>
)
/** A number that applies on blur or Enter, so a half-typed "1." never jumps the drawing. */
function NumField({ value, onCommit, label, step = 'any', min, max, className }: {
  value: number; onCommit: (v: number) => void; label: string; step?: number | 'any'; min?: number; max?: number; className?: string
}) {
  const [text, setText] = useState(String(value))
  useEffect(() => { setText(String(value)) }, [value])
  const commit = () => { const n = Number(text); if (!text.trim() || !Number.isFinite(n)) setText(String(value)); else if (n !== value) onCommit(n) } // only passing through a field changes nothing
  return (
    <input className={'input num ' + (className ?? '')} type="number" inputMode="decimal" aria-label={label} step={step} min={min} max={max} value={text}
      onChange={(e) => setText(e.target.value)} onBlur={commit} onKeyDown={(e) => { if (e.key === 'Enter') commit() }} />
  )
}
const sizes: [number, string][] = FONT_SIZES.map((s) => [s, String(s)])
const EXTEND: [Style['extend'], string][] = [['none', "Don't extend"], ['left', 'Extend left'], ['right', 'Extend right'], ['both', 'Extend both']]
const ENDS: [Style['leftEnd'], string][] = [['normal', 'Normal'], ['arrow', 'Arrow']]

function Line({ label, st, set }: { label: string; st: Style; set: (p: Partial<Style>) => void }) {
  return (
    <Row label={label}>
      <ColorButton label={`${label} colour`} value={st.color} onChange={(c) => set({ color: c })} />
      <LineButton label={label} width={st.width} dash={st.dash} onChange={(p) => set(p)} />
    </Row>
  )
}
function FontRow({ label, st, set }: { label: string; st: Style; set: (p: Partial<Style>) => void }) {
  return (
    <Row label={label}>
      <ColorButton label={`${label} colour`} value={st.textColor} onChange={(c) => set({ textColor: c })} />
      <Sel label="Font size" value={st.fontSize} options={sizes} onChange={(v) => set({ fontSize: v })} />
      <Toggle label="Bold" on={st.bold} onChange={(v) => set({ bold: v })}><b>B</b></Toggle>
      <Toggle label="Italic" on={st.italic} onChange={(v) => set({ italic: v })}><i>I</i></Toggle>
    </Row>
  )
}

// ── the shell: title, tabs with the sliding underline, footer ───────────────

function Shell({ title, onRename, tabs, tab, footLeft, children }: {
  title: string; onRename: ((name: string) => void) | null; tabs: EditTab[]; tab: EditTab; footLeft: ReactNode; children: ReactNode
}) {
  const [renaming, setRenaming] = useState(false)
  const [name, setName] = useState(title)
  const refs = useRef<Partial<Record<EditTab, HTMLButtonElement | null>>>({})
  const [ink, setInk] = useState({ left: 0, width: 0 })
  useLayoutEffect(() => {
    const measure = () => { const b = refs.current[tab]; if (b) setInk({ left: b.offsetLeft, width: b.offsetWidth }) }
    measure()
    const raf = requestAnimationFrame(measure) // on first open the <dialog> is shown after this runs, so measure again
    return () => cancelAnimationFrame(raf)
  }, [tab, tabs.length])
  const go = (t: EditTab) => { const e = draw.get().edit; if (e) draw.set({ edit: { ...e, tab: t } }) }
  const arrow = (dir: 1 | -1) => { const i = tabs.indexOf(tab), next = tabs[(i + dir + tabs.length) % tabs.length]; go(next); refs.current[next]?.focus() }
  return (
    // keys stay in the dialog: Delete or a chart shortcut must not reach the chart behind it
    <form className="dw-box" onKeyDown={(e) => e.stopPropagation()} onSubmit={(e) => { e.preventDefault(); (document.activeElement as HTMLElement | null)?.blur(); closeEditor(true) }}>
      <header className="dw-head">
        {renaming && onRename ? (
          <input className="input dw-name" autoFocus aria-label="Drawing name" maxLength={80} value={name} onChange={(e) => setName(e.target.value)}
            onBlur={() => { onRename(name); setRenaming(false) }} onKeyDown={(e) => { if (e.key === 'Enter') { e.preventDefault(); onRename(name); setRenaming(false) } }} />
        ) : <h2 className="dw-title">{title}</h2>}
        {onRename && !renaming && (
          <button type="button" className="tb-btn dw-hbtn" aria-label="Rename" title="Rename" onClick={() => { setName(title); setRenaming(true) }}><Pencil size={16} aria-hidden="true" /></button>
        )}
        <button type="button" className="tb-btn dw-hbtn dw-close" aria-label="Close (cancel changes)" title="Close" onClick={() => closeEditor(false)}><X size={18} aria-hidden="true" /></button>
      </header>
      <div className="dw-tabs" role="tablist" aria-label="Settings">
        {tabs.map((t) => (
          <button key={t} ref={(el) => { refs.current[t] = el }} type="button" role="tab" id={`dw-tab-${t}`} aria-controls="dw-panel" aria-selected={t === tab} tabIndex={t === tab ? 0 : -1}
            onClick={() => go(t)} onKeyDown={(e) => { if (e.key === 'ArrowRight') { e.preventDefault(); arrow(1) } else if (e.key === 'ArrowLeft') { e.preventDefault(); arrow(-1) } }}>
            {TAB_LABEL[t]}
          </button>
        ))}
        <span className="dw-ink" style={{ transform: `translateX(${ink.left}px)`, width: ink.width }} aria-hidden="true" />
      </div>
      <div className="dw-panel" role="tabpanel" id="dw-panel" aria-labelledby={`dw-tab-${tab}`}>{children}</div>
      <footer className="dw-foot">
        {footLeft}
        <span className="dw-grow" />
        <button type="button" className="btn btn-quiet btn-sm" onClick={() => closeEditor(false)}>Cancel</button>
        <button type="submit" className="btn btn-primary btn-sm">Ok</button>
      </footer>
    </form>
  )
}

export function DrawingDialog() {
  const edit = draw.use((s) => s.edit)
  draw.use((s) => s.drawings) // re-render on every change, so the controls show what the chart shows
  draw.use((s) => s.pos)
  const symbol = useStore((s) => s.symbol)
  useStore((s) => s.plans)
  const d = edit && edit.id !== POSITION ? findDrawing(edit.id, symbol) : null
  const isPos = edit?.id === POSITION
  const open = !!edit && (!!d || isPos)
  const onClose = () => { if (draw.get().edit) closeEditor(false) } // Esc or the backdrop: Cancel
  return (
    <Dialog open={open} onClose={onClose} label={d ? `${d.name ?? TITLE[styleKey(d)]} settings` : 'Position settings'} className="dw-dlg">
      {d && edit ? <DrawingBody d={d} tab={edit.tab} /> : isPos && edit ? <PositionBody tab={edit.tab} /> : null}
    </Dialog>
  )
}

// ── a drawing ────────────────────────────────────────────────────────────────

function DrawingBody({ d, tab }: { d: Drawing; tab: EditTab }) {
  const k = styleKey(d), st = styleOf(d), caps = CAPS(k)
  const sym = getState().symbol
  const set = (p: Partial<Style>) => setStyle(d.id, p)
  const upd = (p: Partial<Drawing>) => updateDrawing(sym, d.id, p)
  const inputs = isVolumeProfile(k) || k === 'avwap' // TradingView puts a profile's rows and value area, and the VWAP's bands, on Inputs
  const tabs = ([inputs ? 'inputs' : null, k !== 'text' && k !== 'emoji' ? 'style' : null, caps.text ? 'text' : null, caps.coords ? 'coords' : null, 'vis'] as (EditTab | null)[]).filter((t): t is EditTab => t !== null)
  const cur = tabs.includes(tab) ? tab : tabs[0]
  return (
    <Shell title={d.name ?? TITLE[k]} onRename={(n) => upd({ name: n.trim() || undefined })} tabs={tabs} tab={cur}
      footLeft={<TemplateMenu k={k} current={st} text={d.text} apply={(style, text) => upd({ style, ...(text ? { text } : {}) })} />}>
      {cur === 'inputs' && <InputsTab k={k} st={st} set={set} />}
      {cur === 'style' && <StyleTab k={k} st={st} set={set} />}
      {cur === 'style' && k === 'image' && (
        <Row label="Picture">
          <button type="button" className="btn btn-quiet btn-sm" onClick={() => void pickImage().then((src) => { if (src) upd({ src }) })}>{d.src ? 'Change image' : 'Choose image'}</button>
          <span className="mute">kept on this computer, up to about 300 KB</span>
        </Row>
      )}
      {cur === 'text' && (
        <>
          <FontRow label="Text" st={st} set={set} />
          <textarea className="input dw-text" placeholder={k === 'post' ? 'Paste the post link (x.com/…)' : k === 'table' ? 'One row per line, cells split by |' : 'Add text'} aria-label="Text" rows={4} maxLength={2000}
            value={d.text ?? ''} onChange={(e) => upd({ text: e.target.value || undefined })} />
          {k === 'idea' && <IdeaFromPlan onText={(text) => upd({ text })} />}
          {(k === 'trend' || k === 'ray' || k === 'hray' || k === 'hline' || k === 'rect' || k === 'channel' || k === 'arrow') && (
            <Row label="Text alignment">
              <Sel label="Vertical alignment" value={st.vAlign} options={k === 'rect' ? [['middle', 'Inside'], ['top', 'Top'], ['bottom', 'Bottom']] : V} onChange={(v) => set({ vAlign: v })} />
              <Sel label="Horizontal alignment" value={st.hAlign} options={H} onChange={(v) => set({ hAlign: v })} />
            </Row>
          )}
        </>
      )}
      {cur === 'coords' && <CoordsTab d={d} />}
      {cur === 'vis' && <VisTab vis={d.vis} onChange={(vis) => upd({ vis })} />}
    </Shell>
  )
}

/** The Idea card can carry this symbol's trade plan thesis (the plan draft in the Trade plan panel), if it has one. */
function IdeaFromPlan({ onText }: { onText: (t: string) => void }) {
  const plan = useStore((s) => s.plans[s.symbol])
  const thesis = plan?.thesis?.trim()
  if (!thesis) return <p className="mute">No plan thesis for this symbol yet: the card keeps its own note.</p>
  return <button type="button" className="btn btn-quiet btn-sm" onClick={() => onText(`${plan!.side === 'short' ? 'Short' : 'Long'}: ${thesis}`)}>Use the plan's thesis</button>
}

/** A level list: on/off, value and colour per level (fibs, fans, Gann, VWAP bands). */
function Levels({ st, set, label = 'Level' }: { st: Style; set: (p: Partial<Style>) => void; label?: string }) {
  const lv = (i: number, p: Partial<Style['levels'][number]>) => set({ levels: st.levels.map((l, j) => (j === i ? { ...l, ...p } : l)) })
  return (
    <div className="dw-levels">
      {st.levels.map((l, i) => (
        <div key={i} className="dw-level" data-off={l.on ? undefined : ''}>
          <input type="checkbox" aria-label={`${label} ${l.v}`} checked={l.on} onChange={(e) => lv(i, { on: e.target.checked })} />
          <NumField label={`${label} ${i + 1} value`} value={l.v} onCommit={(v) => lv(i, { v })} className="dw-lv" />
          <ColorButton label={`${label} ${l.v} colour`} value={l.color} onChange={(c) => lv(i, { color: c })} />
        </div>
      ))}
    </div>
  )
}
const Opacity = ({ st, set, label = 'Background' }: { st: Style; set: (p: Partial<Style>) => void; label?: string }) => (
  <Row label={<Check label={label} checked={st.fill} onChange={(v) => set({ fill: v })} />}>
    <input type="range" min={0} max={100} aria-label={`${label} opacity`} value={Math.round(st.bgAlpha * 100)} onChange={(e) => set({ bgAlpha: Number(e.target.value) / 100 })} />
  </Row>
)

/** Inputs: a volume profile's rows and value area (TradingView's Volume Profile inputs), the VWAP's band multipliers. */
function InputsTab({ k, st, set }: { k: StyleKey; st: Style; set: (p: Partial<Style>) => void }) {
  if (k === 'avwap') return <><p className="mute">Source hlc3, from the anchor bar to the last bar. Bands: standard deviations of price, volume weighted.</p><Levels st={st} set={set} label="Bands multiplier" /></>
  return (
    <>
      <Row label="Rows"><NumField label="Rows" step={1} min={2} max={400} value={st.rows} onCommit={(v) => set({ rows: Math.max(2, Math.min(400, Math.round(v))) })} /></Row>
      <Row label="Value area volume %"><NumField label="Value area volume" min={10} max={100} value={st.va} onCommit={(v) => set({ va: Math.max(10, Math.min(100, v)) })} /></Row>
      <p className="mute">{k === 'avp' ? 'From the anchor bar to the last bar.' : 'Over the bars between the two points.'} Each bar's volume is spread over the rows its range touches.</p>
    </>
  )
}

function StyleTab({ k, st, set }: { k: StyleKey; st: Style; set: (p: Partial<Style>) => void }) {
  if (isFibLike(k)) return <FibStyle k={k} st={st} set={set} />
  if (k === 'fibfan') return <><Levels st={st} set={set} /><Row label="Grid"><ColorButton label="Grid colour" value={st.midColor} onChange={(c) => set({ midColor: c })} /></Row><Opacity st={st} set={set} /><Check label="Reverse" checked={st.reverse} onChange={(v) => set({ reverse: v })} /></>
  if (k === 'pitchfan') return <PitchStyle st={st} set={set} />
  if (k.startsWith('gann')) {
    return (
      <>
        <Levels st={st} set={set} label={k === 'gannfan' ? 'Angle' : 'Level'} />
        {k !== 'gannfan' && <Row label="Grid"><ColorButton label="Grid colour" value={st.midColor} onChange={(c) => set({ midColor: c })} /></Row>}
        <Opacity st={st} set={set} />
        <Check label="Labels" checked={st.levelLabels} onChange={(v) => set({ levelLabels: v })} />
      </>
    )
  }
  if (k === 'avwap') return <><Line label="VWAP" st={st} set={set} /><Opacity st={st} set={set} label="Fill bands" /></>
  if (isVolumeProfile(k)) {
    return (
      <>
        <Row label="Value area up"><ColorButton label="Up volume colour" value={st.upColor} onChange={(c) => set({ upColor: c })} /></Row>
        <Row label="Value area down"><ColorButton label="Down volume colour" value={st.downColor} onChange={(c) => set({ downColor: c })} /></Row>
        <Row label="Width (% of box)"><NumField label="Row width" min={5} max={100} value={st.rowWidth} onCommit={(v) => set({ rowWidth: Math.max(5, Math.min(100, v)) })} /></Row>
        <Line label="POC" st={st} set={set} />
        <Check label="POC price label" checked={st.prices} onChange={(v) => set({ prices: v })} />
        <Check label="Range background" checked={st.fill} onChange={(v) => set({ fill: v })} />
      </>
    )
  }
  if (k === 'barspattern' || k === 'ghostfeed') return <><Line label="Candles" st={st} set={set} /><Row label="Opacity"><input type="range" min={5} max={100} aria-label="Opacity" value={Math.round(st.bgAlpha * 100)} onChange={(e) => set({ bgAlpha: Number(e.target.value) / 100 })} /></Row></>
  if ((isNote(k) && k !== 'arrowmarker') || k === 'pricenote' || k === 'pricelabel') {
    return (
      <>
        <Row label={k === 'note' || k === 'pin' || k === 'flagmark' ? 'Marker' : 'Border'}><ColorButton label="Marker colour" value={st.color} onChange={(c) => set({ color: c })} /></Row>
        <Row label={<Check label="Background" checked={st.fill} onChange={(v) => set({ fill: v })} />}><ColorButton label="Background colour" value={st.fillColor} onChange={(c) => set({ fillColor: c })} /></Row>
      </>
    )
  }
  if (k === 'image') return <Row label={<Check label="Border" checked={st.fill} onChange={(v) => set({ fill: v })} />}><ColorButton label="Border colour" value={st.color} onChange={(c) => set({ color: c })} /></Row>
  if (k === 'fibspiral' || k === 'highlighter' || k === 'arrowmarker' || k === 'arrowup' || k === 'arrowdown') return <Line label={k === 'highlighter' ? 'Marker' : 'Line'} st={st} set={set} />
  const ends = (
    <>
      <Sel label="Left end" value={st.leftEnd} options={ENDS} onChange={(v) => set({ leftEnd: v })} />
      {k !== 'ray' && <Sel label="Right end" value={st.rightEnd} options={ENDS} onChange={(v) => set({ rightEnd: v })} />}
    </>
  )
  const extend = <Row label="Extend"><Sel label="Extend" value={st.extend} options={EXTEND} onChange={(v) => set({ extend: v })} /></Row>
  const background = (
    <Row label={<Check label="Background" checked={st.fill} onChange={(v) => set({ fill: v })} />}>
      <ColorButton label="Background colour" value={st.fillColor} onChange={(c) => set({ fillColor: c })} />
    </Row>
  )
  if (k === 'trend' || k === 'ray') {
    return (
      <>
        <Row label="Line">
          <ColorButton label="Line colour" value={st.color} onChange={(c) => set({ color: c })} />
          <LineButton width={st.width} dash={st.dash} onChange={(p) => set(p)} />
          {ends}
        </Row>
        {k === 'trend' && extend}
        <Check label="Middle point" checked={st.middle} onChange={(v) => set({ middle: v })} />
        <Check label="Price labels" checked={st.prices} onChange={(v) => set({ prices: v })} />
        {k === 'trend' && (
          <>
            <h3 className="dw-sec">Info</h3>
            <Row label="Stats"><Sel label="Stats" value={st.stats} options={[['hidden', 'Hidden'], ['compact', 'Compact'], ['values', 'Values']]} onChange={(v) => set({ stats: v })} /></Row>
            <Row label="Stats position"><Sel label="Stats position" value={st.statsPos} options={H} onChange={(v) => set({ statsPos: v })} /></Row>
            <Check label="Always show stats" checked={st.statsAlways} onChange={(v) => set({ statsAlways: v })} />
          </>
        )}
      </>
    )
  }
  if (k === 'hline' || k === 'hray') return <><Line label="Line" st={st} set={set} />{k === 'hline' && <Check label="Price label" checked={st.prices} onChange={(v) => set({ prices: v })} />}</>
  if (k === 'rect') {
    return (
      <>
        {extend}
        <Line label="Border" st={st} set={set} />
        <Row label={<Check label="Middle line" checked={st.middle} onChange={(v) => set({ middle: v })} />}>
          <ColorButton label="Middle line colour" value={st.midColor} onChange={(c) => set({ midColor: c })} />
          <LineButton label="Middle line" width={st.midWidth} dash={st.midDash} onChange={(p) => set({ ...(p.width ? { midWidth: p.width } : {}), ...(p.dash ? { midDash: p.dash } : {}) })} />
        </Row>
        {background}
      </>
    )
  }
  if (k === 'channel') return <>{extend}<Line label="Lines" st={st} set={set} />{background}</>
  if (k === 'circle' || k === 'prange' || k === 'forecast' || k === 'sector' || k === 'daterange' || k === 'dprange' || k === 'rotrect' || k === 'ellipse' || k === 'polyline' || k === 'triangle' || k === 'arc') return <><Line label={k === 'circle' ? 'Border' : 'Line'} st={st} set={set} />{background}</>
  if (isElliott(k)) { // TradingView's: Degree, the line, Show wave (the zigzag; off leaves only the labels)
    return (
      <>
        <Row label="Degree"><Sel label="Degree" value={st.degree} options={ELLIOTT_DEGREES.map((d, i) => [i, d.name] as [number, string])} onChange={(v) => set({ degree: v })} /></Row>
        <Line label="Line" st={st} set={set} />
        <Check label="Show wave" checked={st.wave} onChange={(v) => set({ wave: v })} />
      </>
    )
  }
  if (isPattern(k)) return <><FontRow label="Label" st={st} set={set} /><Line label="Border" st={st} set={set} />{CAPS(k).fill && background}</>
  if (k === 'cyclic' || k === 'sine' || k === 'trendangle') return <Line label="Line" st={st} set={set} />
  if (k === 'vline' || k === 'crossline') return <><Line label="Line" st={st} set={set} /><Check label={k === 'vline' ? 'Time label' : 'Price and time labels'} checked={st.prices} onChange={(v) => set({ prices: v })} /></>
  if (k === 'flatbottom' || k === 'disjoint') return <><Line label="Line" st={st} set={set} />{background}</>
  if (k === 'regression') {
    const mid = (p: { width?: number; dash?: Style['dash'] }) => set({ ...(p.width ? { midWidth: p.width } : {}), ...(p.dash ? { midDash: p.dash } : {}) })
    return (
      <>
        <Row label={<Check label="Upper deviation" checked={st.useUp} onChange={(v) => set({ useUp: v })} />}>
          <NumField label="Upper deviation" value={st.devUp} min={0} max={50} step={0.1} onCommit={(v) => set({ devUp: Math.max(0, Math.min(50, v)) })} />
        </Row>
        <Row label={<Check label="Lower deviation" checked={st.useLow} onChange={(v) => set({ useLow: v })} />}>
          <NumField label="Lower deviation" value={st.devLow} min={-50} max={0} step={0.1} onCommit={(v) => set({ devLow: Math.min(0, Math.max(-50, v)) })} />
        </Row>
        <Row label="Base line">
          <ColorButton label="Base line colour" value={st.midColor} onChange={(c) => set({ midColor: c })} />
          <LineButton label="Base line" width={st.midWidth} dash={st.midDash} onChange={mid} />
        </Row>
        <Line label="Up and down lines" st={st} set={set} />
        {extend}
        <Check label="Pearson's R" checked={st.pearson} onChange={(v) => set({ pearson: v })} />
      </>
    )
  }
  if (isPitchfork(k)) return <PitchStyle st={st} set={set} />
  if (k === 'timecycles') return <><Line label="Line" st={st} set={set} />{background}</>
  if (k === 'path' || k === 'brush' || k === 'arrow' || k === 'curve' || k === 'doublecurve') {
    return (
      <>
        <Row label="Line">
          <ColorButton label="Line colour" value={st.color} onChange={(c) => set({ color: c })} />
          <LineButton width={st.width} dash={st.dash} onChange={(p) => set(p)} />
          {ends}
        </Row>
        {(k === 'curve' || k === 'doublecurve') && background}
        {k === 'arrow' && extend}
      </>
    )
  }
  return null
}

/** TradingView's pitchfork Style tab: the median, the levels (each on/off, its value and colour), background, extend. */
function PitchStyle({ st, set }: { st: Style; set: (p: Partial<Style>) => void }) {
  const lv = (i: number, p: Partial<Style['levels'][number]>) => set({ levels: st.levels.map((l, j) => (j === i ? { ...l, ...p } : l)) })
  return (
    <>
      <Row label="Median">
        <ColorButton label="Median colour" value={st.midColor} onChange={(c) => set({ midColor: c })} />
        <LineButton label="Median" width={st.midWidth} dash={st.midDash} onChange={(p) => set({ ...(p.width ? { midWidth: p.width } : {}), ...(p.dash ? { midDash: p.dash } : {}) })} />
      </Row>
      <div className="dw-levels">
        {st.levels.map((l, i) => (
          <div key={i} className="dw-level" data-off={l.on ? undefined : ''}>
            <input type="checkbox" aria-label={`Level ${l.v}`} checked={l.on} onChange={(e) => lv(i, { on: e.target.checked })} />
            <NumField label={`Level ${i + 1} value`} value={l.v} onCommit={(v) => lv(i, { v })} className="dw-lv" />
            <ColorButton label={`Level ${l.v} colour`} value={l.color} onChange={(c) => lv(i, { color: c })} />
          </div>
        ))}
      </div>
      <Row label={<Check label="Background" checked={st.fill} onChange={(v) => set({ fill: v })} />}>
        <input type="range" min={0} max={100} aria-label="Background opacity" value={Math.round(st.bgAlpha * 100)} onChange={(e) => set({ bgAlpha: Number(e.target.value) / 100 })} />
      </Row>
      <Check label="Extend lines" checked={st.extend !== 'none'} onChange={(v) => set({ extend: v ? 'both' : 'none' })} />
    </>
  )
}

/** TradingView's fib Style tab; the time-based and round fibs leave out what they have no use for (prices, extend, log). */
function FibStyle({ k, st, set }: { k: StyleKey; st: Style; set: (p: Partial<Style>) => void }) {
  const priced = k === 'fib' || k === 'fibext' // a channel's levels slope: they have no one price
  const lv = (i: number, p: Partial<Style['levels'][number]>) => set({ levels: st.levels.map((l, j) => (j === i ? { ...l, ...p } : l)) })
  const first = st.levels.find((l) => l.on)?.color ?? st.color
  return (
    <>
      <Row label={<Check label="Trend line" checked={st.trend} onChange={(v) => set({ trend: v })} />}>
        <ColorButton label="Trend line colour" value={st.trendColor} onChange={(c) => set({ trendColor: c })} />
        <LineButton label="Trend line" width={st.trendWidth} dash={st.trendDash} onChange={(p) => set({ ...(p.width ? { trendWidth: p.width } : {}), ...(p.dash ? { trendDash: p.dash } : {}) })} />
      </Row>
      <Row label="Levels line">
        <LineButton parts="width" label="Levels line width" width={st.width} dash={st.dash} onChange={(p) => set(p)} />
        <LineButton parts="dash" label="Levels line style" width={st.width} dash={st.dash} onChange={(p) => set(p)} />
      </Row>
      {(priced || k === 'fibchannel') && <Row label="Extend"><Sel label="Extend" value={st.extend} options={EXTEND} onChange={(v) => set({ extend: v })} /></Row>}
      <div className="dw-levels">
        {st.levels.map((l, i) => (
          <div key={i} className="dw-level" data-off={l.on ? undefined : ''}>
            <input type="checkbox" aria-label={`Level ${l.v}`} checked={l.on} onChange={(e) => lv(i, { on: e.target.checked })} />
            <NumField label={`Level ${i + 1} value`} value={l.v} onCommit={(v) => lv(i, { v })} className="dw-lv" />
            <ColorButton label={`Level ${l.v} colour`} value={l.color} onChange={(c) => lv(i, { color: c })} />
          </div>
        ))}
      </div>
      <Row label="Use one color">
        <ColorButton label="One colour for all levels" value={first} chip="linear-gradient(135deg, #F23645 50%, #089981 50%)"
          onChange={(c) => set({ levels: st.levels.map((l) => ({ ...l, color: c })) })} />
      </Row>
      <Row label={<Check label="Background" checked={st.fill} onChange={(v) => set({ fill: v })} />}>
        <input type="range" min={0} max={100} aria-label="Background opacity" value={Math.round(st.bgAlpha * 100)} onChange={(e) => set({ bgAlpha: Number(e.target.value) / 100 })} />
      </Row>
      {k === 'fib' && <Check label="Reverse" checked={st.reverse} onChange={(v) => set({ reverse: v })} />}
      {priced && <Check label="Prices" checked={st.prices} onChange={(v) => set({ prices: v })} />}
      <Row label={<Check label="Levels" checked={st.levelLabels} onChange={(v) => set({ levelLabels: v })} />}>
        <Sel label="Levels as" value={st.levelMode} options={[['values', 'Values'], ['percents', 'Percents']]} onChange={(v) => set({ levelMode: v })} />
      </Row>
      {priced && (
        <Row label="Labels">
          <Sel label="Labels horizontal" value={st.hAlign} options={H} onChange={(v) => set({ hAlign: v })} />
          <Sel label="Labels vertical" value={st.vAlign} options={V} onChange={(v) => set({ vAlign: v })} />
        </Row>
      )}
      <Row label="Font size"><Sel label="Font size" value={st.fontSize} options={sizes} onChange={(v) => set({ fontSize: v })} /></Row>
      {k === 'fib' && <Check label="Fib levels based on log scale" checked={st.log} onChange={(v) => set({ log: v })} />}
    </>
  )
}

/** Each point's price and bar index: 0 is the last bar, negative bars back, positive bars into the future. */
function CoordsTab({ d }: { d: Drawing }) {
  const sym = getState().symbol, c = chartBars.candles()
  const anchors: Anchor[] = d.kind === 'trend' ? [d.a, d.b] : d.kind === 'shape' ? d.pts : []
  const barOf = (t: number) => (c.length ? Math.round(logicalOfTime(c, t) - (c.length - 1)) : 0)
  const move = (i: number, a: Anchor) => {
    if (d.kind === 'trend') updateDrawing(sym, d.id, i === 0 ? { a } : { b: a })
    else if (d.kind === 'shape') updateDrawing(sym, d.id, { pts: d.pts.map((p, j) => (j === i ? a : p)) })
  }
  if (d.kind === 'hline') return <Row label="Price"><NumField label="Price" value={d.p} onCommit={(v) => updateDrawing(sym, d.id, { p: freePrice(v) })} /></Row>
  return (
    <>
      {anchors.map((a, i) => (
        <Row key={i} label={`#${i + 1} (price, bar)`}>
          <NumField label={`Point ${i + 1} price`} value={a.p} onCommit={(v) => move(i, { ...a, p: freePrice(v) })} />
          <NumField label={`Point ${i + 1} bar index`} step={1} value={barOf(a.t)} className="dw-bar-idx"
            onCommit={(v) => { if (c.length) move(i, { ...a, t: timeOfLogical(c, c.length - 1 + Math.round(v)) }) }} />
        </Row>
      ))}
    </>
  )
}

/** TradingView's Visibility tab: per unit a checkbox and, where it has one, a from–to range. Our 1m…30m are Minutes, 1h…4h Hours. */
export function VisTab({ vis, onChange }: { vis: Vis | undefined; onChange: (v: Vis | undefined) => void }) {
  const put = (u: Unit, r: VisRule) => {
    const next: Vis = { ...vis, [u]: r }
    const plain = UNITS.every((x) => { const q = ruleOf(next, x), full = UNIT_RANGE[x]; return q.on && (!full || (q.min === full[0] && q.max === full[1])) })
    onChange(plain ? undefined : next)
  }
  return (
    <div className="dw-vis">
      {UNITS.map((u) => {
        const r = ruleOf(vis, u), full = UNIT_RANGE[u]
        const lim = (v: number) => Math.max(full?.[0] ?? 0, Math.min(full?.[1] ?? 0, Math.round(v)))
        return (
          <div key={u} className="dw-vrow" data-off={r.on ? undefined : ''}>
            <Check label={UNIT_LABEL[u]} checked={r.on} onChange={(on) => put(u, { ...r, on })} />
            {full && (
              <>
                <NumField label={`${UNIT_LABEL[u]} from`} step={1} min={full[0]} max={full[1]} value={r.min} className="dw-vnum" onCommit={(v) => put(u, { ...r, min: Math.min(lim(v), r.max) })} />
                <div className="dw-dual">
                  <input type="range" min={full[0]} max={full[1]} value={r.min} aria-label={`${UNIT_LABEL[u]} from`} onChange={(e) => put(u, { ...r, min: Math.min(Number(e.target.value), r.max) })} />
                  <input type="range" min={full[0]} max={full[1]} value={r.max} aria-label={`${UNIT_LABEL[u]} to`} onChange={(e) => put(u, { ...r, max: Math.max(Number(e.target.value), r.min) })} />
                </div>
                <NumField label={`${UNIT_LABEL[u]} to`} step={1} min={full[0]} max={full[1]} value={r.max} className="dw-vnum" onCommit={(v) => put(u, { ...r, max: Math.max(lim(v), r.min) })} />
              </>
            )}
          </div>
        )
      })}
    </div>
  )
}

// ── the long / short position: the trade plan draft ─────────────────────────

const toNum = (v: string | undefined) => { const n = typedNumber(v); return n !== null && n > 0 ? n : null }

function PositionBody({ tab }: { tab: EditTab }) {
  const sym = getState().symbol
  const plan = useStore((s) => s.plans[sym])
  const side = plan?.side ?? 'long', st = posStyle(side), dir = side === 'long' ? 1 : -1
  const set = (p: Partial<Style>) => setPosStyle(side, p)
  const entry = toNum(plan?.entry), stop = toNum(plan?.stop), target = toNum(plan?.targets[0])
  const tick = marketOf(sym) === 'idx' ? idxTick(entry ?? 1) : 10 ** -priceDecimals(sym, entry ?? 1)
  const fmt = (v: number) => planText(sym, v)
  const ticks = (p: number | null) => (entry !== null && p !== null ? Math.round(Math.abs(p - entry) / tick) : 0)
  const setTarget = (p: number) => { if (p > 0) setPlan(sym, { targets: [fmt(p), ...(plan?.targets.slice(1) ?? [])] }) }
  const setStop = (p: number) => { if (p > 0) setPlan(sym, { stop: fmt(p) }) }
  const riskCash = st.riskMode === 'percent' ? (st.account * st.risk) / 100 : st.risk
  const qty = entry !== null && stop !== null && entry !== stop ? positionUnits(st, entry, stop) / (st.lot || 1) : null // the figure in the label on the chart
  const tabs: EditTab[] = ['inputs', 'style']
  const cur = tabs.includes(tab) ? tab : 'inputs'
  return (
    <Shell title={TITLE[side]} onRename={null} tabs={tabs} tab={cur}
      footLeft={<TemplateMenu k={side} current={st} apply={(style) => draw.set({ pos: { ...draw.get().pos, [side]: style ?? {} } })} />}>
      {cur === 'inputs' && (
        <>
          <Row label="Account size"><NumField label="Account size" value={st.account} min={0} onCommit={(v) => { if (v > 0) set({ account: v }) }} /></Row>
          <Row label="Lot size"><NumField label="Lot size" value={st.lot} min={0} onCommit={(v) => { if (v > 0) set({ lot: v }) }} /></Row>
          <Row label="Risk">
            <NumField label="Risk" value={st.risk} min={0} onCommit={(v) => { if (v > 0) set({ risk: v }) }} />
            <Sel label="Risk unit" value={st.riskMode} options={[['percent', '%'], ['money', 'Currency']]} onChange={(v) => set({ riskMode: v })} />
          </Row>
          <Row label="Entry price"><NumField label="Entry price" value={entry ?? 0} onCommit={(v) => { if (v > 0) setPlan(sym, { entry: fmt(v) }) }} /></Row>
          <Row label="Leverage"><NumField label="Leverage" value={st.leverage} min={0} onCommit={(v) => { if (v > 0) set({ leverage: v }) }} /></Row>
          <h3 className="dw-sec">Profit level</h3>
          <Row label="Ticks"><NumField label="Profit ticks" step={1} value={ticks(target)} onCommit={(v) => { if (entry !== null) setTarget(entry + dir * Math.abs(v) * tick) }} /></Row>
          <Row label="Price"><NumField label="Profit price" value={target ?? 0} onCommit={setTarget} /></Row>
          <h3 className="dw-sec">Stop level</h3>
          <Row label="Ticks"><NumField label="Stop ticks" step={1} value={ticks(stop)} onCommit={(v) => { if (entry !== null) setStop(entry - dir * Math.abs(v) * tick) }} /></Row>
          <Row label="Price"><NumField label="Stop price" value={stop ?? 0} onCommit={setStop} /></Row>
          <Row label="Quantity"><output className="num">{qty === null ? '—' : fmtNum(qty, qty >= 100 ? 0 : 3)}</output><span className="mute">risking up to {riskCash.toLocaleString()}, shown only; the plan's sizing and risk limits decide</span></Row>
        </>
      )}
      {cur === 'style' && (
        <>
          <Line label="Lines" st={st} set={set} />
          <Row label="Stop color"><ColorButton label="Stop colour" value={st.stopColor} onChange={(c) => set({ stopColor: c })} /></Row>
          <Row label="Target color"><ColorButton label="Target colour" value={st.targetColor} onChange={(c) => set({ targetColor: c })} /></Row>
          <Row label="Text">
            <ColorButton label="Text colour" value={st.textColor} onChange={(c) => set({ textColor: c })} />
            <Sel label="Font size" value={st.fontSize} options={sizes} onChange={(v) => set({ fontSize: v })} />
          </Row>
          <Check label="Price labels" checked={st.prices} onChange={(v) => set({ prices: v })} />
          <h3 className="dw-sec">Info</h3>
          <Check label="Compact stats mode" checked={st.compact} onChange={(v) => set({ compact: v })} />
          <Check label="Always show stats" checked={st.statsAlways} onChange={(v) => set({ statsAlways: v })} />
        </>
      )}
    </Shell>
  )
}

