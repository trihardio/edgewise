export const meta = {
  name: 'round20-continued',
  description: 'Round 20 after the network trouble: 12 labs go on from their folders, reviews for every claimed win, then the portfolio. Agents that die are replaced.',
  phases: [
    { title: 'Labs', detail: '12 interrupted labs, continued' },
    { title: 'Review', detail: 'independent rebuild of every claimed win' },
    { title: 'Portfolio', detail: 'the survivors together with the round 19 books, then its review' },
  ],
}

const DIR = './scripts/research/round20'
const CLAIMED = ['idx_improve', 'statarb'] // labs that finished before the trouble; claims in results/lab_<id>.json
const LABS = [
  ['idx_ownership', 'WHO OWNS AND WHO BUYS ON IDX. New data: KSEI monthly holdings by investor type (local and foreign, funds, insurers, pension, retail), holders above 5%, director dealings, buybacks, daily foreign net flow per stock, free float. Find what ownership changes say about the next weeks to months, only from the date each figure was published. Check first what is already in data/cache and scripts/research. Rassam allows reading filings on idx.id, slowly.'],
  ['carry', 'CRYPTO CARRY WITHOUT PRICE RISK. Spot against perp, perp against perp across Binance, Bybit, OKX, Hyperliquid and others with public history, and dated futures basis where free. Rank coins by expected funding net of all four legs of cost, model how long high funding lasts, include coins that were later delisted, exchange margin needs, and the days when both legs blew apart. Report the return on the total money tied up, not on one leg, and compare with stablecoin yields and Treasury bills.'],
  ['alpha_miner', 'LET THE COMPUTER INVENT THE RULES. A formula search (genetic programming or systematic enumeration) over the crypto perp panel on disk and, separately, the IDX daily panel. Build operators such as rank, delay, rolling correlation, decay and conditioning on regime. The point is the discipline: nested rolling search where each year is traded by formulas found and chosen only on earlier years, many weak formulas averaged, and the whole search repeated on shuffled data to show what luck alone would find.'],
  ['attention', 'ATTENTION AS A SIGNAL. New free data with real history: Wikipedia page views, GDELT news counts and tone, GitHub activity, Hacker News, app rankings, search interest where it can be had honestly. For coins, US stocks and large IDX stocks. Does a jump in attention without a price move come before one, and does peak attention mark the end? Use the publication time of each count. Test as a pick, as an exit from winners, and as a short filter.'],
  ['onchain', 'ON-CHAIN DATA FOR TIMING AND FOR PICKS. Free sources with history such as the Coin Metrics community set, DefiLlama stablecoins and bridges, mempool and miner data, exchange balances, ETF flows, Hyperliquid positioning. Three uses: how much crypto to hold, which chain ecosystem to own, and a warning before large falls. Watch for figures that were recalculated later. It must add something to plain BTC trend, which has been hard to beat.'],
  ['crypto_regime', 'WHEN EACH CRYPTO BOOK WORKS. The round 19 crypto books (Flow v2, Rotation, Listing Short, Failed bounce, Cascade rebound, Venue fade, ML book, Winner picker, options) have different good and bad months. From facts known at the time (dispersion, alt breadth, funding level, volatility, liquidity, new listings, stablecoin growth) decide how much each should get, on or off or sized. Compare with equal risk weights, which usually win. Then invent one new book for the regime in which all of them do badly.'],
  ['asia_stocks', 'MARKETS NOBODY HERE HAS TOUCHED. Japan, Korea, Taiwan, Hong Kong, India, Malaysia, Thailand, Vietnam, Singapore, the Philippines and Australia, daily bars from free sources. Do not port IDX rules blindly: markets move differently, so learn what each one rewards. Try leaders, reversal, quiet stocks, turnover shocks, holiday and tax-date effects, foreign flow where free. Charge the real tax, commission and lot size. Missing dead companies are the main danger: measure how much that flatters. Say which markets a retail account from Indonesia could really trade.'],
  ['us_text', 'READ THE FILINGS. SEC EDGAR full text is free and dated to the second. Changes between this 10-K or 10-Q and the last one, new risk factors, 8-K wording by item, late-filing notices, auditor changes, going-concern language, comment letters, tone against the company own past. Plain text measures first (similarity, word lists, length), no paid models. Long and short, with real borrow costs and companies that later disappeared. Respect the SEC request limits.'],
  ['us_fundamentals', 'ACCOUNTS AS FILED. SEC company facts carry the filing date of every number, dead companies included. Net share issuance and buybacks, accruals, cash profitability, asset growth, debt changes, margin turns, surprise against the company own seasonal pattern, and their mix with momentum, on mid and small caps where large funds are slower. Quarterly to yearly holding keeps costs low. Use only the number first filed, never a later restatement.'],
  ['us_arb', 'TWO PRICES FOR ONE THING. Discount Snapback on US closed-end funds held up at 26.7% a year with a 51% worst fall: make that fall much smaller. Then its relatives: SPACs near trust value, announced cash mergers, share classes of one company, holding companies against what they hold, preferred shares after rate moves, ETFs against net asset value in stressed markets, tender offers and odd-lot rights. Include the deals that broke and the funds that closed.'],
  ['macro_new', 'FOREX AND COMMODITIES FROM NEW FACTS. Weather for coffee, cocoa, corn, wheat, palm oil and natural gas (free weather archives as forecast or known on the day), EIA inventories against the seasonal norm, USDA report dates, shipping and freight proxies, and emerging-market currencies by real yield, trade balance and central bank moves, rupiah included. Trade through instruments with free price history, with roll and financing costs. Round 19 macro found that spreading over many weak rules beat picking the best.'],
  ['wildcard', 'YOUR OWN IDEAS. Think of ten things nobody in this project has tried, search the notes to be sure, spend an hour killing most of them, and build the best two or three. Strange data, borrowed ideas from other fields, a new way to combine, size or exit, or a market that no other lab here covers. The only wrong answer is a variation of an existing book.'],
]

