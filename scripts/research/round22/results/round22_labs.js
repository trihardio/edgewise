export const meta = {
  name: 'round22',
  description: 'Round 22: 20 labs with a lean to Nasdaq, better books and better picks, and a review of every claimed win. The portfolio is its own run.',
  phases: [
    { title: 'Labs', detail: 'half of the 20 labs a run' },
    { title: 'Review', detail: 'independent rebuild of every claimed win' },
  ],
}

const DIR = args.root + '/scripts/research/round22' // args.root: the project folder on this machine
const LABS = [
  [
    "paper_gap",
    "PAPER AGAINST BACKTEST. 57 or more accounts trade on paper (data/portfolio/, read only; modules in src/lemma/forwardtest/, list in config/paper_books.yaml). For every account, replay the days since it started through its own research code on the same data, and compare: which positions it should hold, which it holds, the price it paid against the price the test assumed, fees, funding, timing, missed runs while the Mac slept. Rank the gaps by money. A wrong sign, a late fill or a missing coin in a live book is worth more than a new strategy. Venue Fade (-2.0%), Winner Picker (-1.4%) and ML Book (-0.8%) fell in their first two days: bad luck inside their tested spread, or a fault? Hand back a fault list with file and line, the proof, and the corrected number for each. Change nothing in src/."
  ],
  [
    "idx_dead",
    "THE IDX TABLE WITHOUT ITS DEAD. The IDX price table of rounds 19 to 21 has no series that ends between June 2021 and June 2026, so every IDX result built on it is flattered by an unknown amount. First list the companies that left the exchange or were suspended for good in those years, with dates, from what is on disk and from open sources. Then find prices for them (data/cache/kaggle_ihsg, older panels of rounds 13 to 18, idx.id daily summaries, which Rassam allowed on 2026-12-23: slowly, stop if refused). Build a repaired table with the same shape as the old one, check it by year, and rerun the live IDX books on both: Vote Book, Neural Three, Neural Rank, 52-week Leaders, Rescue, Nine Books with and without the do-not-hold list. If prices cannot be found, bound the damage: assume the missing names fell by 50, 90 and 100% when held. The answer Rassam needs: what each IDX book really makes."
  ],
  [
    "idx_books_2",
    "MAKE THE IDX BOOKS BETTER. Leads with numbers from round 21: Neural Three with 'fast and closed up' (Sharpe +0.16, better on all five weekdays, random filters -0.03); the growth veto in 52-week Leaders (do not hold a stock whose latest report ranks in the lowest fifth on growth); notices of a coming bond maturity as a sell flag (+10 to +11 points a killed trade); a 4% trading band on the vote book (33.7% against 32.7% at double costs, fall 15.9% against 22.8%, seen after the fact, so it needs an honest rolling test); the up-day clock; management changes as a reason to keep a holding. Judge each by the difference on the same days, at equal risk, averaged over every start day, against random changes of the same size. Then look for one new IDX idea with data nobody used yet. Use the repaired table of lab idx_dead (../idx_dead/data) once it exists."
  ],
  [
    "coin_books_2",
    "MAKE THE COIN BOOKS BETTER. Leads: hold positions for up to 28 days instead of resizing them every day (it doubled one book of round 21) in Flow Book v2, Miner All, Winner Picker and Big Money Lean; Lean on Binance and on Gate or OKX ratios in one account (Sharpe 2.67 against 2.28 for the one alone); one memecoin cost for every book (1% a side) and what each then really earns; Binance funding-rule notices (-13.8% in a week against the average coin, t -3.5, 50 days); the own-jump fact in the daily miner; exits that let the few big winners run. Binance's all-accounts long/short ratio stopped moving against the day's price in mid 2025: find out why, because the live Big Money Lean reads it. Compare every changed book with itself on the same days, at equal risk, dead coins included."
  ],
  [
    "us_books_2",
    "MAKE THE US BOOKS BETTER. Leads: Leveraged Engine A sized by the fund-flow clock (34.5% against 31.9% a year at equal swings, better in 10 of 16 years, t 1.4); late-filing notices as a veto in Insider Scorecard and Filing Drift (flagged trades earn -0.4% against +1.4%); the going-concern list (round 21 filing_drift_2, 3,784 reports) as a veto in every small-company book; reports released a week early (+6.1% over IWM against 1.4%, t 4.2, 143 picks); the measured borrow cost of the IWM hedge, which nobody tested. Rebuild the price table on the repaired basis first: array R in round 19's US panel holds 0, not empty, on days without a print. Judge every change by the difference on the same days."
  ],
  [
    "rule_files",
    "THE 41 RULE FILES. strategies/*.yaml are what the Strategy Tester and the Screener show: 27 IDX, 7 crypto, 4 ICT, 3 Nasdaq. Most were written before the lessons of rounds 14 to 21. For each: its honest number now (stocks and coins as listed on each date, real costs), then the same rule with the market gate, the do-not-hold list, and an exit that lets winners run. Refine what lives. Name plainly the ones that should be marked 'do not trade', and say which working paper book covers the same idea better. Deliver ready YAML text for the improved versions in your folder (docs/strategy-dsl.md), checked with the project's own validator, for the lead to install."
  ],
  [
    "picks_idx",
    "THE STOCK PICKS HE SEES. The Screener and the Brief show Rassam IDX picks every day (src/lemma/screener/, src/lemma/brief/; data/screener/journal.jsonl is thin: 157 picks, 12 IDX and 19 crypto ones with an outcome, so work out the missing outcomes from prices and lean on the replay; data/screener/weights.json holds the weights). Score what they did: hit rate, average R, against buying a random liquid stock the same day, by setup, by market state and by grade. Then replay the same scan over past years with the table as it was on each date, and build a better ranking: vote and neural scores of the live books, the do-not-hold list, the worst-fifth report flag (t about -7), breadth, spread in ticks. Test in rolling years: do the top three picks of a day beat the old top three after costs, over 5, 10 and 20 sessions? Deliver the new ranking as code and a table of what each grade has really earned, so the app can show an honest chance beside each pick."
  ],
  [
    "picks_coins",
    "THE COIN PICKS HE SEES. Same task as picks_idx for crypto, both directions, Binance and Bybit (src/lemma/screener/, src/lemma/brief/ crypto parts; data/screener/journal.jsonl is thin: 157 picks, 12 IDX and 19 crypto ones with an outcome, so work out the missing outcomes from prices and lean on the replay). Score the picks and their stops and targets as they were given. Then rank coins with what has worked on many coins at once: the scores of Flow Book v2, Big Money Lean and Winner Picker, funding, the do-not-hold list (borrow over 100%, unlocks over 5% in 30 days). Chart patterns alone matched random entries in every round, so test whether they add anything on top of the score. Compare stops and targets drawn from measured price ranges (src/lemma/brief/horizons.py) with the present ones. Deliver the ranking as code and the honest chance for each grade."
  ],
  [
    "picks_commodities",
    "COMMODITY PICKS. Gold, silver, copper, oil, gas, grains and softs have no graded strategy in the app. Build the best honest pick list: futures curve shape (carry) with real contract prices and rolls, trend over 1 to 12 months, trader positioning (CFTC reports dated by their release on Friday, not by the Tuesday they describe), stocks and inventories with the number as first published, season, and how gold moves against real yields and the dollar. D-240 found no direction edge in any one of these facts alone on indexes and commodities: what is new here is ranking commodities against each other, and combining. Round 21's Grain Flow (5.2% above bills, but -5.6% since July 2025) and Farm Suppliers are the starting point. Trade micro contracts or funds with real costs and rolls. Free data only. Also say how picks should be shown when nothing has an edge: ranges and risk, no direction."
  ],
  [
    "nq_day",
    "NASDAQ FUTURES INSIDE THE DAY. Minute bars of NQ and ES from 2017 to 2026 are on disk (data/cache/lit_amd/raw/*_1m_*.parquet; the roll shows a gap of about 1.3% at the Sunday or Monday open). Round 16 dropped the noise-band rule (Zarattini, Aziz, Barbon) for missing one of 13 pass items, though it was positive in 2023, 2024, 2025 and 2026: +0.107R over 2,472 trades to 2022 and +0.075R over 1,639 since. Those pass items are gone now. Rebuild it, then improve it honestly: which days to trade (volatility forecast, gap, news days, day after a big fall), several checks a day averaged instead of one chosen, sizing by expected range, exits, both NQ and ES, a second independent rule such as the last half hour. Micro contracts, real tick and commission. It was negative without its best 10 days: say whether that is how such a rule must earn. 2026 bars after the last date round 16 used are the only fresh proof: keep them for the end."
  ],
  [
    "ndx_stocks_in_play",
    "NASDAQ STOCKS THAT ARE MOVING TODAY. No round has tested minute bars of Nasdaq stocks widely. The free LSE Data plan (src/lemma/data/, key in .env, never print it) may serve US stock minutes from December 2016, with 12.5 million rows a day for the whole Mac, resetting at 00:00 UTC: check what it has before anything else, by year, and compare with daily bars from another source. Do not download everything. Pick days first from daily bars: gaps, reports, days with several times the usual volume. Then test the first 5 to 30 minutes' break in the direction of the move on stocks with unusual volume, the pullback after it, gap fade against gap follow, and holding to the close. Lists as they stood on each date, spread and slippage in the first minutes measured and not assumed, borrow for shorts. If minutes are not available, test the same questions with open, high, low and close of the day and say what cannot be known. Work out the average move against the round trip first."
  ],
  [
    "ndx_rotation",
    "OWN THE RIGHT NASDAQ STOCKS. Rules that choose 5 to 15 of the Nasdaq-100 every week or month, on the list as it stood on each date (scripts/research/ndx_history, checked by its own script), companies that left included. Combine what is known: strength over 6 to 12 months, closeness to the high, report surprise, profit quality and growth from filings (as first filed), insider buying, fund flows, low turnover of names, and a market gate that decides how much to own. Machine ranking is welcome with rolling refits (scripts/research/round19/rescue_stocks has a first one, columns ndx10 to ndx50). The bar is QQQ with dividends, at equal swings: tech has gone up for ten years, so anything looks good. Average over all start days. Deliver also a daily pick list for the app: names, weight, reason, stop, and what such picks have earned."
  ],
  [
    "ndx_earnings",
    "NASDAQ REPORT SEASON. 58,661 report dates of US companies are on disk (8-K item 2.02, rounds 19 to 21). A drift after the gap alone was weak on large companies, so look elsewhere: what a report does to the companies that have not reported yet (same industry, suppliers, customers, chip makers after Taiwan's monthly sales, which arrive weeks earlier), the days before a report, the second report in a row that beats, guidance words, reports on crowded days, and the calm after. Measure from the first price that could be traded after the filing time. Large and middle-sized Nasdaq companies, lists as they stood, hedged with QQQ and unhedged. Count report days, not trades."
  ],
  [
    "ndx_rules",
    "THE RULE BOOK OF THE INDEX. Funds that follow the Nasdaq-100 must buy and sell on known days: the yearly change in December, the quarterly weights, special rebalances when a few companies weigh too much, replacements during the year, fast entry of new listings if the rules allow it, and Nasdaq stocks that join or leave the S&P 500 or the Russell. Build the table of announcement and effective dates from what is on disk (scripts/research/ndx_history/changes.json) and open sources, with the hour each notice was public. Test before, on and after each date, for joiners, leavers and those whose weight is cut. The change of December 2026 took effect days ago: say what your rule would have done and hold it out as the last check. Round 19's events lab tested index changes elsewhere: read it first."
  ],
  [
    "nasdaq_small",
    "SMALL NASDAQ COMPANIES. Filing Drift works there because few people read. Go on with facts that a small company must publish: notices that it no longer meets the listing rules, reverse splits, share sales, late reports, lock-ups, changes of auditor, spin-offs, first profit, new large contracts. Buy what is overlooked, and build a do-not-hold list from what sinks, for the books that already run. Rounds 20 and 21 hold filings and texts on disk (us_text, us_fundamentals, filing_drift_2); www.sec.gov is closed to our reader, so work with what is there and with open sources. Measured spreads, dead companies included, no short without a borrow price. Prices with 0 on days without a print are not prices."
  ],
  [
    "sure_calls",
    "WHEN CAN THE APP BE NEARLY SURE? Rassam wants to be right 99% of the time, 'or at the very least super duper accurate'. Find out honestly how far that goes. Take the signals, books, forecasts and picks we have, let a model refuse to answer unless it is confident, and draw the curve: how often it speaks against how often it is right, in rolling years, for direction, for 'will not fall more than x', for 'stays inside this range', for 'this stock should not be held', for carry collected over a month. Split conformal prediction and calibrated probabilities are the tools. For each statement: what 80, 90, 95 and 99% look like, how many calls a month remain, and what they earn after costs. A high hit rate bought with a tiny target and a far stop is a trap: always show the loss when wrong and the average result beside the hit rate. Deliver the statements that hold up as code that the app can show with a true percentage."
  ],
  [
    "green_days",
    "GREEN DAYS, GREEN WEEKS. Rassam wants profit on every day of the week. At a yearly Sharpe of 3, about 57% of days, 66% of weeks and 81% of months are green; nothing honest is green every day. Get as close as possible: build from the daily returns of all books of rounds 19 to 21 (scripts/research/round21/portfolio and same.py list the files) the account with the most green days, weeks and months, and its price in yearly return. Which books pay on the days the others lose? How much do carry, hedged and netted books help? Weights chosen in rolling years only, worst fall and worst day beside every figure, at double costs. No doubling down, no hiding losses by not closing them, no selling of far options. Show him three accounts: greenest, balanced, richest, with the share of green days, weeks and months each really had, and the longest red run to expect."
  ],
  [
    "bets",
    "SMALL MARKETS WITH AN ANSWER EVERY FEW MINUTES. Round 21 left two leads: 15-minute Bitcoin markets with one frozen rule (minutes 5 to 7, edge of 2 cents, quote and bars: +6.7 cents a bet on 147 held-out bets), and the lean seen in petrol markets, which may exist in other published numbers (jobless claims, airport passengers, Truflation). Read round21/wildcard and review_wildcard first. Collect new days since then as fresh proof, use real quotes with their size, the real fee table, and one rule fixed before you look. Weather markets are already closed: fair within the spread. Paper only, no accounts, reading public data only, and note what the venue's rules say about people in Indonesia."
  ],
  [
    "crypto_new",
    "COIN DATA NOBODY HERE HAS USED. Search first what rounds 10 to 21 tried (funding, premium, open interest, long and short ratios, listings, delistings, unlocks, on-chain gates, stablecoins, governance, attention, borrow rates, notices are done). Then find free sources that are new and have an honest history: forced liquidations by coin, the option market's prices beyond BTC and ETH, order-book depth archives, new perp exchanges and what trades there first, points and airdrop calendars, token holders of funds, spot fund flows by coin, basis on dated futures. Check each by year before trusting it. Many coins at once and hedged is what worked before; one chart at a time never did."
  ],
  [
    "wildcard",
    "ANYTHING. You are free. Read the dropped lists of rounds 19 to 21 so that you do not repeat them, then follow your best three ideas that no other lab of this round has, in any market the app covers, with a lean to the Nasdaq. Strange is good. Two ideas must use something other than price. One must turn a known loser into a use: an exit, a veto, a hedge, a place to park money. Try at least ten small tests before you choose the three."
  ]
]

