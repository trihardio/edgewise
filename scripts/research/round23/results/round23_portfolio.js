export const meta = {
  name: 'round23-portfolio',
  description: 'Round 23: the reviewed survivors together with the books on paper, and an independent review of the mix.',
  phases: [{ title: 'Portfolio', detail: 'build the accounts, then rebuild them from scratch' }],
}

const DIR = args.root + '/scripts/research/round23' // args.root: the project folder on this machine
const WAITS = [2, 5, 10, 20]
const pause = ms => typeof setTimeout === 'function' ? new Promise(r => setTimeout(r, ms)) : Promise.resolve()
async function sturdy(prompt, opts, folder) {
  for (let n = 0; n < 5; n++) {
    const again = n === 0 ? '' : `\n\nAn agent doing this job before you was cut off (attempt ${n + 1}). Its work is in ${folder}: read NOTES.md and the files there, trust nothing you cannot see in them, and go on from there. Run date first: the end time did not move.`
    let r = null
    try { r = await agent(prompt + again, { ...opts, label: n ? `${opts.label} (${n + 1})` : opts.label }) } catch (e) { log(`${opts.label}: ${e && e.message}`) }
    if (r) return r
    log(`${opts.label} ended without a result, attempt ${n + 1}`)
    if (n < 4) await pause(WAITS[n] * 60000)
  }
  return null
}

const NOTE = args.note || ""
phase("Portfolio")
const portfolio = await sturdy(`You run the portfolio lab of trading research round 23. Read ${DIR}/BRIEF.md. Your folder: ${DIR}/portfolio/. End time: ${args.end} local, run date often; a smaller answer on time beats a full one late.

${DIR}/survivors.json lists every claim that has a review (${DIR}/results/all_final.json holds the full answers). Use the reviewer's numbers and corrected returns where they differ. The accounts to beat are round 22's: ${DIR}/../round22/portfolio/ (report.md, review.md, NOTES.md, and its simulator, which you reuse unchanged for old and new).

Answer first: which of the new results improve those accounts, and by how much (planned growth at the same bad-case fall, at 1x and 2x costs, with a range), and which are the same bet again. Changes to live books and account rules count as much as new books. Never glue returns of two simulators together, take one version of each bet, and put results whose price source or paper account is missing in a second table, "later". Then give the three accounts (steady, aggressive, moonshot) with the changes in: weights from earlier years only, rolled forward, expected returns shrunk for selection luck, block bootstrap, margin and currency limits, chance of losing half, share of green days, weeks and months, at double costs too. Say plainly when a gain is inside the noise. Save returns_<account>.csv and write report.md.\n\n${NOTE}`,
  { label: 'portfolio', phase: 'Portfolio', effort: 'high' }, `${DIR}/portfolio/`)
const portfolioReview = portfolio && await sturdy(`Independent reviewer, trading research round 23. Read ${DIR}/BRIEF.md and ${DIR}/portfolio/report.md. End time: ${args.reviewEnd} local, run date often. Rebuild the three proposed accounts from the return files with your own code, and try to break them: weights that saw the future, returns not shrunk for luck, leverage costs, correlations that rise in a crash, dates that do not line up across markets, books counted twice, returns glued together from two simulators. Check the claimed gain over round 22's accounts first. Write ${DIR}/portfolio/review.md and answer with the corrected growth, bad-case fall and chance of losing half for each account, the corrected gain, and what you could not check.`,
  { label: 'review:portfolio', phase: 'Portfolio', effort: 'high' }, `${DIR}/portfolio/`)
return { portfolio, portfolioReview }
