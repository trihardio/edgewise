// Who does what, in plain words, and the example questions: one click writes a complete task for a bot, so nobody starts
// from an empty box and nothing is sent by itself. `{symbol}` and `{tf}` are filled from the pickers above the examples.
// The text stays editable after it is written. Each ask matches work the bot's own subagents do (agents/<bot>/subagents/*.md).

/** `label` is the question as a person would ask it ({symbol} becomes the ticker); `task` is the text that goes in the box. */
export interface Ask { label: string; task: string }
/** `target`: whether the bot's work is about one symbol (the pickers show) or about the whole account or market.
 * `what` one line on its job, `when` to ask it, `back` what its answer holds (from agents/<bot>/prompt.md).
 * `took`: how long its finished runs in logs/runs/ took, read 2026-12-22; left out for a bot with no real run there. */
export interface AskSet { target: boolean; what?: string; when?: string; back?: string; took?: string; asks: Ask[] }

const FALLBACK: AskSet = {
  target: true,
  asks: [{ label: 'What do you make of {symbol}?', task: 'Analyse {symbol} on the {tf} chart. Lead with the verdict, then the evidence and what would change it.' }],
}

export const ASKS: Record<string, AskSet> = {
  research: {
    target: true,
    what: 'Studies one stock, coin, currency or commodity in depth.',
    when: 'You want to know if something is worth owning.',
    back: 'A verdict with a score, the numbers behind it, the price chart with its key levels, the case for and against, and what would change the answer.',
    took: '30 seconds to 8 minutes in 12 past runs',
    asks: [
      { label: 'Is {symbol} worth owning?', task: 'Research {symbol} on the {tf} chart: quality of the business or token, the technical map, sentiment and peers. Lead with the verdict and say what would change it.' },
      { label: 'What does the {symbol} chart say?', task: 'Map {symbol} top-down to the {tf} chart: structure, key levels, zones and volume profile. Say where the next trade would make sense.' },
      { label: 'Is {symbol} cheap or expensive?', task: 'Assess {symbol}: growth, balance sheet and valuation against 3 to 5 peers. Say whether the price already reflects it.' },
      { label: 'Is everyone already in {symbol}?', task: 'Read the narrative, attention and positioning on {symbol}. Is the trade crowded?' },
    ],
  },
  'trade-planner': {
    target: true,
    what: 'Works out where to get in, where to get out and how much to risk.',
    when: 'You are about to place a paper trade.',
    back: 'Take, wait or pass, with the entry, the stop, the targets, the size, a score out of 10 and the strongest case against.',
    asks: [
      { label: 'Plan a trade that wins if {symbol} rises', task: 'Build a long trade plan for {symbol} on the {tf} chart: thesis, invalidation, entry, stop, targets, R:R, size, confluence score and the strongest case against.' },
      { label: 'Plan a trade that wins if {symbol} falls', task: 'Build a short trade plan for {symbol} on the {tf} chart: thesis, invalidation, entry, stop, targets, R:R, size, confluence score and the strongest case against.' },
      { label: 'I want to buy {symbol}. What am I missing?', task: 'I want to buy {symbol} on the {tf} chart. Score the setup against the confluence checklist and give the strongest case against taking it.' },
      { label: 'Where would I get in and out of {symbol}?', task: 'Give the entry zone, stop and targets for {symbol} on the {tf} chart, from structure, zones and volume profile.' },
    ],
  },
  news: {
    target: true,
    what: 'Finds the news that moved a price and the events coming next.',
    when: 'A price jumped, or a busy week is ahead.',
    back: 'What happened, how much each item matters, whether the price already reflects it, and the dated events ahead.',
    took: '1 to 2.5 minutes in 3 past runs',
    asks: [
      { label: 'Why did {symbol} move this week?', task: 'What news moved {symbol} in the last 3 days? Score direction and size for each item and say whether it is already priced in.' },
      { label: 'What is coming up for {symbol}?', task: 'List the catalysts for {symbol} in the next 7 days: macro, earnings, dividends, corporate actions, unlocks.' },
      { label: 'What news matters to me today?', task: 'Write the short news brief for my watchlist and open plans: what matters today and why.' },
    ],
  },
  insider: {
    target: true,
    what: 'Follows company insiders, big holders and large crypto wallets.',
    when: 'You want to know who is buying and who is selling.',
    back: 'Who moved, when and how much, plus ownership risks that could trap a buyer.',
    asks: [
      { label: 'Who is buying or selling {symbol}?', task: 'Who is accumulating or distributing {symbol}? Cover insiders, large holders, foreign flow or large wallets, with dates.' },
      { label: 'Could big holders trap me in {symbol}?', task: 'Check holder concentration and contract or ownership risk for {symbol}. Flag anything that could trap a buyer.' },
      { label: 'Is {symbol} moving on or off exchanges?', task: 'Read net exchange inflow and outflow and the derivatives picture for {symbol} over the last 2 weeks.' },
    ],
  },
  backtest: {
    target: true,
    what: 'Tries a strategy on past prices, with fees, and does its best to break it.',
    when: 'You are about to trust a strategy.',
    back: 'The tests it passed and failed, how many trades that rests on, and one change to try next.',
    asks: [
      { label: 'Why did my last test on {symbol} fail?', task: 'Explain why the latest backtest on {symbol} {tf} did not pass its gates, and propose one change to test next.' },
      { label: 'Does my best strategy hold up on {symbol}?', task: 'Try to break my best strategy on {symbol} {tf}: walk-forward, held-out data, Monte Carlo, doubled costs and other symbols.' },
      { label: 'Can my strategy on {symbol} be tuned?', task: 'Search the parameters of my strategy on {symbol} {tf}, in-sample only, and prefer a stable plateau over a sharp peak.' },
    ],
  },
  'strategy-lab': {
    target: true,
    what: 'Turns a trading idea into exact rules, then looks for the holes in them.',
    when: 'You have an idea and want to know if it could work.',
    back: 'A written strategy, its first test results next to the pass marks, and what is still wrong with it.',
    took: '4 to 15 minutes in 10 past runs',
    asks: [
      { label: 'Design a strategy for {symbol}', task: 'Design a strategy for {symbol} on the {tf} chart. Write the full spec (bias, setup, trigger, stop, exits, sizing, hypothesis), then attack it for lookahead and overfitting.' },
      { label: 'What is wrong with my strategy on {symbol}?', task: 'Attack my selected strategy as it would run on {symbol} {tf}: lookahead, discretion leaks, overfitting risk, cost sensitivity.' },
      { label: 'Explain the idea behind my strategy', task: 'Explain the concept behind my selected strategy with rules that can be coded, and where it fails on {symbol}.' },
    ],
  },
  portfolio: {
    target: false,
    what: 'Looks at everything you hold together, and at the habits behind it.',
    when: 'Once a week, or when it feels like too much is open.',
    back: "Your positions at today's prices, any without a stop or a plan, limits that are broken, and what to fix.",
    asks: [
      { label: 'Are my open positions in order?', task: 'Review my open positions: mark them to market, flag any without a stop or a plan, and check exposure against my risk limits.' },
      { label: 'How well have I been trading?', task: 'Summarise my journal: expectancy, R-multiples by strategy and market, and how well I kept to my plans.' },
      { label: 'What three habits should I change?', task: 'From my journal and current risk, give the three process changes that would help most, with the evidence for each.' },
    ],
  },
  screener: {
    target: false,
    what: 'Scans the markets for setups that match the tested strategies. It works from the Screener screen.',
    when: 'You want something to look at.',
    back: 'A short list with the rules each one meets, or a plain skip.',
    asks: [
      { label: 'Which Indonesian stocks have a setup?', task: 'Hunt IDX stocks for live setups from my best-graded strategies. Take only stacked confirmation; otherwise skip.' },
      { label: 'Which US stocks have a setup?', task: 'Hunt US stocks for live setups from my best-graded strategies. Take only stacked confirmation; otherwise skip.' },
      { label: 'Which coins are moving, and why?', task: 'Screen exchange-listed coins: strength against BTC, volume expansion, open interest and funding extremes. Rank a short list.' },
      { label: 'Which new coins look safe enough to study?', task: 'Scan new DEX pairs for liquidity, momentum and safety, and exclude anything with rug risk.' },
    ],
  },
  lemma: {
    target: false,
    what: 'Answers any question about the markets in plain words.',
    when: 'You are not sure who to ask. Start here.',
    back: 'The answer first, the one or two details that matter most, then the charts and the sources.',
    took: 'under 2 minutes in 3 past runs',
    asks: [
      { label: 'Will the dollar get stronger or weaker?', task: 'Will the US dollar strengthen or weaken over the next year?' },
      { label: 'Where could gold be in a year?', task: 'Where could gold trade in a year, and what drives it?' },
      { label: 'Is a recession coming?', task: 'What does the bond market say about a recession?' },
    ],
  },
  world: {
    target: false,
    what: 'Explains the week across every market: stocks, currencies, gold, oil and crypto.',
    when: 'The week is over, or everything moved at once.',
    back: "The week's three to five themes, why the big moves happened, and one view per market with what would prove it wrong. A view is an opinion, not a forecast. It also saves the week's note, which Brief shows.",
    asks: [
      { label: 'What mattered in the markets this week?', task: 'week: latest. Write the world week note, then answer: the three to five themes, why each large move happened, and the strongest case against them.' },
      { label: 'What should I watch next week?', task: 'week: latest. Write the world week note, then answer: which dated events next week matter most, for which markets, and what would prove your views wrong.' },
      { label: 'What does this week mean for Indonesia?', task: 'week: latest. Write the world week note, then answer: what the week means for the IHSG, the rupiah and foreign flow, and what would change it.' },
    ],
  },
  'average-down': {
    target: true,
    what: 'For a trade that is losing: cut it, hold it or add to it.',
    when: 'Something you own fell and you want to buy more.',
    back: 'One answer with the maths: what gets you back to break-even, and what you lose if it keeps falling. No rule for adding has shown an edge in its tests.',
    took: '8 minutes in its one past run',
    asks: [
      { label: 'I am losing on {symbol}. Cut, hold or add?', task: 'I am under water on {symbol}. My average price is ___ and I hold ___ lots. Cut, hold or add? Show the maths: break-even, the loss at the cancel level, and the add judged as its own trade.' },
      { label: 'Build a plan to add to {symbol} in stages', task: 'Build a staged add plan for {symbol} (average price ___, ___ lots, account equity ___): one cancel level, two or three stages with their triggers, the targets, lots per stage. Refuse any stage under 2:1.' },
      { label: 'Check my plan for adding to {symbol}', task: 'Check this average-down plan for {symbol} (average price ___, ___ lots): cancel on a close under ___, stages ___, targets ___. Which stages pass as trades of their own, and what is the move today?' },
    ],
  },
  'pump-review': {
    target: true,
    what: 'Checks if a sharp rise looks real or pushed up on purpose.',
    when: 'Something just jumped and you feel you are missing out.',
    back: 'Manipulated, genuine or unclear, with the price pattern and the exchange notices behind it.',
    asks: [
      { label: 'Is {symbol} being pumped?', task: 'Review {symbol} for pump-and-dump signs: price and volume pattern, notices, ownership. Give a verdict with the evidence.' },
    ],
  },
}

