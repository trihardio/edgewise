// Controls shared by the drawing bar (DrawingBar.tsx) and the drawing settings dialog (DrawingDialog.tsx): a popover,
// TradingView's colour picker (swatches, recent colours, custom colour, opacity), the line width and style picker, and the
// Template menu (Rassam's TradingView templates, the ones saved here, and the tool's defaults).
import { Check, ChevronDown, Plus, X } from 'lucide-react'
import { useEffect, useId, useLayoutEffect, useRef, useState, type ReactNode } from 'react'
import { DASHES, PALETTE, hexOf, mapTv, parseColor, withAlpha, type Dash, type Style, type StyleKey } from './drawstyle'
import { usePresence } from '../components/ui'
import { deleteTemplate, saveTemplate, templates, type SavedTemplate } from './drawings'
import { createStore, readJson, writeJson } from './mini'
import { TV_DEFAULTS, TV_TEMPLATES } from './tvpresets'

/** A button that opens a non-modal panel under it (native popover: Esc and a click outside close it). */
export function Pop({ trigger, label, title, className, panelClass, children }: {
  trigger: ReactNode; label: string; title?: string; className?: string; panelClass?: string; children: (close: () => void) => ReactNode
}) {
  const id = useId()
  const btn = useRef<HTMLButtonElement>(null)
  const pop = useRef<HTMLDivElement>(null)
  const [open, setOpen] = useState(false)
  const shown = usePresence(open) // the contents stay for the popover's 110 ms exit, so it fades whole instead of collapsing to its padding
  useEffect(() => {
    const p = pop.current!
    const toggle = (e: Event) => setOpen((e as ToggleEvent).newState === 'open')
    p.addEventListener('toggle', toggle)
    return () => p.removeEventListener('toggle', toggle)
  }, [])
  // placed once its contents exist (they render only while open), and again when they change size: under the button
  // when it fits, else above it, always inside the window
  useLayoutEffect(() => {
    if (!open) return
    const p = pop.current!
    const place = () => {
      const r = btn.current!.getBoundingClientRect(), h = p.offsetHeight
      const below = r.bottom + 4 + h <= window.innerHeight - 4
      p.style.transformOrigin = below ? 'top left' : 'bottom left' // grows from the side its button is on
      p.style.top = `${below ? r.bottom + 4 : Math.max(4, Math.min(r.top - 4 - h, window.innerHeight - h - 4))}px`
      p.style.left = `${Math.max(4, Math.min(r.left, window.innerWidth - p.offsetWidth - 4))}px`
    }
    place()
    const ro = new ResizeObserver(place)
    ro.observe(p)
    return () => ro.disconnect()
  }, [open])
  return (
    <>
      <button ref={btn} type="button" className={'tb-btn ' + (className ?? '')} popoverTarget={id} aria-label={label} title={title ?? label} aria-expanded={open}>
        {trigger}
      </button>
      <div ref={pop} id={id} popover="auto" className={'app-menu cv-menu dw-pop ' + (panelClass ?? '')} role="dialog" aria-label={label}>
        {shown && children(() => pop.current?.hidePopover())}
      </div>
    </>
  )
}

// ── colour ───────────────────────────────────────────────────────────────────

const RECENT_KEY = 'terminal.drawcolors.v1'
const recent = createStore<{ list: string[] }>(
  { list: ((readJson(RECENT_KEY) as string[] | null) ?? []).filter((c) => typeof c === 'string' && parseColor(c) !== null).slice(0, 10) },
  (s) => writeJson(RECENT_KEY, s.list),
)
const remember = (hex: string) => recent.set({ list: [hex, ...recent.get().list.filter((c) => c !== hex)].slice(0, 10) })
const ALL_SWATCHES = new Set(PALETTE.flat())

