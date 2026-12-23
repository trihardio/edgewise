// The log cabin the Desk's people sit around in (Rassam, 2026-12-24: "everyone is just chilling, some are standing, some are
// sitting"). A long room seen from the front: x from -9.7 to 9.7, the back wall at z -2.6. SEATS says who is where.
import { all, CLOTH, FIRE, GLOW, HAIR, METAL, SCREEN, SNOW, STONE, T, WOOD, X, Y, Z, type Kit, type Mat } from './mesh'
import type { Rest } from './moves'

const LOG = ['#7a4f30', '#6e462b', '#835735'], PI = Math.PI
interface Seat { x: number; z: number; turn: number; rest: Rest; y?: number }
/** From left to right, as they are on screen and as the Tab key goes. */
export const SEATS: Record<string, Seat> = {
  'strategy-lab': { x: -8.5, z: -0.7, turn: 0.35, rest: 'hold' },
  insider: { x: -6.75, z: -1.15, turn: 0.25, rest: 'sit' },
  news: { x: -5.05, z: 0.1, turn: 0.30, rest: 'hold' },
  research: { x: -3.15, z: -0.15, turn: 0.55, rest: 'sitread' },
  lemma: { x: -1.30, z: 0.75, turn: 0.28, rest: 'hold' },
  world: { x: 1.70, z: -0.25, turn: -0.12, rest: 'mug' },
  portfolio: { x: 2.95, z: -0.25, turn: -0.22, rest: 'sit' },
  backtest: { x: 4.45, z: -0.9, turn: -0.30, rest: 'hold' },
  'trade-planner': { x: 5.70, z: 0.35, turn: 0.45, rest: 'cards' },
  'average-down': { x: 7.25, z: 0.25, turn: -0.50, rest: 'cards' },
  'pump-review': { x: 8.95, z: -1.0, turn: -0.45, rest: 'lean' },
}
export const place = (id: string, i = 0): { at: Mat; seat: Seat } => { const seat = SEATS[id] ?? { x: -9 + i * 1.6, z: 1.4, turn: 0, rest: 'stand' as Rest }; return { seat, at: all(T(seat.x, 0, seat.z), Y(seat.turn)) } }

