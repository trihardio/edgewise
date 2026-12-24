/** What a tested return covers: "a year", or the days of a test shorter than a year, whose figure is a total ("the total of 176 days"). */
export const testSpan = (window: string): string => {
  const days = /\btotal of (\d+) days/i.exec(window)?.[1]
  return days ? `in ${days} days` : 'a year'
}

/** Why a paper account sits still although nothing is broken, or null: it missed its time to decide, or its data is not in yet. */
export const waitLine = (b: { waits: string | null; next_try: number | null; missed: boolean }, clock: (unixS: number) => string, now = Date.now() / 1000): string | null =>
  b.missed ? 'It was too late to decide for the last session: its data came late, or the Mac was asleep. It placed no new orders and decides again after the next session.'
    : b.waits ? `Waiting for data: ${b.waits}. It tries again by itself${b.next_try && b.next_try > now ? `, next at ${clock(b.next_try)}` : ''}.`
    : null
