// A paper strategy that is code, not a rule file (round 19 on): what it does, what its test made and what its own paper
// account has made since. Figures from /api/paper-books. It cannot be edited or run from here, so it has no such buttons.
import type { CodedStrategy } from '../api'
import { planDay, planLine, testSpan, waitLine } from './span'
import { Info, More, Seal, Term } from '../components/ui'
import { fmtClock, fmtDate, fmtNum, fmtPct, tone } from '../lib/format'

const MARKET = { idx: 'IDX stocks', us: 'US stocks', crypto: 'Crypto', tw: 'Taiwan stocks', mixed: 'IDX, coins and US stocks' } as const
const STATE: Record<string, string> = { running: 'Running', waiting: 'Waiting for its first trading day', killed: 'Stopped at its loss limit', unreadable: 'Its account file could not be read' }
export const stateWord = (s: string) => STATE[s] ?? s

/** Green days, weeks and months so far, beside the share to plan on. */
function Green({ g }: { g: CodedStrategy['green'] }) {
  return (
    <section className="pstrat-block">
      <h3 className="label">Green days <Info label="About green days">
        A day, week or month is green when the account ended it higher. One on which nothing moved is left out, and interest on idle money counts as green.
        {g.plan ? `The plan comes from a study of green days that counts on ${fmtNum(g.plan.a_year, 0)}% a year here, after a cut for luck and hindsight. The warning above can name another figure, and the test itself looked better. ` : ''}
        A good strategy is green only a little more than half of the time.
        The count covers the last 90 days the account wrote down.
      </Info></h3>
      <dl className="pstrat-green">
        {(['days', 'weeks', 'months'] as const).map((k) => {
          const [up, all] = g[k]
          return (
            <div key={k}>
              <dt>{k[0].toUpperCase() + k.slice(1)}</dt>
              <dd>{g.early ? 'Too early' : all ? <b className="num">{fmtNum((100 * up) / all, 0)}%</b> : 'None yet'}{!g.early && all ? <small className="num"> {up} of {all}</small> : null}</dd>
              <dd className="mute">{g.plan ? `Plan on ${fmtNum(g.plan[k], 0)}%` : 'No planned figure'}</dd>
            </div>
          )
        })}
      </dl>
      {g.early && <p className="side-note mute">It has {g.days[1]} of the {g.need} days it needs before a share says anything.</p>}
    </section>
  )
}

const INDEX = { SPY: 'the S&P 500', '^JKSE': 'the IHSG', '^TWII': 'the Taiwan index', 'BTC-USD': 'bitcoin' } as const
const VERDICT = { ended: 'ended it', kept: 'passed', open: 'settled nothing', early: 'too early to judge' } as const

/** Where the account stands against the rules written before its results. It reports; it stops nothing. */
function Plan({ p }: { p: NonNullable<CodedStrategy['plan']> }) {
  return (
    <section className="pstrat-block">
      <h3 className="label">Pass or drop</h3>
      <p className="side-note">{planLine(p)}</p>
      <More label="What passes and what ends it">
        <ul>
          {p.checks.map((c) => (
            <li key={c.day}>
              <b>{planDay(c.day)}:</b> ends at {fmtPct(c.ends_pct, 1)} or lower, passes at {fmtPct(c.keeps_pct, 1)} or higher
              {c.verdict && <>. It made {c.result_pct === null ? 'too little to count' : fmtPct(c.result_pct, 1)}: {VERDICT[c.verdict]}</>}.
            </li>
          ))}
        </ul>
        <p>
          In between it stays on paper. A fall of {fmtNum(p.fall_pct, 0)}% from its top ends it at once.
          {(['trades', 'weekends'] as const).map((k) => p.enough[k] && ` A check counts only after ${p.enough[k][1]} ${k}.`)}
          {p.note && ` ${p.note}.`}
        </p>
        <p>
          The plan counts on {fmtNum(p.planned_pct, 1)}% a year{p.market ? ` above its share of ${INDEX[p.market]}` : ''}{p.less_bills ? `${p.market ? ' and' : ' above'} Treasury bills` : ''}, after a cut for luck.
          The result here is the sum of the account's daily returns
          {p.market && `, less ${fmtNum(p.beta, 2)} times what ${INDEX[p.market]} made`}
          {p.less_bills && `, less Treasury bills${p.market ? ' on the rest' : ''}`}, so it can differ from the return above.
        </p>
        <p>
          Passing is not proof: about {fmtNum(p.luck_passes_pct, 0)} of 100 accounts with no edge pass too. This account alone would
          need {p.years_alone > 100 ? 'more than 100 years' : `about ${fmtNum(p.years_alone, 0)} years`} to prove its plan; all the accounts together need about two.
        </p>
        <p>
          Before any real money, its group of similar accounts should pass as well, and a replay of its trades should give the same result.
          This only reports: it closes nothing and changes no order. Ended means: put no real money on it.
        </p>
      </More>
    </section>
  )
}

