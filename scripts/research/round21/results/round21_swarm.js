export const meta = {
  name: 'round21-swarm',
  description: 'Round 21: 17 labs on new uses, new data and new markets, a review of every claimed win. The portfolio is its own run.',
  phases: [
    { title: 'Labs', detail: 'half of the 17 labs a run' },
    { title: 'Review', detail: 'independent rebuild of every claimed win' },
  ],
}

const DIR = './scripts/research/round21'
const LABS = [
  ["one_account", "ALL BOOKS IN ONE ACCOUNT. 43 books trade on paper, each paying its own costs, and many hold the same coins or stocks on opposite sides. Rebuild the daily target weights of the crypto books (rounds 19 and 20) on the same days, net them into one account, and measure what netting, a no-trade band, slower rebalancing, a better hour and resting orders with honest fill rules each save. Then the same for the IDX books (lots, ticks, one position per stock) and the US books. The answer Rassam needs: how much more would the same signals earn with one shared order book, by year, and which books are then not worth their cost? Round 20 portfolio mixed return series; it never netted positions."],
  ["vetoes", "DO NOT HOLD. Many facts failed as a strategy but marked losers clearly. Use them as vetoes and forced exits inside the existing long books, not as shorts: on IDX, director sales in the last 60 sessions, special-board letter E, announced MSCI deletions, fresh LQ45 or IDX30 joiners; in the US, the filings that Paper Sellers short used, late-filing notices, material weakness, before Insider Scorecard, Filing Drift and Discount Snapback buy; in coins, team and fund sell posts, borrow cost over 100% a year, coming unlocks, before Flow, Winner Picker, Rotation and Big Money Lean go long. The data is on disk in round 20 folders (idx_ownership, idx_links, us_text, insider_crypto, wildcard). Compare each changed book with itself and with random vetoes of the same number."],
  ["hourly_miner", "MINE THE HOURS. The random-search-and-average procedure of round 20 (scripts/research/round20/alpha_miner) worked on daily crypto bars, and its menu of facts limited it, not its search. Run it on hourly bars with holds of 8 hours to 3 days: many more independent decisions. Measure the average move against the round trip before anything else. Add facts that daily bars cannot see: time of day, the hour of funding, how a coin behaves in the hours after a market jump, taker buying by hour. Coins as listed on each date, dead ones included."],
  ["idx_reports", "IDX COMPANY REPORTS ON THE DAY THEY ARE FILED. Filing Drift works on small US stocks because few people read their filings on the day. IDX has quarterly reports with a filing time. Find what is on disk first (idx.id disclosures from rounds 13 to 20, round 18 profit book), then build: surprise against the company own season, margin turns, cash against profit, late filers, dividends proposed, with the number as first filed. Long only, bought at the next open or later, IDX costs. Rassam allowed reading filings on idx.id on 2026-12-23; still go slowly and stop if it refuses."],
  ["idx_fast_strength", "IDX SHORT-TERM STRENGTH, CHEAPLY. The largest raw effect round 20 found on IDX: in the best fifth of market states the strongest fifth by 20-day return made 1.7% a week before costs, in both halves of the years, and costs ate it. Find a way to keep it: enter only names the slower books want anyway, use it to time their entries and exits, hold winners longer, trade weekly with a wide band, choose names by spread and tick size, buy at the day average or in the closing auction. Judge against the IDX Vote Book and 52-week Leaders on the same days."],
  ["monthly_sales", "FORCED MONTHLY FACTS. Taiwan monthly sales gave two strategies that hold up. Go further with the same kind of fact: buy on the day each company publishes instead of on the 11th (a signal one month late made 15.2% instead of 22.8%, so speed matters), surprise against the season, and add the missing P/E file of the second board. Then look for monthly or weekly company figures that others must publish: Japanese retailers and restaurants, Korean 10-day exports by product, Macau casinos, US trucking and airline traffic, car makers. mopsov.twse.com.tw is closed to scripts by its robots.txt: do not read it, use the open data files or FinMind. Real tax, commission and lot size, dead companies included."],
  ["reachable_asia", "FOUR MARKETS A BROKER REALLY OFFERS HIM. Hong Kong, Singapore, Australia and Malaysia had no stock-level test in round 20. Singapore has free daily files with bid and ask since 2001. Learn what each market rewards instead of carrying IDX rules over: quiet stocks, dividends, tax-loss dates (Sydney in June and July looked strong at t 4.2, but dead names were missing), buybacks announced daily in Hong Kong, director dealings, price-to-book, new listings. Missing dead companies are the main danger: measure how much that flatters."],
  ["etf_flows", "RETAIL MONEY IN LEVERAGED FUNDS. ProShares and other issuers publish daily share counts for all their funds, timely and, in the copies checked, unrevised. Nobody here has used them. Flows in TQQQ, SQQQ, UVXY, SVXY, UCO, SCO, BOIL, KOLD, the leveraged gold and bond funds and single-stock funds: follow or fade, as a clock for the index, for the commodity, for volatility, and the forced end-of-day rebalancing trade of these funds. Know when each count is published. Free prices, long history since 2006."],
  ["index_options", "US INDEX OPTIONS WITH TWO KEYS. In crypto the As-One Seller sells options only when implied volatility is high and coins move as one. US index options have decades more history: sell or buy only when VIX, its term structure and stock correlation agree. Use free data honestly: Cboe index and VIX histories, Cboe benchmark indices (PUT, BXM, CNDR, VXTH and others), VIX futures settlement files, and SVXY or VXX with their real history including February 2018. If full option prices cannot be had for free, trade what can be had and say so. Tail losses decide this lab: show the worst day at every size."],
  ["filing_drift_2", "BUY THE NEWS EARLIER. Filing Drift (19.2% a year on paper rules) reads the 10-Q. The same numbers are often in the earnings press release, exhibit 99.1 of an 8-K item 2.02, days before. Parse the main figures from it, test entry then against entry at the 10-Q, at the next open, and with an IWM hedge when small companies lag. Then new risk-factor sentences and going-concern language in small companies, for a do-not-buy list. SEC EDGAR is free and stamped to the second: at most 8 requests a second, one at a time. Fetch only what the test needs."],
  ["more_venues", "MORE EXCHANGES. Three open questions from round 20 with one data job. (1) Small-Coin Carry with Gate, KuCoin and MEXC as extra short venues, with a cap per exchange and the loss if one exchange fails. (2) The same coin on Binance and Bybit during cascades: how far do prices part, for how long, and who gets filled? (3) Big Money Lean on all OKX coins and on Gate, with a cap on what one coin may earn or lose, because without 2026 its reviewer expected only 3% a year."],
  ["coin_calendar", "DATED EVENTS ON COINS WITH A KNOWN HOUR. Kick-off Short works because buyers rush in before a known hour and leave after it. Find more: airdrop snapshots, token swaps and renames, mainnet launches and upgrades announced with a block or time, exchange campaigns and trading competitions, conferences, governance votes, buyback and burn dates, futures contract changes. Free notice archives with their real publication time. Both sides: long before, short after, hedged with the market."],
  ["physical_weekly", "WEEKLY PHYSICAL FLOWS. Gas storage and crop export sales had an edge in round 20; monthly reports did not. Try weekly series with a long first-print history: grain inspections, ethanol stocks and production, export sales by buyer country (China, new buyers), crop progress, hog and cattle slaughter, refinery runs, rig counts, freight on the river. No account or key: api.data.gov needs a key Rassam skipped, so use keyless archives. Combine with the round 20 crop and gas rules only at the end, and trade contracts or funds with a free live price."],
  ["calendar_money", "MONEY THAT MUST MOVE ON A DATE. Quarter Opener buys IDX at quarter starts. Test the family in fresh markets: quarter and year starts in country funds (EWZ, EIDO, EEM, MCHI and others looked like t 1.8 to 3.4), pension and index rebalancing, option expiry, tax dates by country, Ramadan and Lebaran, holidays before long closures, bond index month ends, dividend reinvestment days. These markets move together, so count dates and not trades. One small account that trades only on such days is the goal."],
  ["slow_money", "MONTHS TO YEARS. Everything on paper decides daily or weekly, but Rassam also asks where markets go over months and years. Build one slow account over IHSG, IDX value and dividend stocks, S&P 500, Nasdaq, gold, bitcoin, Treasury bills and rupiah bills, decided monthly or quarterly: trend, valuation known at the time, yields, real rates, breadth, and the bitcoin cycle with its tiny sample stated plainly. In rupiah and in dollars. Target: more than the S&P 500 with half its worst fall, on a rolling choice. Base rates and ranges by horizon exist since this morning (D-240, src/lemma/brief/horizons.py): reuse them, do not redo them. That study found no direction edge for single signals, so the gain has to come from the mix, the sizing and smaller falls, not from calling the direction."],
  ["calm_coins", "CALM COINS AGAINST WILD ONES. One lead from this morning's forecast study (D-240), seen after its test and before fees: each month the calmest fifth of coins beat the wildest by about 3% (perps after funding 2.6%, 90% interval 0.0 to 5.5), in all five test years, but it made -0.5% on 2019 to mid-2022 and lost 19% in its worst month, because rare huge winners sit on the short side. Round 20 statarb found a similar book at Sharpe 1.5 before funding and 0.3 after. Those years are seen, so look for fresh proof first: other exchanges, spot pairs from 2017, coins outside the study, December 2026. Then ask what makes the short side survivable: hold shorts as sold, cap what one coin can cost, many small shorts, a stop, short through the market basket instead of single coins, skip coins with high short funding. Also test the long side alone hedged with bitcoin, and calmness as a filter inside Flow, Winner Picker and Big Money Lean. If fees and real shorts kill it, say so early and stop."],
  ["wildcard", "YOUR OWN IDEAS. Think of ten things nobody in this project has tried, search the notes to be sure, kill most of them quickly, and build the best two or three. Strange data, ideas borrowed from other fields, a new way to combine, size or exit, or a market that no other lab here covers. The only wrong answer is a variation of an existing book."],
]