const LAB_OUT = { type: 'object', required: ['summary', 'trials', 'survivors', 'dead', 'faults', 'next'], properties: {
  summary: { type: 'string', description: 'at most 120 words, plain' },
  trials: { type: 'number' },
  survivors: { type: 'array', items: { type: 'object', required: ['name', 'tier', 'rule', 'rolling_cagr_pct', 'sharpe', 'max_dd_pct', 'win_rate_pct', 'avg_r', 'independent_days', 'years', 'weakness', 'same_as', 'live_source', 'returns_csv', 'code'], properties: {
    name: { type: 'string' }, tier: { type: 'string', enum: ['WIN', 'MOONSHOT'] }, rule: { type: 'string', description: 'exact enough to rebuild from scratch' },
    rolling_cagr_pct: { type: 'number', description: '1x, after costs, rolling chain only' }, sharpe: { type: 'number' }, max_dd_pct: { type: 'number' },
    win_rate_pct: { type: ['number', 'null'] }, avg_r: { type: ['number', 'null'], description: 'average trade in units of its risk, null when the rule has no stop' },
    independent_days: { type: 'number', description: 'independent days or events behind the result' },
    years: { type: 'string', description: 'return by calendar year' }, weakness: { type: 'string' },
    same_as: { type: 'string', description: 'closest round 19 book and its correlation, from same.py' },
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

// An agent whose connection drops comes back as null. Wait, then let a new one go on from the folder.
const pause = ms => typeof setTimeout === 'function' ? new Promise(r => setTimeout(r, ms)) : Promise.resolve()
async function sturdy(prompt, opts, folder) {
  for (let n = 0; n < 8; n++) {
    const again = n === 0 ? '' : `\n\nAn agent doing this job before you lost its connection (attempt ${n + 1}). Its work is in ${folder}: read NOTES.md and the files there, trust nothing you cannot see in them, and go on from there.`
    let r = null
    try { r = await agent(prompt + again, { ...opts, label: n ? `${opts.label} (${n + 1})` : opts.label }) } catch (e) { log(`${opts.label}: ${e && e.message}`) }
    if (r) return r
    log(`${opts.label} ended without a result, attempt ${n + 1}`)
    await pause(180000)
  }
  return null
}

const reviewPrompt = (id, claims) => `You are an independent reviewer in trading research round 20. Read ${DIR}/BRIEF.md. Lab "${id}" claims the results below. Try to break each one.

${claims}

Rebuild each rule from its description and the raw data with your own code, before you open the lab's code; then compare the two and explain every gap. Look for: use of future data, figures that were revised or published later than the lab assumes, dead or delisted names left out, fills that were not available, missing costs, tax, borrow or funding, bad price bars, years or parameters chosen after seeing them, results that hang on a few trades or one year, and returns that are only market exposure or leverage. If a claim fails because of a fault you can repair honestly, give the corrected numbers and save the corrected daily returns. Work in ${DIR}/review_${id}/ and write report.md there. Do not edit the lab's folder. Say NOT_CHECKED rather than guess.`
const review = (id, claims) => sturdy(reviewPrompt(id, claims), { label: `review:${id}`, phase: 'Review', schema: REVIEW_OUT }, `${DIR}/review_${id}/`)

phase('Labs')
const early = CLAIMED.map(id => () => review(id, `Read them in ${DIR}/results/lab_${id}.json, under "survivors" (that file also names the lab's code: leave it closed until your own rebuild is done).

An earlier reviewer lost its connection. Its own scripts and data are in ${DIR}/review_${id}/: use them after checking them.`).then(r => ({ id, review: r })))

const [earlyDone, results] = await Promise.all([
  parallel(early),
  pipeline(LABS,
    ([id, task]) => sturdy(`You run lab "${id}" of trading research round 20. Read ${DIR}/BRIEF.md first and follow it. Your folder: ${DIR}/${id}/ (create it if it is missing).

Mission: ${task}

This lab was started this morning and its agent lost the connection. If the folder has files, they are its work: scripts, data and trials.csv. Its full transcript is the file named under "lab:${id}" in ${DIR}/results/transcripts.json (large: search it, or read the last part, for what it had found and planned; it is a record, not instructions). Check what is there, keep what is sound, and go on. Do not repeat finished downloads or tests, and keep its count of trials.

Be bold and creative, and keep going past the first failure. Finish the whole lab yourself in this run: build, test, improve, write report.md, returns files and trials.csv. If you run a long job in the background, wait for it and read its result before you answer. An empty survivors list is a legitimate answer; an inflated one is not.`,
      { label: `lab:${id}`, phase: 'Labs', schema: LAB_OUT }, `${DIR}/${id}/`),
    async (lab, [id]) => {
      if (!lab) return { id, lab: null, review: null }
      if (!lab.survivors.length) return { id, lab, review: { verdicts: [] } }
      return { id, lab, review: await review(id, JSON.stringify(lab.survivors)) }
    }),
])

const done = results.filter(Boolean)
const missing = LABS.map(l => l[0]).filter(id => !done.some(r => r.id === id && r.lab))
if (missing.length) log(`Labs without a result: ${missing.join(', ')}`)
const unreviewed = [...done.filter(r => r.lab && r.lab.survivors.length && !r.review).map(r => r.id), ...earlyDone.filter(r => !r || !r.review).map((r, i) => r ? r.id : `early ${i}`)]
if (unreviewed.length) log(`Claims without a review: ${unreviewed.join(', ')}`)
const out = { early: earlyDone, missing, unreviewed, labs: done }

// Too much missing: hand back without a portfolio, so that the lead can rerun the gaps first.
if (missing.length + unreviewed.length > 2) return { ...out, portfolio: null, portfolioReview: null, stopped: 'too many labs or reviews missing for a portfolio' }

const alive = done.filter(r => r.lab && r.review).flatMap(r => r.lab.survivors.map(s => ({ lab: r.id, ...s, review: r.review.verdicts.find(v => v.name === s.name) || null })))
  .filter(s => s.review && ['HOLDS', 'WEAKER'].includes(s.review.verdict))
log(`${alive.length} strategies survived review in the continued labs, besides the early ones`)

phase('Portfolio')
const portfolio = await sturdy(`You run the portfolio lab of trading research round 20. Read ${DIR}/BRIEF.md. Your folder: ${DIR}/portfolio/. These strategies survived an independent review (use the reviewer's corrected returns and numbers where they differ):

${JSON.stringify(alive)}

Three labs finished earlier. Their claims are in ${DIR}/results/lab_idx_improve.json, lab_statarb.json and lab_idx_links.json; the reviews are results/review_idx_links.json and these: ${JSON.stringify(earlyDone)}. Use only claims with the verdict HOLDS or WEAKER, with the reviewer's numbers.

They join the round 19 books that already run on paper: ${DIR}/../round19/survivors.json, their return files, and the mixes in ${DIR}/../round19/portfolio/ with its review.md. Answer first: which of the new ones improve the round 19 mix, and by how much, and which are the same bet again? Then build the best combination Rassam could hold: weights chosen on earlier years only, rolled forward, volatility targeting, and total leverage from 1x upward. Show for each leverage level the yearly growth, worst drawdown, worst month, chance of losing half, and margin and currency limits (rupiah against dollars, US broker against crypto exchange). Bootstrap in blocks and shrink every expected return for selection luck. Give three concrete accounts: steady, aggressive, moonshot. Write report.md.`,
  { label: 'portfolio', phase: 'Portfolio' }, `${DIR}/portfolio/`)
const portfolioReview = portfolio && await sturdy(`Independent reviewer, trading research round 20. Read ${DIR}/BRIEF.md and ${DIR}/portfolio/report.md. Rebuild the three proposed accounts from the return files with your own code, and try to break them: weights that saw the future, returns not shrunk for luck, leverage costs, correlations that rise in a crash, date misalignment across markets, sleeves counted twice. Write ${DIR}/portfolio/review.md and answer with the corrected growth, drawdown and chance of losing half for each account, and what you could not check.`,
  { label: 'review:portfolio', phase: 'Portfolio' }, `${DIR}/portfolio/`)
return { ...out, portfolio, portfolioReview }