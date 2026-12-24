// Every strategy, above the saved tests, grouped by market like the watchlist: pick one and the tester follows it
// (its summary, its latest result, its saved tests, the IDX or NASDAQ run). Grades are the A–F strategy grades from
// /api/strategies/grades. A strategy with no grade (never tested on real data, or only on a hand-picked stock list)
// goes in its own "Not graded" group at the bottom, so the market groups hold only strategies that can be ranked.
// Strategies that are code (CodedStrategy) come first in their market: they are the ones trading on paper now.
import { ChevronDown, Pencil, RotateCcw, Trash2 } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import { api, ApiError, type ArchivedStrategy, type Grade, type Market, type CodedStrategy, type Strategy, type StrategyGrade } from '../api'
import { testSpan } from './span'
import { Collapse, Notice, Skeleton, Term } from '../components/ui'
import { ago, fmtPct, verdictWord } from '../lib/format'
import { BOOK_KEY } from './BookView'
import { DeleteStrategy } from './DeleteStrategy'
import { EditStrategy } from './EditStrategy'
import '../views/chart.css' // .wl-group, the watchlist's group header

/** Stock strategies carry a trade kind: the label beside the name, and the Brief pick list the strategy feeds. */
export const KIND_LABEL = { swing: 'Swing', intraday: 'Intraday', bagger: 'Bagger' } as const
const KIND_ORDER = ['swing', 'intraday', 'bagger']
const showsKind = (s: Strategy) => !!s.kind && (s.market === 'idx' || s.market === 'us')
/** Rows of one group with the same kind sit together (stable: the server's order is kept inside a kind). */
const byKind = (rows: Strategy[]) => [...rows].sort((a, b) =>
  (showsKind(a) ? KIND_ORDER.indexOf(a.kind!) : 9) - (showsKind(b) ? KIND_ORDER.indexOf(b.kind!) : 9))

export const GROUPS: { market: Market | 'tw' | 'mixed'; label: string }[] = [
  { market: 'idx', label: 'IDX stocks' }, { market: 'us', label: 'US stocks' }, { market: 'crypto', label: 'Crypto' },
  { market: 'tw', label: 'Taiwan stocks' }, { market: 'mixed', label: 'Several markets' },
  { market: 'forex', label: 'Forex' }, { market: 'commodity', label: 'Commodities' },
]

/** Deleted strategies (data/cache/strategy-trash/), shut by default; Restore puts the file and its targets back. */
function Archive({ rows, onChanged }: { rows: ArchivedStrategy[]; onChanged: () => void }) {
  const [open, setOpen] = useState(false)
  const [busy, setBusy] = useState<string | null>(null)
  const [error, setError] = useState<{ file: string; text: string } | null>(null)
  async function restore(r: ArchivedStrategy) {
    setBusy(r.file); setError(null)
    try {
      await api.restoreStrategy(r.file)
      onChanged()
    } catch (e) {
      setError({ file: r.file, text: e instanceof ApiError ? (e.errors[0] ?? e.message) : String(e) })
    } finally { setBusy(null) }
  }
  const now = Date.now()
  return (
    <section aria-label="Deleted strategies">
      <button type="button" className="wl-group" aria-expanded={open} onClick={() => setOpen(!open)}
        title="Deleted strategies. Nothing is erased: restore puts the file back where it was.">
        <ChevronDown size={14} strokeWidth={1.8} aria-hidden="true" />
        Archive<span className="num"> {rows.length}</span>
      </button>
      <Collapse open={open}>
        <ul className="tests-rows">
          {rows.map((r) => (
            <li key={r.file} className="ts-arch">
              <span className="tests-row-sym">
                <b>{r.name}</b>
                <span className="mute">{r.deleted_at ? `deleted ${ago(r.deleted_at, now)} ago · ` : ''}{r.spec}</span>
                {(error?.file === r.file ? [error.text] : r.blocked).map((t) => <span key={t} className="ts-err">{t}</span>)}
              </span>
              <button type="button" className="btn btn-quiet btn-sm" disabled={busy !== null || r.blocked.length > 0} onClick={() => restore(r)}
                title={r.blocked[0] ?? `Put it back at ${r.spec}${r.targets ? ` with its ${r.targets} target rule${r.targets === 1 ? '' : 's'}` : ''}`}>
                <RotateCcw size={14} strokeWidth={1.6} aria-hidden="true" />{busy === r.file ? 'Restoring…' : 'Restore'}
              </button>
            </li>
          ))}
        </ul>
      </Collapse>
    </section>
  )
}