const box = (k: Kit, x: number, y: number, z: number, w: number, h: number, d: number, c: string, kind = WOOD) => k.in(T(x, y, z), () => k.box(w, h, d, c, kind, 1))
function window(k: Kit, x: number) {
  k.in(T(x, 2.35, -2.36), () => { k.pane(1.9, 1.35, '#203050', SNOW); for (const s of [-1, 1]) { box(k, s * 1.0, 0, 0.03, 0.14, 1.62, 0.14, '#b98050'); box(k, 0, s * 0.74, 0.03, 2.1, 0.14, 0.14, '#b98050') } box(k, 0, 0, 0.02, 0.07, 1.35, 0.06, '#b98050'); box(k, 0, 0, 0.02, 1.9, 0.07, 0.06, '#b98050'); box(k, 0, -0.86, 0.12, 2.3, 0.10, 0.34, '#c98d58'); box(k, 0, -0.65, 0.05, 1.86, 0.07, 0.10, '#eef4fb', CLOTH)
    for (const s of [-1, 1]) k.in(T(s * 1.16, -0.02, 0.10), () => k.loft([[-0.92, 0.19, 0.08], [0.0, 0.15, 0.07], [0.86, 0.20, 0.08]], 6, '#a13b46')); k.in(all(T(0, 0.92, 0.12), Z(PI / 2)), () => k.loft([[-1.45, 0.04], [1.45, 0.04]], 6, '#d9a441', METAL)) })
}
function lantern(k: Kit, x: number, z: number) { box(k, x, 3.86, z, 0.03, 0.75, 0.03, '#2b2624', METAL); k.in(T(x, 3.32, z), () => { k.box(0.24, 0.30, 0.24, '#ffd98a', GLOW); box(k, 0, 0.20, 0, 0.34, 0.08, 0.34, '#3a3230', METAL); box(k, 0, -0.18, 0, 0.32, 0.06, 0.32, '#3a3230', METAL); for (const [a, b] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) box(k, a * 0.14, 0, b * 0.14, 0.035, 0.32, 0.035, '#3a3230', METAL) }) }
function books(k: Kit, w: number, seed: number) { const c = ['#a13b46', '#3a7d78', '#d0a050', '#46608a', '#6f8a4a', '#d8ccb4', '#8a4f7a']; let x = -w / 2; for (let i = 0; x < w / 2 - 0.08; i++) { const r = Math.abs(Math.sin((i + 1) * 12.9 + seed * 7.7)), t = 0.07 + r * 0.06, h = 0.32 + 0.16 * Math.abs(Math.sin(i * 5.1 + seed)); if (r > 0.12) k.in(all(T(x + t / 2, h / 2, 0), Z(r > 0.93 ? -0.16 : 0)), () => k.box(t, h, 0.26, c[Math.floor(r * 97 + i) % 7])); x += t + 0.012 } }
function chair(k: Kit, c: string, dark: string, w = 0.92) { // it stands behind whoever sits at 0,0
  box(k, 0, 0.27, -0.02, w, 0.30, 0.86, c, CLOTH); k.in(all(T(0, 0.82, -0.46), X(-0.10)), () => k.box(w + 0.10, 1.10, 0.24, c, CLOTH, 0.94, 1)); for (const s of [-1, 1]) { box(k, s * (w / 2 + 0.10), 0.42, 0.0, 0.22, 0.62, 0.92, dark, CLOTH); for (const z of [-0.36, 0.36]) box(k, s * (w / 2 + 0.06), 0.06, z, 0.09, 0.13, 0.09, '#3a261a') }
}
const stool = (k: Kit) => { k.in(T(0, 0.36, 0), () => k.loft([[0, 0.27], [0.07, 0.29]], 8, '#b57a45', WOOD)); for (const [a, b] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) box(k, a * 0.16, 0.18, b * 0.16, 0.07, 0.36, 0.07, '#6b4426') }

