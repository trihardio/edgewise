// The command line's language (components/CommandLine.tsx): a function code opens a screen (BT), a symbol opens its
// chart (BBRI), both together open that symbol on that screen (BBRI PLAN), and a sentence goes to Theo.
import type { View } from './store'

/** Short codes in the style of a Bloomberg terminal. Shown on the function strip, in the menu and in the suggestions. */
export const CODES: Record<View, string> = {
  hub: 'TOP', home: 'WL', chart: 'GP', screener: 'SCR', world: 'WLD', brief: 'BRF', news: 'NEWS', heatmap: 'QNT',
  insider: 'INS', tests: 'BT', plan: 'PLAN', desk: 'DESK', atlas: 'MAP',
}
/** Screens that follow the chosen symbol: only these can come after a ticker. */
export const SYMBOL_VIEWS: View[] = ['chart', 'home', 'plan']
const BY_CODE = Object.fromEntries(Object.entries(CODES).map(([v, c]) => [c, v as View]))

export interface Parsed {
  go: View[] // screens the text names, best first
  ticker: string | null // the word to look up as a symbol
  view: View | null // the screen to open that symbol on; null is the chart
  ask: string | null // the text as a question for Theo
  asking: boolean // it reads like a question, so Theo comes first
}

export function parseCommand(text: string, screens: { view: View; label: string }[]): Parsed {
  const t = text.trim()
  if (!t) return { go: screens.map((s) => s.view), ticker: null, view: null, ask: null, asking: false }
  const words = t.split(/\s+/), up = t.toUpperCase()
  const second = words.length === 2 ? BY_CODE[words[1].toUpperCase()] : undefined
  const view = second && SYMBOL_VIEWS.includes(second) ? second : null
  const exact = BY_CODE[up]
  const near = screens.filter((s) => s.view !== exact && (CODES[s.view].startsWith(up) || s.label.toUpperCase().startsWith(up)))
  const asking = !view && (t.endsWith('?') || words.length > 2)
  return {
    go: asking || view ? [] : [...(exact ? [exact] : []), ...near.map((s) => s.view)],
    ticker: view || words.length === 1 && !t.endsWith('?') ? words[0].toUpperCase() : null,
    view, ask: view ? null : t, asking,
  }
}