const MINE = args.only.map(id => LABS.find(l => l[0] === id)).filter(Boolean)
if (MINE.length !== args.only.length) throw new Error('unknown lab id in args.only')

const LAB_OUT = { type: 'object', required: ['summary', 'trials', 'survivors', 'dead', 'faults', 'next'], properties: {
  summary: { type: 'string', description: 'at most 120 words, plain' },
  trials: { type: 'number' },
  survivors: { type: 'array', items: { type: 'object', required: ['name', 'tier', 'rule', 'rolling_cagr_pct', 'sharpe', 'max_dd_pct', 'win_rate_pct', 'avg_r', 'green_pct', 'independent_days', 'years', 'weakness', 'same_as', 'live_source', 'returns_csv', 'code'], properties: {
    name: { type: 'string' }, tier: { type: 'string', enum: ['WIN', 'MOONSHOT'] }, rule: { type: 'string', description: 'exact enough to rebuild from scratch' },
    rolling_cagr_pct: { type: 'number', description: '1x, after costs, rolling chain only' }, sharpe: { type: 'number' }, max_dd_pct: { type: 'number' },
    win_rate_pct: { type: ['number', 'null'] }, avg_r: { type: ['number', 'null'], description: 'average trade in units of its risk, null when the rule has no stop' },
    green_pct: { type: 'string', description: 'share of green days, weeks and months, and the worst day' },
    independent_days: { type: 'number', description: 'independent days or events behind the result' },
    years: { type: 'string', description: 'return by calendar year' }, weakness: { type: 'string' },
    same_as: { type: 'string', description: 'closest book of rounds 19 to 21 and its correlation, from same.py' },
    live_source: { type: 'string', description: 'free source that would feed it every day, or what is missing' },
    returns_csv: { type: 'string' }, code: { type: 'string' } } } },
  dead: { type: 'array', items: { type: 'string' }, description: 'idea: why, with a number' },
  faults: { type: 'array', items: { type: 'string' }, description: 'bugs found in the app, the data or the job queue' },
  next: { type: 'array', items: { type: 'string' }, description: 'what a later round should try, and why' } } }

