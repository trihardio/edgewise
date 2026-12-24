// Where everything is. One list for three uses: the walkthrough shows the entries in this order (Tour.tsx), Pip answers
// "where is ...?" from it, and both open the place and point at it (Tour.tsx). `tab` is the tab to press on the screen and
// `at` the heading or name of the part to point at. A part without `is` is known to Pip but not a stop on the walkthrough.
import type { View } from '../lib/store'

export interface Place {
  id: string
  view: View
  name: string
  is?: string // what it is, in plain words
  use?: string // what to do with it
  tab?: string // starts with, as the tab reads to a screen reader
  press?: string // the tab's label on screen, when it is shorter than its full name
  at?: string // starts with: a heading, or the aria-label of a part; '' or missing points at the tab
  words?: string[] // what else people call it
}

/** The screen's own entry comes first in each group: the walkthrough points at its button in the bar on top. */
export const PLACES: Place[] = [
  { id: 'today', view: 'hub', name: 'Today', is: 'Your start page: what matters right now, in one look.', use: 'Open the app here each day, then follow whatever catches your eye.', words: ['home', 'start', 'hub', 'start page', 'dashboard'] },
  { id: 'today-setups', view: 'hub', name: 'Setups found today', at: 'Setups found today', is: 'Stocks and coins that match a trading rule today.', use: 'Click one to see its chart, where to get in and where to get out.', words: ['setups', 'todays setups', 'signals'] },
  { id: 'today-calendar', view: 'hub', name: 'Coming up', at: 'Coming up', is: 'The next economic releases, with their times.', use: 'Prices often jump at these times. Know them before you trade.', words: ['coming up', 'upcoming events'] },
  { id: 'today-practice', view: 'hub', name: 'Practice account', at: 'Practice account', is: 'Pretend money at real prices.', use: 'Lemma never sends a real order from here. Practise first and see if it works.', words: ['practice account', 'paper account', 'paper trading', 'demo account'] },

  { id: 'watchlist', view: 'home', name: 'Watchlist', is: 'The stocks, coins, currencies and commodities you follow.', use: 'Click a name to see its price, a quick chart and its key levels.', words: ['my symbols', 'favourites', 'favorites', 'watch list'] },
  { id: 'watchlist-levels', view: 'home', name: 'Key levels', at: 'Key levels', is: 'Prices where this one turned around before.', use: 'They are common places to put an entry, a stop or a target.', words: ['key levels', 'support and resistance', 'support', 'resistance'] },

  { id: 'chart', view: 'chart', name: 'Chart', is: 'The full price chart, for a closer look.', use: 'Type any symbol while you are here and the chart changes to it.', words: ['charts', 'price chart', 'candles', 'candlestick chart'] },
  { id: 'chart-tools', view: 'chart', name: 'Drawing tools', at: 'Drawing tools', is: 'Lines, boxes and marks to draw on the chart.', use: 'Pick one, then click on the chart to place it.', words: ['drawing tools', 'draw', 'trend line', 'trendline', 'fibonacci'] },
  { id: 'chart-side', view: 'chart', name: 'Side panels', at: 'Side panels', is: 'Your watchlist, alerts, news and trades beside the chart.', use: 'Press an icon to swap what the side shows.', words: ['side panels', 'alerts', 'price alerts', 'my alerts'] },

  { id: 'screener', view: 'screener', name: 'Screener', is: 'A searchable table of every stock and coin.', use: 'Filter it to find something worth looking at.', words: ['stock screener', 'coin screener', 'scan', 'scanner', 'find stocks', 'find coins'] },
  { id: 'screener-market', view: 'screener', name: 'Choosing the market', at: 'Market', is: 'IDX is Indonesia, US is America, and Crypto is coins.', use: 'Pick one and the whole table changes.' },
  { id: 'screener-bot', view: 'screener', tab: 'Crypto', name: 'Forward bot', at: 'Forward bot', is: 'A bot that takes trades with pretend money, by the rules, on its own.', use: 'Watch how the rules do on new days before you trust them.', words: ['forward bot', 'trading bot', 'the bot', 'auto trading', 'paper bot'] },

  { id: 'world', view: 'world', name: 'World', is: 'The world economy on a map.', use: 'Click a country for its growth, inflation and interest rate.', words: ['world map', 'map of the world', 'countries', 'economies', 'inflation'] },
  { id: 'world-calendar', view: 'world', tab: 'Calendar', name: 'Data calendar', is: 'When each country publishes its numbers.', use: 'The ones marked high move markets most.', words: ['economic calendar', 'calendar', 'data calendar', 'data releases'] },

  { id: 'brief', view: 'brief', name: 'Brief', is: 'The daily read: what happened, why, and what may come next.', use: 'Read it before the market opens. It is the fastest way to catch up.', words: ['daily brief', 'briefs', 'morning brief'] },
  { id: 'brief-forecast', view: 'brief', tab: 'IDX brief', press: 'IDX', name: 'Price forecast', at: 'Price forecast', is: 'Where the price may close, from 1 day to 3 years ahead.', use: 'Trust the range more than the direction. The Crypto, World, Stock and Coin tabs have one too.', words: ['price forecast', 'price forecasts', 'forecast', 'forecasts', 'price prediction', 'long term forecast'] },
  { id: 'brief-idx', view: 'brief', tab: 'IDX brief', press: 'IDX', name: 'IDX brief: what happened', at: 'What happened', is: 'Indonesia first: how the index (IHSG) closed, how many stocks rose, and who was buying.', words: ['idx brief', 'ihsg', 'indonesia', 'ihsg brief', 'foreign flow', 'breadth'] },
  { id: 'brief-next', view: 'brief', tab: 'IDX brief', press: 'IDX', name: 'What is likely next', at: 'What is likely next', is: 'The view for the next session, with how often such views were right.', use: 'Read the track record beside it before you lean on it.', words: ['ihsg forecast', 'next session', 'tomorrow'] },
  { id: 'brief-picks', view: 'brief', tab: 'IDX brief', press: 'IDX', name: 'Picks and stocks', at: 'Picks and stocks', is: 'Stocks that match a rule today, each with a chart and a plan.', use: 'These are ideas to check, not orders to follow.', words: ['picks', 'stock picks', 'todays picks'] },
  { id: 'brief-crypto', view: 'brief', tab: 'Crypto brief', press: 'Crypto', name: 'Crypto brief', is: 'The same kind of read for coins, made again every hour.', words: ['crypto brief', 'bitcoin brief', 'coin brief', 'crypto forecast'] },
  { id: 'brief-world', view: 'brief', tab: 'World week', press: 'World', name: 'World week', is: 'One page on the week: stocks, bonds, gold, oil, currencies and coins, and how far each may move next.', use: 'Good for a Sunday evening. The written part at the bottom makes itself in about a quarter of an hour.', words: ['world week', 'weekly brief', 'week ahead', 'weekly report', 'world brief'] },
  { id: 'brief-stock', view: 'brief', tab: 'Stock analysis', press: 'Stock', name: 'Stock analysis', is: 'Pick one Indonesian stock and get everything about it on one page.', words: ['stock analysis', 'analyse a stock', 'analyze a stock', 'stock report', 'research file'] },
  { id: 'brief-coin', view: 'brief', tab: 'Coin analysis', press: 'Coin', name: 'Coin analysis', is: 'The same page for any coin.', words: ['coin analysis', 'analyse a coin', 'analyze a coin', 'coin report'] },

  { id: 'news', view: 'news', name: 'News', is: 'Headlines from many free sources, sorted by market.', use: 'Scan it when a price jumps and you want to know why.', words: ['headlines', 'latest news'] },
  { id: 'news-important', view: 'news', tab: 'Important', name: 'Important only', is: 'Hides the noise and keeps the headlines that tend to move prices.', words: ['important news', 'breaking news'] },

  { id: 'quant', view: 'heatmap', name: 'Quant', is: 'The numbers behind the markets: how wild, how risky, how crowded.', use: 'You do not need this on day one. Come back when you want to know why.', words: ['quant tab', 'numbers', 'statistics'] },
  { id: 'quant-overview', view: 'heatmap', tab: 'Overview', name: 'Returns heatmap', at: 'Returns heatmap', is: 'Every market in one grid. The colour shows who rose and who fell, over a day up to a year.', words: ['heatmap', 'heat map', 'returns heatmap', 'returns'] },
  { id: 'quant-vol', view: 'heatmap', tab: 'Volatility', name: 'Volatility', is: 'How far prices swing. High means bigger moves both ways, so trade smaller.', words: ['volatility', 'implied volatility', 'vix'] },
  { id: 'quant-risk', view: 'heatmap', tab: 'Risk', name: 'Risk', is: 'How nervous the market is, from several gauges together.', words: ['risk', 'risk gauge', 'market risk', 'fear and greed'] },
  { id: 'quant-macro', view: 'heatmap', tab: 'Macro', name: 'Macro', words: ['macro', 'liquidity', 'yield curve', 'treasury yields', 'interest rates'] },
  { id: 'quant-cot', view: 'heatmap', tab: 'Positioning', name: 'Positioning', words: ['positioning', 'cot', 'cot report', 'cftc'] },
  { id: 'quant-sectors', view: 'heatmap', tab: 'Sectors', name: 'Sectors', words: ['sectors', 'sector rotation'] },
  { id: 'quant-map', view: 'heatmap', tab: 'Market map', name: 'Market map', words: ['market map', 'treemap', 'stock map'] },
  { id: 'quant-season', view: 'heatmap', tab: 'Seasonality', name: 'Seasonality', words: ['seasonality', 'best months'] },
  { id: 'quant-arb', view: 'heatmap', tab: 'Arbitrage', name: 'Arbitrage', words: ['arbitrage', 'arb'] },
  { id: 'quant-models', view: 'heatmap', tab: 'Models', name: 'Models', words: ['models', 'price models', 'ml models'] },

  { id: 'insider', view: 'insider', name: 'Insider', is: 'What very large holders of crypto are doing, live.', use: 'Big moves can come before a price move, but often mean nothing. Treat them as background.', words: ['whales', 'whale tracker', 'on chain', 'onchain', 'smart money', 'insider flows'] },
  { id: 'insider-btc', view: 'insider', name: 'Large Bitcoin transactions', at: 'Large Bitcoin transactions', is: 'Transfers of 100 BTC or more, as they happen.', words: ['large bitcoin transactions', 'whale transactions', 'bitcoin transfers'] },
  { id: 'insider-top', view: 'insider', name: "Top traders' positions", at: "Top traders' positions", is: 'What the most successful traders on one exchange hold right now.', words: ['top traders', 'hyperliquid', 'top traders positions'] },

  { id: 'tester', view: 'tests', name: 'Strategy tester', is: 'Try a trading rule on past prices to see if it would have made money.', use: 'Most ideas fail here, and that is the point: they fail before they cost you.', words: ['tester', 'strategy tester', 'backtest', 'backtests', 'backtesting', 'strategies'] },
  { id: 'tester-list', view: 'tests', tab: 'Backtest', name: 'The strategies', at: 'Strategies', is: 'Every rule the app knows, graded. A is best, F failed.', use: 'Click one to see its result.', words: ['strategy list', 'grades', 'strategy grades'] },
  { id: 'tester-forward', view: 'tests', tab: 'Forward test', name: 'Forward test', is: 'The rules that now trade pretend money on new days.', use: 'This is the honest score, because nobody knew these prices when the rule was made.', words: ['forward test', 'forward testing', 'paper trades', 'paper strategies'] },
  { id: 'tester-build', view: 'tests', tab: 'Build a strategy', name: 'Build a strategy', is: 'Make your own rule from ready pieces, then test it.', words: ['build a strategy', 'strategy builder', 'make a strategy', 'new strategy', 'create a strategy'] },

  { id: 'plan', view: 'plan', name: 'Trade plan', is: 'Work out how much to buy before you buy it.', use: 'It keeps one bad trade small.', words: ['plan', 'trade planner', 'planner', 'position size', 'position sizing', 'lot size', 'risk calculator'] },
  { id: 'plan-say', view: 'plan', name: 'Say your trade', at: 'Say your trade', is: 'Press the mic and say the trade the way you would tell a friend.', use: 'The app fills in the fields below. Check the numbers after.', words: ['say your trade', 'voice', 'mic', 'microphone', 'speech to text'] },
  { id: 'plan-answer', view: 'plan', name: 'The answer', at: 'The answer', is: 'How much to buy, what you lose if you are wrong, and what you gain if you are right.', words: ['how much to buy', 'how much can i lose'] },
  { id: 'plan-limits', view: 'plan', name: 'Within your limits?', at: 'Within your limits', is: 'Checks the size against safe limits.', use: 'If one fails, make the trade smaller or skip it.', words: ['limits', 'risk limits', 'my limits'] },

  { id: 'desk', view: 'desk', name: 'Desk', is: 'A team of AI analysts. Each one does one job, like research, news or planning.', use: 'Ask for a full report. It uses your own Claude plan and can take a few minutes. Every question you asked, and its answer, stays in the list on the right.', words: ['ai desk', 'my questions', 'question history', 'old answers', 'analysts', 'ai team', 'bots', 'agents', 'ai analysts', 'the team'] },
  { id: 'desk-how', view: 'desk', tab: 'How they work', name: 'How they work', words: ['how they work', 'how the bots work'] },
  { id: 'desk-map', view: 'desk', tab: 'Workflow map', name: 'Workflow map', words: ['workflow map', 'workflow', 'workflows'] },

  { id: 'atlas', view: 'atlas', name: 'Brain Atlas', is: 'Everything the app has learned, as one map. Each dot is a note.', use: 'Fun to explore, never needed.', words: ['atlas', 'brain', 'brain atlas', 'notes', 'knowledge map', 'knowledge'] },
]

