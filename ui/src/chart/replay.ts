// Bar replay, the pure part: stepping through bar times and cutting the bars at the replay bar.
// The store and the floating control bar live in ReplayBar.tsx. Paper only: replay never places or simulates orders.

export const SPEEDS = [1, 2, 3, 5, 10] as const // bars per second, as TradingView's 1x–10x

// `at` is the moment replay has reached: the close of the replay bar. By closes, so that another timeframe cannot show a bar
// that was still running then (a day's bar with the high of the evening after).
/** The close `n` bars after `at` (the last close at or before it), or null when replay has reached the newest bar. */
export function nextTime(times: number[], at: number, n = 1): number | null {
  let i = -1
  for (let k = 0; k < times.length && times[k] <= at; k++) i = k
  return times[i + n] ?? null
}

/** The bars a replay at `at` may show: only those that had closed by then (no lookahead). */
export const cutAt = <T extends { t: number }>(bars: T[], at: number | null, close: (b: T) => number): T[] =>
  at === null ? bars : bars.filter((b) => close(b) <= at)

export const delayMs = (speed: number) => Math.round(1000 / Math.max(1, speed))
