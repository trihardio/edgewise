// Rassam's TradingView drawing presets, read at build time: the per-tool defaults (settings-snapshot-*.json) and his
// named templates (drawing-templates-*.json, the "Template" menu). The newest file of each wins; a missing file just
// leaves TradingView's factory defaults and no named templates. Vite inlines both, so nothing is read from TradingView.
import { fromTradingView, templatesFrom } from './drawstyle'

type Json = Record<string, unknown>
const newest = (m: Record<string, Json>): Json | null => { const k = Object.keys(m).sort().at(-1); return k ? m[k] : null }

const snapshots = import.meta.glob<Json>('../../../config/tradingview/settings-snapshot-*.json', { eager: true, import: 'default' })
const templates = import.meta.glob<Json>('../../../config/tradingview/drawing-templates-*.json', { eager: true, import: 'default' })

export const TV_DEFAULTS = fromTradingView((newest(snapshots)?.settings ?? null) as Json | null)
export const TV_TEMPLATES = templatesFrom(newest(templates))