const REVIEW_OUT = { type: 'object', required: ['verdicts'], properties: { verdicts: { type: 'array', items: { type: 'object',
  required: ['name', 'verdict', 'rebuilt_cagr_pct', 'rebuilt_sharpe', 'rebuilt_max_dd_pct', 'why'], properties: {
    name: { type: 'string', description: 'exactly as the lab wrote it' }, verdict: { type: 'string', enum: ['HOLDS', 'WEAKER', 'BROKEN', 'NOT_CHECKED'] },
    rebuilt_cagr_pct: { type: ['number', 'null'] }, rebuilt_sharpe: { type: ['number', 'null'] }, rebuilt_max_dd_pct: { type: ['number', 'null'] },
    rebuilt_years: { type: 'string', description: 'return by calendar year from your rebuild' },
    why: { type: 'string' }, corrected_returns_csv: { type: 'string', description: 'path, or empty' } } } } } }

// Two runs side by side, args.slots agents each: the Mac has 8 GB.
let running = 0
const queue = []
const enter = async () => { if (running >= args.slots) await new Promise(r => queue.push(r)); else running++ }
const leave = () => { const next = queue.shift(); if (next) next(); else running-- }

// An agent that dies (connection or plan limit) comes back as null. Wait longer each time, then let a new one go on from the folder.
const WAITS = [3, 6, 12, 24, 48, 60, 60, 60]
const pause = ms => typeof setTimeout === 'function' ? new Promise(r => setTimeout(r, ms)) : Promise.resolve()
async function sturdy(prompt, opts, folder) {
  for (let n = 0; n < 9; n++) {
    const again = n === 0 ? '' : `\n\nAn agent doing this job before you was cut off (attempt ${n + 1}). Its work is in ${folder}: read NOTES.md and the files there, trust nothing you cannot see in them, and go on from there.`
    let r = null
    await enter()
    try { r = await agent(prompt + again, { ...opts, label: n ? `${opts.label} (${n + 1})` : opts.label }) } catch (e) { log(`${opts.label}: ${e && e.message}`) } finally { leave() }
    if (r) return r
    log(`${opts.label} ended without a result, attempt ${n + 1}`)
    if (n < 8) await pause(WAITS[n] * 60000)
  }
  return null
}