export function BookView({ b, tz }: { b: CodedStrategy; tz: string }) {
  const widest = Math.max(...b.years.map((y) => Math.abs(y.ret_pct)), 1)
  const t = b.tested
  const waits = waitLine(b, (s) => fmtClock(tz, new Date(s * 1000)))
  return (
    <section className="panel tt-mid" aria-label={`Strategy: ${b.name}`}>
      <header className="pstrat-head">
        <span className="ts-grade" data-grade={b.grade} aria-label={`Grade ${b.grade}`}>{b.grade}</span>
        <div>
          <h2>{b.name}</h2>
          <p className="mute">{MARKET[b.market]} · Round {b.round} · {stateWord(b.state)}</p>
        </div>
      </header>
      <p className="pstrat-what selectable">{b.what}</p>
      <p className="pstrat-warn selectable"><b>Watch out:</b> {b.warning}</p>
      {b.error && <p className="pstrat-warn ts-err" role="alert">{b.state === 'unreadable' ? b.error : `Its last run failed: ${b.error}`}</p>}
      {waits && <p className="pstrat-warn selectable">{waits}</p>}

      <div className="pstrat-cols">
        <section>
          <h3 className="label">On paper now</h3>
          <dl>
            <div className="kv"><dt>Return so far</dt><dd className={`num ${tone(b.return_pct)}`}>{fmtPct(b.return_pct)}</dd></div>
            <div className="kv"><dt>Account</dt><dd className="num">{fmtNum(b.equity, 0)} {b.currency}</dd></div>
            <div className="kv"><dt>Worst fall so far</dt><dd className="num">{fmtNum(b.max_drawdown_pct, 2)}%</dd></div>
            {b.halt_pct !== null && <div className="kv"><dt>Stops for good at a fall of</dt><dd className="num">{fmtNum(b.halt_pct, 0)}%</dd></div>}
            <div className="kv"><dt>Open positions</dt><dd className="num">{b.n_positions}</dd></div>
            {b.n_orders > 0 && <div className="kv"><dt>Orders waiting</dt><dd className="num">{b.n_orders}</dd></div>}
            {b.closed !== null && <div className="kv"><dt>Closed trades</dt><dd className="num">{b.closed}</dd></div>}
            <div className="kv"><dt>Started</dt><dd className="num">{b.since ? fmtDate(b.since, tz) : 'not yet'}</dd></div>
          </dl>
          {b.split && b.since && (
            <p className="side-note mute">
              {fmtNum(b.split.on_exchanges, 0)} on the two exchanges, {fmtNum(b.split.in_bills, 0)} in Treasury bills at {fmtNum(b.split.bill_rate_pct, 1)}% a year, {fmtNum(b.split.interest, 0)} interest so far
              {b.split.top_up > 0 ? `, ${fmtNum(b.split.top_up, 0)} on its way from the bills` : ''}.
            </p>
          )}
        </section>
        <section>
          <h3 className="label">In the test, after costs <Info label="Where these come from">A second reviewer rebuilt the strategy from its rules. These are the reviewer's figures, not the ones first claimed.</Info></h3>
          <dl>
            <div className="kv"><dt>Return {testSpan(t.window)}</dt><dd className={`num ${tone(t.year_pct)}`}>{fmtPct(t.year_pct, 1)}</dd></div>
            <div className="kv"><dt><Term k="drawdown">Worst fall</Term></dt><dd className="num">{fmtNum(t.max_drawdown_pct, 1)}%</dd></div>
            <div className="kv"><dt><Term k="sharpe">Sharpe</Term></dt><dd className="num">{fmtNum(t.sharpe, 2)}</dd></div>
          </dl>
          <p className="side-note mute">{t.window}{t.note ? `. ${t.note}` : ''}</p>
        </section>
      </div>

      {b.plan && <Plan p={b.plan} />}
      <Green g={b.green} />

      <section className="pstrat-block">
        <h3 className="label">Test return, year by year</h3>
        <ol className="pstrat-years">
          {b.years.map((y) => (
            <li key={y.year}>
              <span className="num mute">{y.year}</span>
              <span className="pstrat-bar" aria-hidden="true"><i data-loss={y.ret_pct < 0 || undefined} style={{ width: `${(100 * Math.abs(y.ret_pct)) / widest}%` }} /></span>
              <b className={`num ${tone(y.ret_pct)}`}>{fmtPct(y.ret_pct, 1)}</b>
            </li>
          ))}
        </ol>
      </section>

      <section className="pstrat-block">
        <h3 className="label">Open positions</h3>
        {b.positions.length === 0
          ? <p className="side-note mute">None yet. {b.n_orders > 0 ? `${b.n_orders} orders fill at the next session.` : b.rule === 'whole-plan' ? 'It holds nothing itself: it adds up the accounts named above.' : 'It buys or sells when its rule fires.'}</p>
          : <>
              <ul className="pstrat-pos num">
                {b.positions.map((p, i) => ( /* two lots of one coin on one side are two rows */
                  <li key={`${p.symbol}:${p.side}:${i}`}>
                    <span>{p.symbol?.split(':').pop()}</span><span className="mute">{p.side}</span>
                    <b>{p.weight === null ? '' : `${fmtNum(Math.abs(p.weight) * 100, 1)}%`}</b>
                  </li>
                ))}
              </ul>
              {b.n_positions > b.positions.length && <p className="side-note mute">The first {b.positions.length} of {b.n_positions}.</p>}
            </>}
      </section>
    </section>
  )
}

export function BookChecks({ b }: { b: CodedStrategy }) {
  const ok = b.checks.filter((c) => c.ok).length
  return (
    <aside className="panel tt-side" aria-label="Why it has this grade">
      <h2 className="panel-head">Why grade {b.grade}<small className="num">{ok}/{b.checks.length}</small></h2>
      <ul className="pstrat-checks">
        {b.checks.map((c) => (
          <li className="gate" key={c.label}>
            <Seal on={c.ok} />
            <span>{c.label}<span className="sr-only">{c.ok ? ', passed' : ', not passed'}</span></span>
            <b className="num">{c.value}</b>
          </li>
        ))}
      </ul>
      <p className="side-note mute">
        All five give an A (Sharpe 1.5 or better) or a B. One miss is a C, two are a D. Missing either of the last two is a D by itself.
      </p>
      <p className="side-note mute">This rule was written after the results were known. It sorts the list; only the paper account can prove a strategy.</p>
    </aside>
  )
}