export function cabin(k: Kit) {
  // floor, back wall of round logs, beams
  for (let i = 0; i < 11; i++) box(k, 0, -0.06 - 0.004 * (i % 2), -2.4 + i * 0.52, 24, 0.12, 0.51, ['#6f4629', '#7a4e2e', '#68412a'][i % 3])
  for (let i = 0; i < 12; i++) k.in(all(T(0, 0.18 + i * 0.36, -2.62), Z(PI / 2)), () => k.loft([[-12, 0.20], [-3.9, 0.19], [3.9, 0.20], [12, 0.19]], 8, LOG[i % 3], WOOD))
  for (const x of [-9.9, -3.9, 3.9, 9.9]) { k.in(T(x, 0, -2.32), () => k.loft([[0, 0.19], [4.4, 0.17]], 8, '#6b4327', WOOD)); box(k, x, 4.12, 0.4, 0.30, 0.30, 5.6, '#5f3b23') }
  box(k, 0, 4.06, -2.2, 24, 0.26, 0.26, '#5f3b23')
  // the hearth
  k.in(T(0, 0, -2.25), () => {
    box(k, 0, 0.10, 0.42, 2.9, 0.20, 1.10, '#77727a', STONE); for (const s of [-1, 1]) for (let i = 0; i < 4; i++) box(k, s * (0.98 + 0.02 * (i % 2)), 0.42 + i * 0.42, 0.15, 0.62 + 0.05 * (i % 2), 0.41, 0.72, ['#8b858d', '#79737c', '#958e95', '#827c85'][i], STONE)
    box(k, 0, 1.78, 0.15, 1.50, 0.30, 0.70, '#8b858d', STONE); box(k, 0, 0.85, -0.10, 1.40, 1.60, 0.12, '#1c1517', STONE); box(k, 0, 2.06, 0.22, 2.95, 0.16, 0.98, '#a86d3d')
    for (let i = 0; i < 5; i++) box(k, 0.05 * (i % 2 ? 1 : -1), 2.36 + i * 0.44, 0.05, 1.75 - i * 0.09, 0.43, 0.52, ['#827c85', '#918a92', '#77717a', '#8b858d', '#7d7780'][i], STONE)
    for (const [x, a] of [[-0.18, 0.25], [0.18, -0.25], [0, 0.05]]) k.in(all(T(x, 0.30 + (x ? 0 : 0.12), 0.22), Y(a), Z(PI / 2)), () => k.loft([[-0.42, 0.09], [0.42, 0.09]], 6, '#4a2c1c', WOOD))
    for (const [x, z, w, h] of [[0, 0.24, 1.05, 1.00], [-0.24, 0.34, 0.60, 0.70], [0.26, 0.32, 0.62, 0.76]]) k.in(T(x, 0.30 + h / 2, z), () => k.pane(w, h, '#ffb030', FIRE))
    // on the mantel: candles, a clock; over it the house bull
    for (const [x, h] of [[-1.15, 0.26], [-0.98, 0.18], [1.12, 0.22]]) { box(k, x, 2.14 + h / 2, 0.42, 0.09, h, 0.09, '#f4ead2', CLOTH); box(k, x, 2.20 + h, 0.42, 0.05, 0.10, 0.05, '#ffd24a', GLOW) }
    k.in(T(0, 2.98, 0.40), () => { box(k, 0, 0, -0.06, 0.80, 0.92, 0.08, '#8a5430'); k.in(X(PI / 2 - 0.25), () => k.loft([[0, 0.24, 0.27], [0.24, 0.23, 0.25], [0.50, 0.15, 0.15]], 6, '#6b3f2a', HAIR)); k.in(T(0, -0.13, 0.54), () => k.box(0.26, 0.17, 0.10, '#d9a98c', CLOTH)); k.in(T(0, -0.23, 0.58), () => k.hoop(0.07, 0.025, '#e0a83e', METAL, 6)); for (const s of [-1, 1]) { box(k, s * 0.17, 0.06, 0.30, 0.06, 0.07, 0.06, '#17110f', METAL); k.in(all(T(s * 0.24, 0.17, 0.08), Z(-s * 1.15)), () => k.loft([[0, 0.075], [0.26, 0.06]], 6, '#efe4cc', STONE)); k.in(all(T(s * 0.47, 0.27, 0.08), Z(-s * 0.15)), () => k.loft([[0, 0.06], [0.28, 0.015]], 6, '#efe4cc', STONE)) } })
  })
  window(k, -6.75); window(k, 7.35); lantern(k, -5.6, 0.2); lantern(k, 5.6, 0.2)
  // left: shelves, the wizard's bench, the reading corner
  k.in(T(-8.85, 0, -2.15), () => { box(k, 0, 1.45, -0.12, 1.75, 2.9, 0.08, '#5f3b23'); for (const s of [-1, 1]) box(k, s * 0.88, 1.45, 0.06, 0.09, 2.9, 0.42, '#9a6638'); for (let i = 0; i < 5; i++) { box(k, 0, 0.12 + i * 0.68, 0.06, 1.72, 0.07, 0.42, '#9a6638'); if (i < 4) k.in(T(i === 2 ? -0.3 : 0, 0.16 + i * 0.68, 0.08), () => books(k, i === 2 ? 1.0 : 1.6, i)) } box(k, 0.55, 1.68, 0.12, 0.22, 0.24, 0.20, '#6ff0c8', GLOW) })
  k.in(all(T(-6.75, 0, -1.35)), () => { box(k, 0, 0.36, 0.10, 2.0, 0.10, 0.62, '#b57a45'); for (const s of [-1, 1]) box(k, s * 0.82, 0.16, 0.10, 0.14, 0.32, 0.52, '#7a4a28'); box(k, 0, 0.44, 0.10, 1.9, 0.07, 0.56, '#46608a', CLOTH); k.in(all(T(0.72, 0.66, -0.06), Z(-0.2), X(-0.25)), () => k.box(0.42, 0.40, 0.16, '#d0a050', CLOTH)) })
  k.in(all(T(-3.15, 0, -0.15), Y(0.55)), () => chair(k, '#a34a3c', '#8a3b32'))
  k.in(T(-4.10, 0, -1.35), () => { k.loft([[0, 0.20], [0.05, 0.20]], 8, '#3a3230', METAL); box(k, 0, 0.75, 0, 0.05, 1.45, 0.05, '#3a3230', METAL); k.in(T(0, 1.42, 0), () => k.loft([[0, 0.30], [0.34, 0.17]], 8, '#ffdf9a', GLOW)) })
  // right: the sofa, the chart on its stand, the card table, the door
  k.in(all(T(2.32, 0, -0.28), Y(-0.16)), () => chair(k, '#3a7570', '#2f625e', 2.35)); k.in(all(T(3.32, 0.80, -0.42), Y(-0.2), Z(0.35)), () => k.box(0.40, 0.40, 0.16, '#d0a050', CLOTH))
  k.in(all(T(3.05, 2.72, -2.30)), () => { box(k, 0, 0, 0, 2.30, 1.20, 0.10, '#2b2624', METAL); k.in(T(0, 0, 0.06), () => k.pane(2.12, 1.02, '#0b0e10', SCREEN)) })
  k.in(T(6.48, 0, 0.75), () => { k.in(T(0, 0.70, 0), () => k.loft([[0, 0.74], [0.07, 0.76]], 10, '#a86d3d', WOOD)); k.in(T(0, 0.775, 0), () => k.loft([[0, 0.64], [0.012, 0.64]], 10, '#3f7a56', CLOTH)); k.loft([[0, 0.30], [0.08, 0.12], [0.70, 0.12]], 6, '#6b4426', WOOD); for (const [x, z, a] of [[-0.1, 0.1, 0.4], [0.08, 0.16, -0.3], [0.0, -0.12, 1.2]]) k.in(all(T(x, 0.80, z), Y(a)), () => k.box(0.15, 0.012, 0.22, '#fffaf0', CLOTH)); for (let i = 0; i < 4; i++) box(k, 0.36, 0.81 + i * 0.035, -0.05, 0.12, 0.03, 0.12, i % 2 ? '#ff5c6c' : '#e8c08a', CLOTH); box(k, -0.40, 0.87, -0.12, 0.14, 0.17, 0.14, '#e9e2d6', STONE) })
  k.in(all(T(5.70, 0, 0.35), Y(0.45)), () => stool(k)); k.in(all(T(7.25, 0, 0.25), Y(-0.5)), () => stool(k))
  k.in(T(9.25, 0, -2.0), () => { k.loft([[0, 0.36], [0.30, 0.42], [0.65, 0.42], [0.95, 0.36]], 10, '#9a6638', WOOD); for (const y of [0.18, 0.72]) k.loft([[y, 0.415], [y + 0.07, 0.425]], 10, '#4a4448', METAL); box(k, -0.05, 1.10, 0, 0.16, 0.28, 0.16, '#5f8f5a', METAL) })
  for (let i = 0; i < 6; i++) k.in(all(T(4.55 + (i % 3) * 0.24 + (i > 2 ? 0.12 : 0), 0.13 + (i > 2 ? 0.21 : 0), -2.0), X(PI / 2)), () => k.loft([[-0.3, 0.12], [0.3, 0.12]], 6, '#7a4a2c', WOOD))
  // rugs
  k.in(T(0, 0.012, 0.75), () => { for (const [r, c, y] of [[1.75, '#8a3540', 0], [1.45, '#e0cda4', 0.006], [1.20, '#2f625e', 0.012], [0.55, '#e0cda4', 0.018]] as const) k.in(T(0, y, 0), () => k.loft([[0, r, r * 0.62], [0.008, r, r * 0.62]], 12, c, CLOTH)) })
  k.in(T(-6.2, 0.012, 0.35), () => { k.box(2.7, 0.012, 1.3, '#46608a', CLOTH, 1); for (const s of [-1, 1]) box(k, s * 1.1, 0.012, 0, 0.16, 0.012, 1.3, '#e0cda4', CLOTH) })
}
