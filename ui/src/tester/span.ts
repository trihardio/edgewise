/** What a tested return covers: "a year", or the days of a test shorter than a year, whose figure is a total ("the total of 176 days"). */
export const testSpan = (window: string): string => {
  const days = /\btotal of (\d+) days/i.exec(window)?.[1]
  return days ? `in ${days} days` : 'a year'
}