const MINE = args.only.map(id => LABS.find(l => l[0] === id)).filter(Boolean)
if (MINE.length !== args.only.length) throw new Error('unknown lab id in args.only')

const LAB_OUT = { type: 'object', required: ['summary', 'trials', 'survivors', 'dead', 'faults', 'next'], properties: {
  summary: { type: 'string', description: 'at most 120 words, plain' },
  trials: { type: 'number' },
  survivors: { type: 'array', items: { type: 'object', required: ['name', 'tier', 'rule', 'rolling_cagr_pct', 'sharpe', 'max_dd_pct', 'win_rate_pct', 'avg_r', 'independent_days', 'years', 'weakness', 'same_as', 'live_source', 'returns_csv', 'code'], properties: {
    name: { type: 'string' }, tier: { type: 'string', enum: ['WIN', 'MOONSHOT'] }, rule: { type: 'string', description: 'exact enough to rebuild from scratch' },
    rolling_cagr_pct: { type: 'number', description: '1x, after costs, rolling chain only' }, sharpe: { type: 'number' }, max_dd_pct: { type: 'number' },
    win_rate_pct: { type: ['number', 'null'] }, avg_r: { type: ['number', 'null'], description: 'average trade in units of its risk, null when the rule has no stop' },
    independent_days: { type: 'number', description: 'independent days or events behind the result' },
    years: { type: 'string', description: 'return by calendar year' }, weakness: { type: 'string' },
    same_as: { type: 'string', description: 'closest round 19 or 20 book and its correlation, from same.py' },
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

const reviewPrompt = (id, claims) => `You are an independent reviewer in trading research round 21. Read ${DIR}/BRIEF.md. Lab "${id}" claims the results below. Try to break each one.

${claims}

Rebuild each rule from its description and the raw data with your own code, before you open the lab's code; then compare the two and explain every gap. Look for: use of future data, figures that were revised or published later than the lab assumes, dead or delisted names left out, fills that were not available, missing costs, tax, borrow or funding, bad price bars, years or parameters chosen after seeing them, results that hang on a few trades or one year, and returns that are only market exposure or leverage. If a claim fails because of a fault you can repair honestly, give the corrected numbers and save the corrected daily returns. Work in ${DIR}/review_${id}/ and write report.md there. Do not edit the lab's folder. Say NOT_CHECKED rather than guess.`
const review = (id, claims) => sturdy(reviewPrompt(id, claims), { label: `review:${id}`, phase: 'Review', schema: REVIEW_OUT }, `${DIR}/review_${id}/`)

phase('Labs')
const results = await
  pipeline(MINE,
    ([id, task]) => sturdy(`You run lab "${id}" of trading research round 21. You belong to the swarm run: the lab is yours, and the section "Moved labs" of the brief is not for you. Read ${DIR}/BRIEF.md first and follow it; ${DIR}/DATA.md lists every table on disk (long: search it, do not read it whole). Your folder: ${DIR}/${id}/ (create it if it is missing).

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
