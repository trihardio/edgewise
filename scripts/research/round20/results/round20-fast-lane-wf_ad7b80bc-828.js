export const meta = {
  name: 'round20-fast-lane',
  description: 'Round 20, second lane: us_arb, macro_new and wildcard go on from their folders, each claimed win reviewed at once',
  phases: [{ title: 'Labs', detail: '3 labs, continued' }, { title: 'Review', detail: 'independent rebuild of every claimed win' }],
}

const DIR = './scripts/research/round20'
const LABS = [
  ['us_arb', 'TWO PRICES FOR ONE THING. Discount Snapback on US closed-end funds held up at 26.7% a year with a 51% worst fall: make that fall much smaller. Then its relatives: SPACs near trust value, announced cash mergers, share classes of one company, holding companies against what they hold, preferred shares after rate moves, ETFs against net asset value in stressed markets, tender offers and odd-lot rights. Include the deals that broke and the funds that closed.'],
  ['macro_new', 'FOREX AND COMMODITIES FROM NEW FACTS. Weather for coffee, cocoa, corn, wheat, palm oil and natural gas (free weather archives as forecast or known on the day), EIA inventories against the seasonal norm, USDA report dates, shipping and freight proxies, and emerging-market currencies by real yield, trade balance and central bank moves, rupiah included. Trade through instruments with free price history, with roll and financing costs. Round 19 macro found that spreading over many weak rules beat picking the best.'],
  ['wildcard', 'YOUR OWN IDEAS. Think of ten things nobody in this project has tried, search the notes to be sure, spend an hour killing most of them, and build the best two or three. Strange data, borrowed ideas from other fields, a new way to combine, size or exit, or a market that no other lab here covers. The only wrong answer is a variation of an existing book.'],
]

const LAB_OUT = { type: 'object', required: ['summary', 'trials', 'survivors', 'dead', 'faults', 'next'], properties: {
  summary: { type: 'string', description: 'at most 120 words, plain' }, trials: { type: 'number' },
  survivors: { type: 'array', items: { type: 'object', required: ['name', 'tier', 'rule', 'rolling_cagr_pct', 'sharpe', 'max_dd_pct', 'win_rate_pct', 'avg_r', 'independent_days', 'years', 'weakness', 'same_as', 'live_source', 'returns_csv', 'code'], properties: {
    name: { type: 'string' }, tier: { type: 'string', enum: ['WIN', 'MOONSHOT'] }, rule: { type: 'string', description: 'exact enough to rebuild from scratch' },
    rolling_cagr_pct: { type: 'number', description: '1x, after costs, rolling chain only' }, sharpe: { type: 'number' }, max_dd_pct: { type: 'number' },
    win_rate_pct: { type: ['number', 'null'] }, avg_r: { type: ['number', 'null'], description: 'average trade in units of its risk, null when the rule has no stop' },
    independent_days: { type: 'number', description: 'independent days or events behind the result' }, years: { type: 'string', description: 'return by calendar year' },
    weakness: { type: 'string' }, same_as: { type: 'string', description: 'closest round 19 book and its correlation, from same.py' },
    live_source: { type: 'string', description: 'free source that would feed it every day, or what is missing' }, returns_csv: { type: 'string' }, code: { type: 'string' } } } },
  dead: { type: 'array', items: { type: 'string' }, description: 'idea: why, with a number' },
  faults: { type: 'array', items: { type: 'string' }, description: 'bugs found in the app, the data or the job queue' },
  next: { type: 'array', items: { type: 'string' }, description: 'what a later round should try, and why' } } }

const REVIEW_OUT = { type: 'object', required: ['verdicts'], properties: { verdicts: { type: 'array', items: { type: 'object',
  required: ['name', 'verdict', 'rebuilt_cagr_pct', 'rebuilt_sharpe', 'rebuilt_max_dd_pct', 'why'], properties: {
    name: { type: 'string', description: 'exactly as the lab wrote it' }, verdict: { type: 'string', enum: ['HOLDS', 'WEAKER', 'BROKEN', 'NOT_CHECKED'] },
    rebuilt_cagr_pct: { type: ['number', 'null'] }, rebuilt_sharpe: { type: ['number', 'null'] }, rebuilt_max_dd_pct: { type: ['number', 'null'] },
    rebuilt_years: { type: 'string', description: 'return by calendar year from your rebuild' }, why: { type: 'string' },
    corrected_returns_csv: { type: 'string', description: 'path, or empty' } } } } } }

const pause = ms => typeof setTimeout === 'function' ? new Promise(r => setTimeout(r, ms)) : Promise.resolve()
async function sturdy(prompt, opts, folder) {
  for (let n = 0; n < 8; n++) {
    const again = n === 0 ? '' : `\n\nAn agent doing this fast lane job before you lost its connection (attempt ${n + 1}). Its work is in ${folder}: read NOTES.md and the files there, trust nothing you cannot see in them, and go on from there.`
    let r = null
    try { r = await agent(prompt + again, { ...opts, label: n ? `${opts.label} (${n + 1})` : opts.label }) } catch (e) { log(`${opts.label}: ${e && e.message}`) }
    if (r) return r
    log(`${opts.label} ended without a result, attempt ${n + 1}`)
    await pause(60000)
  }
  return null
}

phase('Labs')
const labs = await pipeline(LABS,
  ([id, task]) => sturdy(`You run lab "${id}" of trading research round 20, in the fast lane. Read ${DIR}/BRIEF.md first and follow it. Your folder: ${DIR}/${id}/.

Mission: ${task}

This lab was started this morning and its agents lost the connection. The files in the folder are their work: scripts, data, NOTES.md and trials.csv. Check what is there, keep what is sound, and go on. Do not repeat finished downloads or tests, and keep the count of trials. The connection is good again since 15:10.

Be bold and creative, and keep going past the first failure. Finish the whole lab yourself in this run: build, test, improve, write report.md, returns files and trials.csv. If you run a long job in the background, wait for it and read its result before you answer. Before you answer, also save your full answer as JSON in ${DIR}/results/fast_lab_${id}.json. An empty survivors list is a legitimate answer; an inflated one is not.`,
    { label: `lab:${id}`, phase: 'Labs', schema: LAB_OUT }, `${DIR}/${id}/`),
  async (lab, [id]) => {
    if (!lab) return { id, lab: null, review: null }
    if (!lab.survivors.length) return { id, lab, review: { verdicts: [] } }
    const review = await sturdy(`You are an independent reviewer in trading research round 20, fast lane. Read ${DIR}/BRIEF.md. Lab "${id}" claims the results below. Try to break each one.

${JSON.stringify(lab.survivors)}

Rebuild each rule from its description and the raw data with your own code, before you open the lab's code; then compare the two and explain every gap. Look for: use of future data, figures that were revised or published later than the lab assumes, dead or delisted names left out, fills that were not available, missing costs, tax, borrow or funding, bad price bars, years or parameters chosen after seeing them, results that hang on a few trades or one year, and returns that are only market exposure or leverage. If a claim fails because of a fault you can repair honestly, give the corrected numbers and save the corrected daily returns. Work in ${DIR}/review_${id}/ and write report.md there. Do not edit the lab's folder. Before you answer, also save your full answer as JSON in ${DIR}/results/fast_review_${id}.json. Say NOT_CHECKED rather than guess.`,
      { label: `review:${id}`, phase: 'Review', schema: REVIEW_OUT }, `${DIR}/review_${id}/`)
    return { id, lab, review }
  })
return labs