export const meta = {
  name: 'round22-portfolio',
  description: 'Round 22: the reviewed survivors together with the books on paper, then an independent review of the mix.',
  phases: [{ title: 'Portfolio', detail: 'build the accounts, then rebuild them from scratch' }],
}

const DIR = './scripts/research/round22'
// Five agents at once: the Mac has 8 GB.
let running = 0
const queue = []
const enter = async () => { if (running >= 5) await new Promise(r => queue.push(r)); else running++ }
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

phase('Portfolio')
const portfolio = await sturdy(`You run the portfolio lab of trading research round 22. Read ${DIR}/BRIEF.md. Your folder: ${DIR}/portfolio/. These strategies survived an independent review (use the reviewer's corrected returns and numbers where they differ):

the list in ${DIR}/survivors.json (read it; ${DIR}/results/all_final.json holds every claim with its review)

They join the books that already run on paper: survivors.json of ${DIR}/../round19/ and ${DIR}/../round20/, survivors_final.json of ${DIR}/../round21/, with their return files (use the reviewers' corrected ones). The accounts to beat are round 21's: planned 13.8, 18.5 and 21.0% a year with a bad-case fall of 28, 38 and 44% (${DIR}/../round21/portfolio/review.md; corrected returns in ${DIR}/../round21/review_portfolio/returns_<account>_corrected.csv, not the lab's own files). Labs of this round corrected some old books (idx_dead, paper_gap, coin_books_2, us_books_2, green_days): read their report.md and reviews and use the corrected returns. Mind these: (1) the three Green Days accounts are mixes of the other books, not extra sleeves: use them as a comparison, never inside the mix. (2) Several claims are versions of one bet (Lean All Exchanges, both lean accounts, Crowd Fade, Big Money Lean; Filing Drift and its fresh form; Vote Book and its sooner form; IDX Year-High Leaders and 52-week Leaders): take one of each. (3) Crash Net stood 53% down inside 10 October 2025 with 98% invested: no leverage on it, and count such intraday falls in the worst case. (4) TruEV Early Bird earns a few hundred dollars at most: leave it out. (5) Another agent is measuring how much missing dead companies flatter Filing Drift and Insider Scorecard, in ${DIR}/review_us_dead/. Build everything else first, then use its returns_<book>_dead_in.csv; do not finish before its report.md exists, unless it is still missing two hours after you started: then say so and cut those books by 3.4 points a year. (6) Books whose live price source or paper account does not exist yet count only in a second table, "later". Save each account's daily returns as returns_<account>.csv. Compare old and new in ONE simulator; never glue returns of two simulators together. Answer first: which of the new ones improve the round 21 accounts, and by how much, and which are the same bet again? Then build the best combination Rassam could hold: weights chosen on earlier years only, rolled forward, volatility targeting, and total leverage from 1x upward. Show for each leverage level the yearly growth, worst drawdown, worst month, chance of losing half, and margin and currency limits (rupiah against dollars, US broker against crypto exchange). Bootstrap in blocks and shrink every expected return for selection luck. Give three concrete accounts: steady, aggressive, moonshot. Rassam asked for green days: for each account show the share of green days, weeks and months, the worst day and the longest red run to expect, at double costs too. Write report.md.`,
  { label: 'portfolio', phase: 'Portfolio' }, `${DIR}/portfolio/`)
const portfolioReview = portfolio && await sturdy(`Independent reviewer, trading research round 22. Read ${DIR}/BRIEF.md and ${DIR}/portfolio/report.md. Rebuild the three proposed accounts from the return files with your own code, and try to break them: weights that saw the future, returns not shrunk for luck, leverage costs, correlations that rise in a crash, date misalignment across markets, sleeves counted twice, returns glued together from two simulators. Rebuild the share of green days, weeks and months too. Write ${DIR}/portfolio/review.md and answer with the corrected growth, drawdown and chance of losing half for each account, and what you could not check.`,
  { label: 'review:portfolio', phase: 'Portfolio' }, `${DIR}/portfolio/`)
return { portfolio, portfolioReview }