export const asksFor = (botId: string): AskSet => ASKS[botId] ?? FALLBACK
export const fillAsk = (a: Ask, symbol: string, tf: string) => a.task.replaceAll('{symbol}', symbol).replaceAll('{tf}', tf)
/** The question on the button, about the ticker without its exchange. */
export const askLabel = (a: Ask, symbol: string) => a.label.replaceAll('{symbol}', symbol.split(':').pop() || 'it')

/** The Desk's first page: a question to start from, whoever answers it. `ask` indexes ASKS[bot].asks. Four each, so the four panels fill evenly. */
export const START: { title: string; asks: { bot: string; ask: number }[] }[] = [
  { title: 'Look into one stock or coin', asks: [{ bot: 'research', ask: 0 }, { bot: 'news', ask: 0 }, { bot: 'insider', ask: 0 }, { bot: 'pump-review', ask: 0 }] },
  { title: 'Plan a trade', asks: [{ bot: 'trade-planner', ask: 0 }, { bot: 'trade-planner', ask: 1 }, { bot: 'trade-planner', ask: 2 }, { bot: 'average-down', ask: 0 }] },
  { title: 'Understand the markets', asks: [{ bot: 'lemma', ask: 0 }, { bot: 'world', ask: 0 }, { bot: 'world', ask: 1 }, { bot: 'news', ask: 2 }] },
  { title: 'Check your own work', asks: [{ bot: 'portfolio', ask: 0 }, { bot: 'portfolio', ask: 2 }, { bot: 'backtest', ask: 0 }, { bot: 'strategy-lab', ask: 0 }] },
]