export const STOPS = PLACES.filter((p) => p.is)
export const screenOf = (p: Place) => PLACES.find((q) => q.view === p.view)!
export const isScreen = (p: Place) => screenOf(p) === p

const BUTTON: Partial<Record<View, string>> = { tests: 'Tester', plan: 'Plan', atlas: 'Atlas' } // the bar's shorter names
/** "Brief, then World": the way there, as someone would say it. */
export function wayTo(p: Place): string {
  const bar = `Press ${BUTTON[p.view] ?? screenOf(p).name} in the bar at the top`
  if (isScreen(p)) return `${bar}.`
  return `${bar}${p.tab ? `, then ${p.press ?? p.tab}` : ''}${p.at ? `, then look for ${p.at}` : ''}.`
}

// ── "where is ...?" ──────────────────────────────────────────────────────────

const plain = (s: string) => s.toLowerCase().replace(/['’]s\b/g, ' ').replace(/[^\p{L}\p{N}]+/gu, ' ').trim()
const ASKS = /\b(where|wheres|find|open|show|take|go|bring|see|which|locate|look|get|navigate|mana|dimana|buka|cari|tunjukkan)\b/
/** Words that carry no place, in English and Indonesian. What is left of the question has to be a place, whole: "where is
 * gold going" leaves "gold going", which is a question for the bot. */
const FILLER = new Set('where wheres find open show take go going bring see which locate look looking get navigate is are was the a an i can could do does did to me my in on at of for it its this that app lemma pip hey hi please tab tabs panel page screen section part button you we how there here just again and ok okay so um uh like want need would will up mana dimana di buka cari tunjukkan ada yang dong tolong ya itu'.split(' '))
const NAMES = PLACES.flatMap((p) => [p.name, ...(p.words ?? [])].map((w) => ({ p, w: plain(w).split(' ').filter((x) => !FILLER.has(x)).join(' ') }))).filter((n) => n.w)

/** The place a question asks for, or null when it asks for something else. */
export function placeAsked(question: string): Place | null {
  const q = plain(question)
  if (!ASKS.test(q) || q.split(' ').length > 16) return null
  const left = q.split(' ').filter((w) => !FILLER.has(w)).join(' ')
  if (!left) return null
  return NAMES.find((n) => n.w === left || n.w.replace(/ /g, '') === left.replace(/ /g, ''))?.p ?? null
}

/** Asks for the walkthrough itself. */
export const tourAsked = (question: string) => /\b(show me around|walk ?through|walk me through (the|this|lemma)( app)?|(take|start|begin|open|restart|give me|do) (me )?(on )?(a |the )?(tour|tutorial)|how (do i|to) use (this|the|lemma)( app)?|(i'?m|im|i am) new( here)?)\b/i.test(question) && question.length < 80

/** The answer of the bot can end with "[open:id]"; the chat turns it into a button. */
export function openMark(text: string): { text: string; place: Place | null } {
  const m = /\[open:([a-z-]+)\]/.exec(text)
  return { text: text.replace(/\s*\[open:[a-z-]+\]/g, ''), place: PLACES.find((p) => p.id === m?.[1]) ?? null }
}
