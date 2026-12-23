// The speech bubble of each person (desk/Room.tsx): their own colour, a dark ground tinted with it, a small emblem and a
// trim along the top edge. Both are drawn as rows of dots: '#' the colour, 'o' the light one, '.' nothing.
export type Sign = { color: string; light: string; ground: string; mark: string[]; trim: string[] }

const sign = (color: string, light: string, ground: string, mark: string, trim: string): Sign => ({ color, light, ground, mark: mark.split(' '), trim: trim.split(' ') })

export const SIGNS: Record<string, Sign> = {
  lemma: sign('#ff8a4c', '#ffd9b8', '#21150f', '......... ##.....## ###.o.### ####o#### ###.o.### ##.....## .........', '##..##.. .##..##.'), // a bow tie
  'strategy-lab': sign('#4fd6a4', '#d9fff0', '#0d1f18', '....o.... ....#.... ...###... o#######o ...###... ....#.... ....o....', '..#....o .###.... ..#.....'), // a spark of magic
  insider: sign('#9d97b8', '#59c2b8', '#17161d', '......... ..#####.. .##ooo##. ##oo#oo## .##ooo##. ..#####.. .........', '####.... ........'), // an eye
  news: sign('#45c4ba', '#f5e6c0', '#0d1e1d', '######### #ooooooo# ######### #oo#ooo## ####..... #oo#ooo## #########', '#.#.###. #.#.###.'), // a front page
  research: sign('#d9a45c', '#fff0d0', '#1f170d', '..###.... .#ooo#... #ooooo#.. #ooooo#.. .#ooo#... ..####... .....###.', '#...#... .#...#.. ..#...#.'), // a magnifying glass
  world: sign('#5cc2a2', '#8fd0f2', '#0e1e1a', '..#####.. .#o##oo#. #oo###oo# #ooo##oo# #oo###oo# .#oo#oo#. ..#####..', '.##..... #..#..#. .....##.'), // a globe
  portfolio: sign('#e0788d', '#fff4ea', '#210f14', '...###... ..#...#.. ######### ####o#### #ooooooo# ######### #########', '.##..... .##..o..'), // a case, pearls along the top
  backtest: sign('#8fb8e8', '#ffffff', '#111823', '#######.. .#ooo#... ..#o#.... ...#..... ..#o#.... .#ooo#... #######..', '#....... ########'), // an hourglass over a ruler
  'trade-planner': sign('#7fa6e6', '#ffe0a0', '#0f1728', '....#.... ...###... ....o.... #...o...# ##..o..## .###o###. ...###...', '######## ........ ########'), // an anchor
  'average-down': sign('#f5b02e', '#fff2b0', '#211808', '......... ##....... ##....... ##.##.... ##.##.... ##.##.oo. #########', '##..##.. .##..##. ..##..##'), // steps going down, a builder's tape
  'pump-review': sign('#e08a45', '#ffe3bd', '#20140b', '..#####.. .#...o.#. #...o...# #...#...# #.......# .#.....#. ..#####..', '.#.#.#.# ########'), // a pressure gauge
  screener: sign('#d6b25a', '#fff0c0', '#1d180c', '######### .#ooooo#. ..#ooo#.. ...#o#... ....#.... ....#.... ....o....', 'o...o... ..#...#.'), // a sieve
}
const PLAIN = sign('#a9b4c4', '#f2f4f8', '#151a22', '......... ..#####.. .#ooooo#. .#o#o#o#. .#ooooo#. ..###.... ..#......', '#.......')
export const signOf = (id: string) => SIGNS[id] ?? PLAIN

/** Rows of dots as a picture for CSS, one unit a dot. */
export function dots(rows: string[], { color, light }: Sign) {
  const w = Math.max(...rows.map((r) => r.length))
  const cells = rows.flatMap((r, y) => [...r].map((c, x) => (c === '.' ? '' : `<path fill="${c === 'o' ? light : color}" d="M${x} ${y}h1v1h-1z"/>`))).join('')
  return `url("data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${rows.length}" width="${w}" height="${rows.length}" shape-rendering="crispEdges">${cells}</svg>`)}")`
}

/** The most a bubble can take: trim, name, three lines and its padding (room.css keeps to it). */
export const SAY = { w: 248, h: 104, gap: 6 }
/** Beside the head, on the side with more room, and always whole inside a room of this size (all in pixels). */
export function sayAt(x: number, headTop: number, headHalf: number, w: number, h: number) {
  const side = x < w / 2 ? 'right' as const : 'left' as const
  const room = (side === 'right' ? w - x : x) - headHalf - 8 - SAY.gap // what is left on that side after the head and the tail
  return { side, away: headHalf + 8, width: Math.min(SAY.w, room), top: Math.max(SAY.gap, Math.min(headTop, h - SAY.h - SAY.gap)) }
}