function ColorGrid({ value, onChange }: { value: string; onChange: (c: string) => void }) {
  const list = recent.use((s) => s.list)
  const c = parseColor(value)
  const hex = c ? hexOf(c) : null, alpha = c?.a ?? 1
  const [custom, setCustom] = useState(false)
  const opId = useId()
  const [pct, setPct] = useState(String(Math.round(alpha * 100)))
  useEffect(() => { setPct(String(Math.round(alpha * 100))) }, [alpha])
  const pickHex = (h: string) => onChange(withAlpha(h, alpha))
  const sw = (h: string, key: string) => (
    <button key={key} type="button" className="dw-sw" style={{ background: h }} aria-label={h} title={h} aria-pressed={hex === h.toUpperCase()} onClick={() => pickHex(h)} />
  )
  const setAlpha = (v: number) => { if (Number.isFinite(v)) onChange(withAlpha(hex ?? '#FFFFFF', Math.max(0, Math.min(100, v)) / 100)) }
  return (
    <div className="dw-colors">
      <div className="dw-grid">{PALETTE[0].map((h) => sw(h, 'g' + h))}</div>
      <div className="dw-grid">{PALETTE[1].map((h) => sw(h, 'h' + h))}</div>
      <div className="dw-grid dw-gap">{PALETTE.slice(2).flatMap((row, i) => row.map((h, j) => sw(h, `t${i}-${j}`)))}</div>
      <hr />
      <div className="dw-grid">
        {list.map((h) => sw(h, 'r' + h))}
        <button type="button" className="dw-sw dw-add" aria-label="Custom colour" title="Custom colour" aria-expanded={custom} onClick={() => setCustom(!custom)}><Plus size={14} aria-hidden="true" /></button>
      </div>
      {custom && (
        <label className="dw-crow">
          <span className="label">Custom</span>
          <input type="color" value={(hex ?? '#FFFFFF').toLowerCase()} onChange={(e) => { const h = e.target.value.toUpperCase(); if (!ALL_SWATCHES.has(h)) remember(h); pickHex(h) }} />
        </label>
      )}
      <div className="dw-crow">
        <span className="label" id={opId}>Opacity</span>
        <input type="range" className="dw-alpha" min={0} max={100} step={1} aria-labelledby={opId} value={Math.round(alpha * 100)}
          style={{ ['--sw' as string]: hex ?? '#FFFFFF' }} onChange={(e) => setAlpha(Number(e.target.value))} />
        <input className="input num dw-pct" type="number" min={0} max={100} aria-label="Opacity %" value={pct}
          onChange={(e) => { setPct(e.target.value); if (e.target.value.trim()) setAlpha(Number(e.target.value)) }} />
        <span className="mute">%</span>
      </div>
    </div>
  )
}

/** A colour swatch button (dialog) or an icon with a colour bar under it (drawing bar) that opens the picker. */
export function ColorButton({ value, onChange, label, icon, chip }: { value: string; onChange: (c: string) => void; label: string; icon?: ReactNode; chip?: string }) {
  return (
    <Pop label={label} className={icon ? 'tl-btn dw-icon' : 'dw-swatch'} panelClass="dw-colorpop"
      trigger={icon ? <>{icon}<span className="dw-bar" style={{ background: value }} aria-hidden="true" /></> : <span className="dw-chip" style={{ background: chip ?? value }} aria-hidden="true" />}>
      {() => <ColorGrid value={value} onChange={onChange} />}
    </Pop>
  )
}

// ── line width and style ─────────────────────────────────────────────────────

const DASH_LABEL: Record<Dash, string> = { solid: 'Solid', dashed: 'Dashed', dotted: 'Dotted' }
const DASH_SVG: Record<Dash, string | undefined> = { solid: undefined, dashed: '6 4', dotted: '2 3' }
export const LinePreview = ({ width, dash }: { width: number; dash: Dash }) => (
  <svg width="28" height="12" viewBox="0 0 28 12" aria-hidden="true"><line x1="1" y1="6" x2="27" y2="6" stroke="currentColor" strokeWidth={width} strokeDasharray={DASH_SVG[dash]} /></svg>
)