/** A bot does not remember its last answer, so a follow-up says which one it means, in the open: this text goes in the box. */
export const followUp = (task: string, conclusion: string) => {
  const cut = (t: string, n: number) => { const x = t.replace(/_{3,}/g, '…').replace(/\s+/g, ' ').trim(); return x.length > n ? x.slice(0, n - 1) + '…' : x }
  return `About your earlier answer to "${cut(task, 200)}"${conclusion ? ` (you concluded: "${cut(conclusion, 240)}")` : ''}: `
}

const list = new Intl.ListFormat('en', { type: 'conjunction' })
const either = new Intl.ListFormat('en', { type: 'disjunction' })
const MARKET: Record<string, string> = { us: 'US stocks', idx: 'Indonesian stocks', crypto: 'crypto', forex: 'currencies', commodity: 'commodities', memecoins: 'memecoins' }
/** The YAML's own condition as words: "market in [idx, us]" is "Only for Indonesian stocks and US stocks." An unknown one stays as written. */
export function onlyWhen(when: string) {
  const m = when.match(/^(\w+) (?:==|in) \[?([\w, -]+)\]?$/)
  if (!m) return `Only when ${when.replace(/_/g, ' ')}.`
  const vals = m[2].split(',').map((v) => v.trim())
  return /^markets?$/.test(m[1]) ? `Only for ${list.format(vals.map((v) => MARKET[v] ?? v))}.` : `Only when the ${m[1]} is ${either.format(vals)}.`
}
