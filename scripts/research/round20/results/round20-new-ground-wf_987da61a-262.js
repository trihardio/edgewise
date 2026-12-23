export const meta = {
  name: 'round20-new-ground',
  description: 'Round 20: 16 strategy labs on new data, uses and markets, an independent reviewer for each lab that claims a win, then a portfolio with the round 19 books',
  phases: [
    { title: 'Labs', detail: '16 labs, six at a time' },
    { title: 'Review', detail: 'independent rebuild of every claimed win' },
    { title: 'Portfolio', detail: 'the survivors together with the round 19 books, then its review' },
  ],
}

const DIR = './scripts/research/round20'
const LABS = [
  ['idx_regime', 'WHEN TO BE IN IDX AT ALL. The clearest lesson of 19 rounds: the same IDX breakout earns when most stocks rise and loses when few do. Build the switch, not another entry: how much money should be in Indonesian stocks each day, from breadth, foreign flow, USD/IDR, Indonesian yields, coal, palm oil and nickel, EM equity ETFs, volatility and credit. Judge it two ways: as its own IHSG or LQ45-names book, and as an on/off or sizing switch on the daily returns of the existing IDX books (round19: idx52w, ml_idx, rescue_stocks, events). It must beat a plain 200-day average and a breadth rule, above all on worst fall and in weak years.'],
  ['idx_ownership', 'WHO OWNS AND WHO BUYS ON IDX. New data: KSEI monthly holdings by investor type (local and foreign, funds, insurers, pension, retail), holders above 5%, director dealings, buybacks, daily foreign net flow per stock, free float. Find what ownership changes say about the next weeks to months, only from the date each figure was published. Check first what is already in data/cache and scripts/research. Rassam allows reading filings on idx.id, slowly.'],
  ['idx_links', 'HOW IDX STOCKS PULL EACH OTHER. Business groups (Barito, Bakrie, Salim, Astra, Sinar Mas, Adaro and others), suppliers and customers, stocks that follow coal, nickel, palm oil, gold or oil with a delay, and index membership changes (LQ45, IDX30, IDX80, MSCI, FTSE) from dated announcements. Trade the laggard after the leader or the commodity has moved, and the forced buying and selling around index changes. Learn the links from earlier years only.'],
  ['idx_improve', 'MAKE THE IDX BOOKS SAFER WITHOUT KILLING THEM. IDX 52-week Leaders, Leaders Five, Neural Rank, Neural Three, Trend State and the Event book each fall 23% to 41% at worst. Work on what surrounds the picks: combining their votes into one book, sizing by liquidity and by the gap risk of limit-down days, spreading entry days, exits on group or sector breaks, holding fewer names when they move together, and what to do with idle rupiah. Goal: clearly more return for each point of worst fall than the best single book, at Rp 100m and at Rp 1bn.'],
  ['carry', 'CRYPTO CARRY WITHOUT PRICE RISK. Spot against perp, perp against perp across Binance, Bybit, OKX, Hyperliquid and others with public history, and dated futures basis where free. Rank coins by expected funding net of all four legs of cost, model how long high funding lasts, include coins that were later delisted, exchange margin needs, and the days when both legs blew apart. Report the return on the total money tied up, not on one leg, and compare with stablecoin yields and Treasury bills.'],
  ['statarb', 'CRYPTO RELATIVE VALUE. Residuals after the market and shared factors, clusters of coins in one sector, cointegrated pairs, a coin against its own ecosystem, lead-lag from large to small coins, at 1 hour to 5 days. Round 19 found that small moves lose to costs, so look for the few large dislocations that pay for a taker round trip, and test maker fills only with the adverse selection counted (resting orders fill on the losers). Include dead coins.'],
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

phase('Labs')
const results = await pipeline(LABS,
  ([id, task]) => agent(`You run lab "${id}" of trading research round 20. Read ${DIR}/BRIEF.md first and follow it. Your folder: ${DIR}/${id}/ (create it).

Mission: ${task}

Be bold and creative, and keep going past the first failure. Finish the whole lab yourself in this run: build, test, improve, write report.md, returns files and trials.csv. If you run a long job in the background, wait for it and read its result before you answer. An empty survivors list is a legitimate answer; an inflated one is not.`,
    { label: `lab:${id}`, phase: 'Labs', schema: LAB_OUT }),
  (lab, [id]) => {
    if (!lab) return { id, lab: null, review: null }
    if (!lab.survivors.length) return { id, lab, review: { verdicts: [] } }
    return agent(`You are an independent reviewer in trading research round 20. Read ${DIR}/BRIEF.md. Lab "${id}" claims the results below. Try to break each one.

${JSON.stringify(lab.survivors)}

Rebuild each rule from its description and the raw data with your own code, before you open the lab's code; then compare the two and explain every gap. Look for: use of future data, figures that were revised or published later than the lab assumes, dead or delisted names left out, fills that were not available, missing costs, tax, borrow or funding, bad price bars, years or parameters chosen after seeing them, results that hang on a few trades or one year, and returns that are only market exposure or leverage. If a claim fails because of a fault you can repair honestly, give the corrected numbers and save the corrected daily returns. Work in ${DIR}/review_${id}/ and write report.md there. Do not edit the lab's folder. Say NOT_CHECKED rather than guess.`,
      { label: `review:${id}`, phase: 'Review', schema: REVIEW_OUT }).then(review => ({ id, lab, review }))
  })

const done = results.filter(Boolean)
const missing = LABS.map(l => l[0]).filter(id => !done.some(r => r.id === id && r.lab))
if (missing.length) log(`Labs without a result: ${missing.join(', ')}`)
const unreviewed = done.filter(r => r.lab && r.lab.survivors.length && !r.review).map(r => r.id)
if (unreviewed.length) log(`Claims without a review: ${unreviewed.join(', ')}`)
const alive = done.filter(r => r.lab && r.review).flatMap(r => r.lab.survivors.map(s => ({ lab: r.id, ...s, review: r.review.verdicts.find(v => v.name === s.name) || null })))
  .filter(s => s.review && ['HOLDS', 'WEAKER'].includes(s.review.verdict))
log(`${alive.length} strategies survived review`)

phase('Portfolio')
let portfolio = null, portfolioReview = null
if (alive.length) {
  portfolio = await agent(`You run the portfolio lab of trading research round 20. Read ${DIR}/BRIEF.md. Your folder: ${DIR}/portfolio/. These strategies survived an independent review (use the reviewer's corrected returns and numbers where they differ):

${JSON.stringify(alive)}

They join the round 19 books that already run on paper: ${DIR}/../round19/survivors.json, their return files, and the mixes in ${DIR}/../round19/portfolio/ with its review.md. Answer first: which of the new ones improve the round 19 mix, and by how much, and which are the same bet again? Then build the best combination Rassam could hold: weights chosen on earlier years only, rolled forward, volatility targeting, and total leverage from 1x upward. Show for each leverage level the yearly growth, worst drawdown, worst month, chance of losing half, and margin and currency limits (rupiah against dollars, US broker against crypto exchange). Bootstrap in blocks and shrink every expected return for selection luck. Give three concrete accounts: steady, aggressive, moonshot. Write report.md.`,
    { label: 'portfolio', phase: 'Portfolio' })
  portfolioReview = await agent(`Independent reviewer, trading research round 20. Read ${DIR}/BRIEF.md and ${DIR}/portfolio/report.md. Rebuild the three proposed accounts from the return files with your own code, and try to break them: weights that saw the future, returns not shrunk for luck, leverage costs, correlations that rise in a crash, date misalignment across markets, sleeves counted twice. Write ${DIR}/portfolio/review.md and answer with the corrected growth, drawdown and chance of losing half for each account, and what you could not check.`,
    { label: 'review:portfolio', phase: 'Portfolio' })
}
return { alive, portfolio, portfolioReview, missing, unreviewed,
  labs: done.map(r => ({ id: r.id, summary: r.lab && r.lab.summary, trials: r.lab && r.lab.trials, dead: r.lab && r.lab.dead, faults: r.lab && r.lab.faults, next: r.lab && r.lab.next, verdicts: r.review && r.review.verdicts, reviewed: !!r.review })) }