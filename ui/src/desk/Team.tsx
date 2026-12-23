// The order of the team. The team itself is in Room.tsx.
import type { Bot } from '../api'

// Pip first, for anyone who is not sure; then research, trading, checking your own work. A new bot goes last.
const ORDER = ['lemma', 'research', 'news', 'insider', 'world', 'pump-review', 'trade-planner', 'average-down', 'portfolio', 'strategy-lab', 'backtest']
export const rank = (id: string) => { const i = ORDER.indexOf(id); return i < 0 ? ORDER.length : i }
export const inOrder = (bots: Bot[]) => [...bots].sort((a, b) => rank(a.id) - rank(b.id))