const reviewPrompt = (id, claims) => `You are an independent reviewer in trading research round 22. Read ${DIR}/BRIEF.md. Lab "${id}" claims the results below. Try to break each one.

${claims}

Rebuild each rule from its description and the raw data with your own code, before you open the lab's code; then compare the two and explain every gap. Look for: use of future data, figures that were revised or published later than the lab assumes, dead or delisted names left out, fills that were not available, missing costs, tax, borrow or funding, bad price bars, years or parameters chosen after seeing them, results that hang on a few trades or one year, and returns that are only market exposure or leverage. If a claim fails because of a fault you can repair honestly, give the corrected numbers and save the corrected daily returns. Work in ${DIR}/review_${id}/ and write report.md there. Do not edit the lab's folder. Say NOT_CHECKED rather than guess.`
const review = (id, claims) => sturdy(reviewPrompt(id, claims), { label: `review:${id}`, phase: 'Review', schema: REVIEW_OUT }, `${DIR}/review_${id}/`)

phase('Labs')
const results = await
  pipeline(MINE,
    ([id, task]) => sturdy(`You run lab "${id}" of trading research round 22. Read ${DIR}/BRIEF.md first and follow it; ${DIR}/DATA.md lists every table on disk (long: search it, do not read it whole). Your folder: ${DIR}/${id}/ (create it if it is missing).

Mission: ${task}

Be bold and creative, and keep going past the first failure. Finish the whole lab yourself in this run: build, test, improve, write report.md, returns files and trials.csv. If you run a long job in the background, wait for it and read its result before you answer. An empty survivors list is a legitimate answer; an inflated one is not.`,
      { label: `lab:${id}`, phase: 'Labs', schema: LAB_OUT }, `${DIR}/${id}/`),
    async (lab, [id]) => {
      if (!lab) return { id, lab: null, review: null }
      if (!lab.survivors.length) return { id, lab, review: { verdicts: [] } }
      return { id, lab, review: await review(id, JSON.stringify(lab.survivors)) }
    })

const done = results.filter(Boolean)
const missing = MINE.map(l => l[0]).filter(id => !done.some(r => r.id === id && r.lab))
if (missing.length) log(`Labs without a result: ${missing.join(', ')}`)
const unreviewed = [...done.filter(r => r.lab && r.lab.survivors.length && !r.review).map(r => r.id)]
if (unreviewed.length) log(`Claims without a review: ${unreviewed.join(', ')}`)
const out = { missing, unreviewed, labs: done }

return out