export function StrategyList({ list, books, booksError, grades, selected, error, onPick, onPickBook, onChanged, archive }: {
  list: Strategy[] | undefined; grades: StrategyGrade[] | undefined; selected: string | null; error?: string
  books: CodedStrategy[] | undefined; booksError?: string
  onPick: (s: Strategy) => void; onPickBook: (b: CodedStrategy) => void; onChanged: () => void; archive?: ArchivedStrategy[]
}) {
  const [shut, setShut] = useState<string[]>([])
  const [editing, setEditing] = useState<Strategy | null>(null)
  const [deleting, setDeleting] = useState<Strategy | null>(null)
  const gradeOf = (s: Strategy): Grade | null => grades?.find((g) => g.spec === s.path)?.grade ?? s.latest?.grade ?? null
  // best grade first inside each market, so the strong ones are seen first (stable: kind order stays inside a grade)
  const graded = byKind((list ?? []).filter((s) => gradeOf(s))).sort((a, b) => gradeOf(a)!.localeCompare(gradeOf(b)!))
  const ungraded = (list ?? []).filter((s) => !gradeOf(s))
  const groups: { market: string; label: string; rows: Strategy[]; books: CodedStrategy[] }[] = GROUPS
    .map((g) => ({ ...g, rows: graded.filter((s) => s.market === g.market), books: (books ?? []).filter((b) => b.market === g.market) }))
    .filter((g) => g.rows.length + g.books.length)
  if (ungraded.length) groups.push({ market: 'ungraded', label: 'Not graded', rows: byKind(ungraded), books: [] })
  const marketLabel = (m: Market) => GROUPS.find((g) => g.market === m)?.label ?? m
  const toggle = (m: string) => setShut((v) => (v.includes(m) ? v.filter((x) => x !== m) : [...v, m]))
  // a result opened from History or Saved tests selects a strategy that may sit below the fold of this list: bring its row into view
  const box = useRef<HTMLElement>(null)
  useEffect(() => {
    box.current?.querySelector('.ts-strat[aria-current="true"]')?.scrollIntoView({ block: 'nearest' })
  }, [selected, !!list, !!books])
  return (
    <section className="ts-strats" aria-label="Strategies" ref={box}>
      <h2 className="panel-head">Strategies{list && <small className="num">{list.length + (books?.length ?? 0)}</small>}</h2>
      <p className="plain">Grouped by market: the ones trading on paper first, then the rule files, best <Term k="grade">grade</Term> first. A is best, F failed.</p>
      {booksError && <Notice title="The paper strategies did not load">{booksError}</Notice>}
      {!list && error ? <Notice title="Strategies did not load">{error}</Notice>
        : !list ? <div className="tests-skel">{[0, 1, 2].map((i) => <Skeleton key={i} h={30} />)}</div>
        : groups.map((g) => {
          const closed = shut.includes(g.market)
          return (
            <section key={g.market} aria-label={`${g.label} strategies`}>
              <button type="button" className="wl-group" aria-expanded={!closed} onClick={() => toggle(g.market)}>
                <ChevronDown size={14} strokeWidth={1.8} aria-hidden="true" />
                {g.label}<span className="num"> {g.rows.length + g.books.length}</span>
              </button>
              <Collapse open={!closed}>
                {g.books.length > 0 && (
                  <ul className="tests-rows" aria-label={`${g.label} trading on paper`}>
                    {g.books.map((b) => (
                      <li key={b.rule}>
                        <button type="button" className="tests-row ts-strat" aria-current={BOOK_KEY + b.rule === selected ? 'true' : undefined}
                          onClick={() => onPickBook(b)} title={`${b.what} ${b.warning}`}>
                          <span className="tests-row-sym">
                            <b>{b.name}</b>
                            <span className="mute"><span className="ts-kind">Paper</span>{fmtPct(b.return_pct)} · test {fmtPct(b.tested.year_pct, 0)} {testSpan(b.tested.window)}</span>
                          </span>
                          <span className="ts-grade" data-grade={b.grade} aria-label={`Grade ${b.grade}`}>{b.grade}</span>
                        </button>
                      </li>
                    ))}
                  </ul>
                )}
                <ul className="tests-rows ts-strat-rows">
                  {g.rows.map((s) => {
                    const gr = gradeOf(s)
                    // the line under the name: one line, cut with an ellipsis; the tooltip keeps all of it
                    const line = `${g.market === 'ungraded' ? `${marketLabel(s.market)} · ` : ''}${s.timeframe}${s.latest ? ` · ${verdictWord(s.latest.verdict)}`
                      : s.latest_batch ? ` · ${s.latest_batch.verdict_word ? verdictWord(s.latest_batch.verdict_word) : 'tested'} on ${s.latest_batch.universe}${s.latest_batch.gates_total ? ` · ${s.latest_batch.gates_passed}/${s.latest_batch.gates_total}` : ''}`
                      : ' · not tested'}`
                    const lead = `${showsKind(s) ? `${KIND_LABEL[s.kind!]} · ` : ''}${line}.`
                    return (
                      <li key={s.path}>
                        <button type="button" className="tests-row ts-strat" aria-current={s.path === selected ? 'true' : undefined} onClick={() => onPick(s)}
                          title={gr ? `${lead} ${s.summary ?? s.path}`
                            : `${lead} Not graded: a grade needs a test on real data (a stock batch on LQ45, All IDX or Nasdaq-100, or a single-symbol backtest). ${s.summary ?? s.path}`}>
                          <span className="tests-row-sym">
                            <b>{s.name}</b>
                            <span className="mute">{showsKind(s) && <span className="ts-kind" data-kind={s.kind}>{KIND_LABEL[s.kind!]}</span>}{line}</span>
                          </span>
                          <span className="ts-grade" data-grade={gr ?? undefined} aria-label={gr ? `Grade ${gr}` : 'Not graded'}>{gr ?? '–'}</span>
                        </button>
                        {/* shown on hover or keyboard focus, over the grade badge */}
                        <span className="ts-strat-acts">
                          <button type="button" className="tb-btn tb-icon" aria-label={`Edit ${s.name}`} title="Rename or edit" onClick={() => setEditing(s)}>
                            <Pencil size={14} strokeWidth={1.6} aria-hidden="true" />
                          </button>
                          <button type="button" className="tb-btn tb-icon" aria-label={`Delete ${s.name}`} title="Delete" onClick={() => setDeleting(s)}>
                            <Trash2 size={14} strokeWidth={1.6} aria-hidden="true" />
                          </button>
                        </span>
                      </li>
                    )
                  })}
                </ul>
              </Collapse>
            </section>
          )
        })}
      {archive && archive.length > 0 && <Archive rows={archive} onChanged={onChanged} />}
      {editing && <EditStrategy s={editing} onClose={() => setEditing(null)} onSaved={onChanged} />}
      {deleting && <DeleteStrategy s={deleting} onClose={() => setDeleting(null)} onDeleted={onChanged} />}
    </section>
  )
}
