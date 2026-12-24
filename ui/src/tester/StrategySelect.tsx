// The one drop-down to pick a strategy from, on every tab of the Tester, in Build and beside the chart: all of them, with a
// search box. `first` is the market of the tab: its strategies lead. Those written in code (rounds 19 on) are in it too; they
// cannot be tested or edited from here, so whoever shows this decides what picking one opens. The value is the store's: a
// rule file's path, or BOOK_KEY and the book's rule.
import { useMemo } from 'react'
import { api, useQuery, type Market, type Strategy } from '../api'
import { Select, type SelectOption } from '../components/Select'
import { BOOK_KEY, GROUPS, KIND_LABEL } from './groups'

export function StrategySelect({ value, strategies, first, none, onChange, disabled, placeholder, label = 'Strategy' }: {
  value: string; strategies: Strategy[] | undefined; first?: Market; none?: string; onChange: (value: string) => void
  disabled?: boolean; placeholder?: string; label?: string
}) {
  const coded = useQuery('paper-books', api.paperBooks), books = coded.data?.books
  const options = useMemo<SelectOption[]>(() => [
    ...(none ? [{ value: '', label: none }] : []),
    ...[...GROUPS].sort((a, b) => Number(b.market === first) - Number(a.market === first)).flatMap((g) => [
      ...(strategies ?? []).filter((s) => s.market === g.market).map((s) => ({ value: s.path, label: s.name, group: g.label,
        hint: s.kind && (s.market === 'idx' || s.market === 'us') ? `${KIND_LABEL[s.kind]} · ${s.timeframe}` : s.timeframe })),
      ...(books ?? []).filter((b) => b.market === g.market).map((b) => ({ value: BOOK_KEY + b.rule, label: b.name, group: `${g.label}, written in code`, hint: `paper · grade ${b.grade}` })),
    ]),
  ], [strategies, books, first, none])
  return <Select aria-label={label} search={`Search ${options.length - (none ? 1 : 0)} strategies${coded.error && !books ? ' (those written in code did not load)' : ''}`} value={value} options={options} onChange={onChange}
    disabled={disabled || !strategies} placeholder={strategies ? placeholder ?? 'Pick a strategy' : 'Loading strategies'} />
}
