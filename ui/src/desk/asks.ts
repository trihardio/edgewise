// Quick asks: one click writes a complete task for a bot, so nobody starts from an empty box.
// `{symbol}` and `{tf}` are filled from the pickers above the task. The text stays editable after it is written.
// Each ask matches work the bot's own subagents do (agents/<bot>/subagents/*.md).

export interface Ask { label: string; task: string }
/** `target`: whether the bot's work is about one symbol (the pickers show) or about the whole account or market. */
export interface AskSet { target: boolean; asks: Ask[] }

const FALLBACK: AskSet = {
  target: true,
  asks: [{ label: 'Analyse it', task: 'Analyse {symbol} on the {tf} chart. Lead with the verdict, then the evidence and what would change it.' }],
}

export const ASKS: Record<string, AskSet> = {
  research: {
    target: true,
    asks: [
      { label: 'Full research', task: 'Research {symbol} on the {tf} chart: quality of the business or token, the technical map, sentiment and peers. Lead with the verdict and say what would change it.' },
      { label: 'Technicals', task: 'Map {symbol} top-down to the {tf} chart: structure, key levels, zones and volume profile. Say where the next trade would make sense.' },
      { label: 'Fundamentals', task: 'Assess {symbol}: growth, balance sheet and valuation against 3 to 5 peers. Say whether the price already reflects it.' },
      { label: 'Is it crowded?', task: 'Read the narrative, attention and positioning on {symbol}. Is the trade crowded?' },
    ],
  },
  'trade-planner': {
    target: true,
    asks: [
      { label: 'Plan a long', task: 'Build a long trade plan for {symbol} on the {tf} chart: thesis, invalidation, entry, stop, targets, R:R, size, confluence score and the strongest case against.' },
      { label: 'Plan a short', task: 'Build a short trade plan for {symbol} on the {tf} chart: thesis, invalidation, entry, stop, targets, R:R, size, confluence score and the strongest case against.' },
      { label: 'Check my idea', task: 'I want to buy {symbol} on the {tf} chart. Score the setup against the confluence checklist and give the strongest case against taking it.' },
      { label: 'Levels only', task: 'Give the entry zone, stop and targets for {symbol} on the {tf} chart, from structure, zones and volume profile.' },
    ],
  },
  news: {
    target: true,
    asks: [
      { label: 'What moved it', task: 'What news moved {symbol} in the last 3 days? Score direction and size for each item and say whether it is already priced in.' },
      { label: 'Next 7 days', task: 'List the catalysts for {symbol} in the next 7 days: macro, earnings, dividends, corporate actions, unlocks.' },
      { label: 'Morning brief', task: 'Write the short news brief for my watchlist and open plans: what matters today and why.' },
    ],
  },
  insider: {
    target: true,
    asks: [
      { label: 'Who is buying', task: 'Who is accumulating or distributing {symbol}? Cover insiders, large holders, foreign flow or large wallets, with dates.' },
      { label: 'Holder risk', task: 'Check holder concentration and contract or ownership risk for {symbol}. Flag anything that could trap a buyer.' },
      { label: 'Exchange flows', task: 'Read net exchange inflow and outflow and the derivatives picture for {symbol} over the last 2 weeks.' },
    ],
  },
  backtest: {
    target: true,
    asks: [
      { label: 'Why did it fail', task: 'Explain why the latest backtest on {symbol} {tf} did not pass its gates, and propose one change to test next.' },
      { label: 'Try to break it', task: 'Try to break my best strategy on {symbol} {tf}: walk-forward, held-out data, Monte Carlo, doubled costs and other symbols.' },
      { label: 'Tune it', task: 'Search the parameters of my strategy on {symbol} {tf}, in-sample only, and prefer a stable plateau over a sharp peak.' },
    ],
  },
  'strategy-lab': {
    target: true,
    asks: [
      { label: 'Design a strategy', task: 'Design a strategy for {symbol} on the {tf} chart. Write the full spec (bias, setup, trigger, stop, exits, sizing, hypothesis), then attack it for lookahead and overfitting.' },
      { label: 'Critique a spec', task: 'Attack my selected strategy as it would run on {symbol} {tf}: lookahead, discretion leaks, overfitting risk, cost sensitivity.' },
      { label: 'Explain a concept', task: 'Explain the concept behind my selected strategy with rules that can be coded, and where it fails on {symbol}.' },
    ],
  },
  portfolio: {
    target: false,
    asks: [
      { label: 'Review positions', task: 'Review my open positions: mark them to market, flag any without a stop or a plan, and check exposure against my risk limits.' },
      { label: 'Journal stats', task: 'Summarise my journal: expectancy, R-multiples by strategy and market, and how well I kept to my plans.' },
      { label: 'Three fixes', task: 'From my journal and current risk, give the three process changes that would help most, with the evidence for each.' },
    ],
  },
  screener: {
    target: false,
    asks: [
      { label: 'IDX setups', task: 'Hunt IDX stocks for live setups from my best-graded strategies. Take only stacked confirmation; otherwise skip.' },
      { label: 'US setups', task: 'Hunt US stocks for live setups from my best-graded strategies. Take only stacked confirmation; otherwise skip.' },
      { label: 'Crypto movers', task: 'Screen exchange-listed coins: strength against BTC, volume expansion, open interest and funding extremes. Rank a short list.' },
      { label: 'New pairs', task: 'Scan new DEX pairs for liquidity, momentum and safety, and exclude anything with rug risk.' },
    ],
  },
  'average-down': {
    target: true,
    asks: [
      { label: 'Cut, hold or add?', task: 'I am under water on {symbol}. My average price is ___ and I hold ___ lots. Cut, hold or add? Show the maths: break-even, the loss at the cancel level, and the add judged as its own trade.' },
      { label: 'Build an add plan', task: 'Build a staged add plan for {symbol} (average price ___, ___ lots, account equity ___): one cancel level, two or three stages with their triggers, the targets, lots per stage. Refuse any stage under 2:1.' },
      { label: 'Check my plan', task: 'Check this average-down plan for {symbol} (average price ___, ___ lots): cancel on a close under ___, stages ___, targets ___. Which stages pass as trades of their own, and what is the move today?' },
    ],
  },
  'pump-review': {
    target: true,
    asks: [
      { label: 'Is it a pump?', task: 'Review {symbol} for pump-and-dump signs: price and volume pattern, notices, ownership. Give a verdict with the evidence.' },
    ],
  },
}

export const asksFor = (botId: string): AskSet => ASKS[botId] ?? FALLBACK
export const fillAsk = (a: Ask, symbol: string, tf: string) => a.task.replaceAll('{symbol}', symbol).replaceAll('{tf}', tf)
