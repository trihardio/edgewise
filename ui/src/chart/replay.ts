// Bar replay, the pure part: stepping through bar times and cutting the bars at the replay bar.
// The store and the floating control bar live in ReplayBar.tsx. Paper only: replay never places or simulates orders.

export const SPEEDS = [1, 2, 3, 5, 10] as const // bars per second, as TradingView's 1x–10x

/** The bar time `n` bars after `at` (the last bar at or before it), or null when replay has reached the newest bar. */
export function nextTime(times: number[], at: number, n = 1): number | null {
  let i = -1
  for (let k = 0; k < times.length && times[k] <= at; k++) i = k
  return times[i + n] ?? null
}

/** The bars a replay at `at` may show: only those that had opened by then (no lookahead). */
export const cutAt = <T extends { t: number }>(bars: T[], at: number | null): T[] =>
  at === null ? bars : bars.filter((b) => b.t <= at)

export const delayMs = (speed: number) => Math.round(1000 / Math.max(1, speed))