/** Width (1-4 px) and style (solid, dashed, dotted) in one button, like TradingView's line preview. */
export function LineButton({ width, dash, onChange, label = 'Line', parts = 'both' }: {
  width: number; dash: Dash; onChange: (p: { width?: number; dash?: Dash }) => void; label?: string; parts?: 'both' | 'width' | 'dash'
}) {
  return (
    <Pop label={`${label}: ${width}px, ${DASH_LABEL[dash].toLowerCase()}`} className="dw-line"
      trigger={parts === 'width' ? <><LinePreview width={width} dash="solid" /><span>{width}px</span></> : <LinePreview width={parts === 'dash' ? 1 : width} dash={dash} />}>
      {(close) => (
        <div className="dw-lines">
          {parts !== 'dash' && [1, 2, 3, 4].map((w) => (
            <button key={w} type="button" aria-pressed={w === width} onClick={() => { onChange({ width: w }); if (parts === 'width') close() }}>
              <LinePreview width={w} dash="solid" /><span>{w}px</span>{w === width && <Check size={14} aria-hidden="true" />}
            </button>
          ))}
          {parts === 'both' && <hr />}
          {parts !== 'width' && DASHES.map((d) => (
            <button key={d} type="button" aria-pressed={d === dash} onClick={() => { onChange({ dash: d }); if (parts === 'dash') close() }}>
              <LinePreview width={2} dash={d} /><span>{DASH_LABEL[d]}</span>{d === dash && <Check size={14} aria-hidden="true" />}
            </button>
          ))}
        </div>
      )}
    </Pop>
  )
}

// ── templates ────────────────────────────────────────────────────────────────

/** "Template ⌄": apply one of Rassam's TradingView templates, one saved here, or the tool's defaults; save the current look. */
export function TemplateMenu({ k, current, text, apply, label = 'Template', icon }: {
  k: StyleKey; current: Style; text?: string; apply: (style: Partial<Style> | undefined, text?: string) => void; label?: string; icon?: ReactNode
}) {
  const saved = templates.use((s) => s[k])
  const tv = TV_TEMPLATES[k] ?? {}
  const [name, setName] = useState('')
  const save = () => {
    const n = name.trim()
    if (!n) return
    const t: SavedTemplate = { style: current, ...(text ? { text } : {}) }
    saveTemplate(k, n, t)
    setName('')
  }
  return (
    <Pop label={`${label}s`} title="Templates" className={icon ? 'tl-btn' : 'btn btn-quiet btn-sm dw-tpl'} panelClass="dw-tplpop"
      trigger={icon ?? <><span>{label}</span><ChevronDown size={14} aria-hidden="true" /></>}>
      {(close) => (
        <>
          {/* not a <form>: the menu also sits inside the settings dialog's form */}
          <div className="dw-save">
            <input className="input" aria-label="Template name" placeholder="Save drawing template as…" maxLength={60} value={name} onChange={(e) => setName(e.target.value)}
              onKeyDown={(e) => { if (e.key === 'Enter') { e.preventDefault(); save() } }} />
            <button type="button" className="btn btn-quiet btn-sm" disabled={!name.trim()} onClick={save}>Save</button>
          </div>
          <button type="button" onClick={() => { apply(undefined); close() }}>Apply defaults</button>
          {Object.keys(tv).length > 0 && <><hr /><p className="mi-note mute">From TradingView</p></>}
          {Object.entries(tv).map(([n, props]) => (
            <button key={'tv' + n} type="button" onClick={() => { const m = mapTv(k, props, TV_DEFAULTS[k]); apply(m.style, m.text); close() }}>{n}</button>
          ))}
          {saved && Object.keys(saved).length > 0 && <><hr /><p className="mi-note mute">Saved here</p></>}
          {Object.entries(saved ?? {}).map(([n, t]) => (
            <div key={'s' + n} className="dw-saved">
              <button type="button" onClick={() => { apply({ ...TV_DEFAULTS[k], ...t.style }, t.text); close() }}>{n}</button>
              <button type="button" className="dw-x" aria-label={`Delete template ${n}`} title="Delete template" onClick={() => deleteTemplate(k, n)}><X size={14} aria-hidden="true" /></button>
            </div>
          ))}
        </>
      )}
    </Pop>
  )
}

