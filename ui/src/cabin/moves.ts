// What the people do. A move is a pose for one moment: angles for the joints, the thing in their hands and where it is.
// Work moves follow the kind of step the bot is really on (desk/live.ts): a note is a book, a web search a magnifying glass.
// Everything is drawn eight times a second on purpose: the stop-motion of the games this look comes from.
import type { StepKind } from '../desk/live'
import { HIP_Y } from './cast'
import { all, CLOTH, G, GLOW, METAL, STONE, T, WOOD, X, Y, Z, type Kit, type Mat } from './mesh'

export type Work = StepKind | 'done' | 'failed'
export type Rest = 'stand' | 'sit' | 'mug' | 'sitread' | 'warm' | 'lean' | 'hold' | 'sithold' | 'cards'
export type Move = Work | Rest
type ToolName = 'book' | 'glass' | 'globe' | 'crate' | 'bulb' | 'board' | 'laptop' | 'wrench' | 'scroll' | 'plane' | 'mug' | 'cards'

interface Limb { up: number; out: number; bend: number }
interface Held { chest: Mat; head: Mat; right: Mat; left: Mat } // the places a thing can hang on
interface Pose {
  hip: number; x?: number; lean?: number; tilt?: number; twist?: number; head?: [yaw: number, nod: number, roll?: number]
  R: Limb; L: Limb; legs?: [Limb, Limb]; own?: boolean; tool?: ToolName; at?: (h: Held) => (Mat | null)[]
}

const { sin, cos, PI, floor, abs, min, max } = Math
const DOWN: Limb = { up: 0.05, out: 0.2, bend: 0.25 }, HOLD: Limb = { up: 0.22, out: 0.62, bend: 1.25 }
const SAT: [Limb, Limb] = [{ up: 1.45, out: 0.16, bend: 1.42 }, { up: 1.45, out: 0.16, bend: 1.42 }]
const step = (t: number, every: number, n: number) => floor(t / every) % n
const swing = (t: number, period: number) => sin((t / period) * PI * 2)
/** 0 to 1 over `long` seconds of every `period`. */
const once = (t: number, period: number, long: number) => min(1, (t % period) / long)

export function pose(move: Move, t: number, phase = 0): Pose {
  const b = swing(t + phase, 3.4), up = HIP_Y - 0.012 * (b > 0 ? 1 : 0), seat = 0.47, glance = step(t + phase * 3, 4.6, 3) - 1 // standing still: a breath, and a look around now and then
  switch (move) {
    // ── chilling ──
    case 'stand': return { hip: up, head: [glance * 0.3, 0.02], R: DOWN, L: DOWN }
    case 'hold': return { hip: up, head: [glance * 0.25, 0.04], R: HOLD, L: DOWN, own: true }
    case 'lean': return { hip: up - 0.02, tilt: -0.10, head: [glance * 0.3, 0.05, 0.08], R: { up: 0.75, out: -0.45, bend: 1.55 }, L: { up: 0.7, out: -0.4, bend: 1.6 }, legs: [{ up: 0.05, out: 0.02, bend: 0 }, { up: 0.32, out: -0.12, bend: 0.3 }] }
    case 'warm': return { hip: up, lean: 0.06, head: [glance * 0.12, 0.08], R: { up: 0.95, out: -0.02, bend: 0.55 + 0.05 * b }, L: { up: 0.95, out: -0.02, bend: 0.55 - 0.05 * b } }
    case 'sit': return { hip: seat, lean: -0.08, head: [glance * 0.35, 0.02], R: { up: 0.45, out: 0.12, bend: 0.75 }, L: { up: 0.45, out: 0.12, bend: 0.75 }, legs: SAT }
    case 'sithold': return { hip: seat, lean: -0.05, head: [glance * 0.3, 0.05], R: HOLD, L: { up: 0.45, out: 0.12, bend: 0.75 }, legs: SAT, own: true }
    case 'mug': { const sip = (t + phase * 2) % 7 < 1.3 ? 1 : 0; return { hip: seat, lean: -0.05, head: [glance * 0.3 * (1 - sip), -0.12 * sip], R: { up: 0.55 + 0.35 * sip, out: 0.25 - 0.5 * sip, bend: 1.25 + 0.65 * sip }, L: { up: 0.45, out: 0.12, bend: 0.75 }, legs: SAT, tool: 'mug', at: (h) => [h.right] } }
    case 'cards': return { hip: seat, lean: 0.08, head: [glance * 0.35, 0.2], R: { up: 0.6, out: -0.2, bend: 1.25 }, L: { up: 0.6, out: -0.15, bend: 1.25 }, legs: SAT, tool: 'cards', at: (h) => [all(h.chest, T(0, 0.42, 0.58), X(-0.35))] }
    case 'sitread': return { ...book(t * 0.5, seat), legs: SAT }

    // ── at work ──
    case 'read': return book(t, up)
    case 'search': { // the glass goes along a line, the whole person leans after it
      const s = swing(t, 2.6), look = 0.42 * s
      return { hip: up - 0.03, lean: 0.20, twist: look * 0.5, head: [look * 0.6, 0.12], R: { up: 0.95, out: -0.10 + 0.22 * s, bend: 0.62 }, L: { up: -0.25, out: 0.75, bend: 1.15 }, tool: 'glass', at: (h) => [h.right] }
    }
    case 'crawl': { // a globe over the open hand; the other hand spins it on
      const poke = t % 1.5 < 0.35 ? 1 : 0
      return { hip: up, head: [-0.12, 0.10], R: { up: 0.85, out: -0.35 - 0.12 * poke, bend: 1.0 }, L: { up: 0.45, out: 0.10, bend: 1.15 }, tool: 'globe', at: (h) => [all(h.chest, T(-0.10, 0.62 + 0.03 * swing(t, 2), 0.70), Z(0.3), Y(t * 2.2 + 0.5 * poke)), all(h.chest, T(-0.10, 0.62 + 0.03 * swing(t, 2), 0.70), Z(0.35))] }
    }
    case 'scan': { // digging a folder out of the box
      const k = once(t, 1.5, 1.1), lift = k < 0.5 ? 0 : min(1, (k - 0.5) * 2.6), dig = swing(t, 0.5) * (1 - lift)
      return { hip: up, lean: 0.12 - 0.08 * lift, head: [0.08, 0.36 - 0.25 * lift], R: { up: 0.72 + 0.35 * lift, out: -0.30 + 0.05 * dig, bend: 1.05 + 0.06 * dig + 0.35 * lift }, L: { up: 0.45, out: -0.18, bend: 1.15 }, tool: 'crate', at: (h) => [all(h.chest, T(0, 0.18, 0.62)), all(h.chest, T(0.10, 0.34 + 0.48 * lift, 0.62), Z(-0.12 * lift))] }
    }
    case 'think': { // hand on the chin; three dots, then the idea
      const n = step(t, 0.55, 6), idea = n > 3
      return { hip: up, head: [-0.16 + 0.05 * b, idea ? -0.14 : 0.06, 0.08], R: idea ? { up: 1.35, out: 0.25, bend: 1.45 } : { up: 0.98, out: -0.42, bend: 2.02 }, L: { up: 0.55, out: -0.55, bend: 1.5 }, tool: 'bulb',
        at: (h) => [idea ? all(h.head, T(0.05, 1.42, 0)) : null, n > 0 && !idea ? all(h.head, T(0.40, 1.02, 0.05), G(0.7)) : null, n > 1 && !idea ? all(h.head, T(0.54, 1.20, 0.05), G(0.9)) : null, n > 2 && !idea ? all(h.head, T(0.70, 1.42, 0.05), G(1.2)) : null] }
    }
    case 'plan': { // a tick for every line of the board
      const n = step(t, 0.6, 4), tick = t % 0.6 < 0.3 ? 1 : 0
      return { hip: up, head: [-0.18, 0.28], R: { up: 0.78, out: -0.52 + 0.06 * tick, bend: 1.15 + 0.10 * (1.5 - n) * 0.5 }, L: { up: 0.62, out: -0.05, bend: 1.10 }, tool: 'board', at: (h) => [all(h.chest, T(-0.16, 0.44, 0.60), Y(0.12), X(-0.55)), h.right] }
    }
    case 'compute': { // both hands at the keys, never together
      const a = step(t, 0.125, 2), c = step(t + 0.4, 0.25, 2)
      return { hip: up, lean: 0.07, head: [0.06 * swing(t, 2.2), 0.26], R: { up: 0.70, out: -0.22, bend: 0.92 + 0.14 * a }, L: { up: 0.70, out: -0.22, bend: 0.92 + 0.14 * c }, tool: 'laptop', at: (h) => [all(h.chest, T(0, 0.26, 0.64))] }
    }
    case 'tool': { // the wrench bites, turns, comes back
      const k = once(t, 1.25, 0.6), turn = k < 1 ? k : 1 - once(t - 0.6, 1.25, 0.55)
      return { hip: up - 0.02, lean: 0.10, twist: 0.12 * turn, head: [0.05, 0.25], R: { up: 0.95, out: -0.55 + 0.65 * turn, bend: 0.72 }, L: { up: 0.55, out: -0.25, bend: 1.05 }, tool: 'wrench', at: (h) => [all(h.chest, T(0, 0.36, 0.78), Z(0.75 - 1.5 * turn)), all(h.chest, T(0, 0.36, 0.74), Z(-(floor(t / 1.25) + (k < 1 ? turn : 1)) * 1.047))] }
    }
    case 'write': case 'say': { // a quill, quick and small, line after line
      const q = step(t, 0.125, 4), line = once(t, 1.6, 1.4)
      return { hip: up, head: [-0.10 + 0.14 * line, 0.32], R: { up: 0.80, out: -0.62 + 0.42 * line, bend: 1.12 + 0.06 * (q % 2) }, L: { up: 0.60, out: -0.12, bend: 1.08 }, tool: 'scroll', at: (h) => [all(h.chest, T(-0.02, 0.36, 0.62), X(-0.75)), all(h.right, X(0.9), Z(0.35 + 0.12 * (q % 2)))] }
    }
    case 'delegate': { // folded, thrown, gone to a helper
      const k = (t % 1.9) / 1.9, wind = k < 0.35 ? k / 0.35 : 0, away = k < 0.42 ? 0 : (k - 0.42) / 0.58
      return { hip: up, twist: 0.35 * wind - 0.2 * (k > 0.35 && k < 0.6 ? 1 : 0), head: [0.30, -0.08 - 0.10 * away], R: k < 0.35 ? { up: 1.2 + 0.4 * wind, out: 0.3, bend: 1.5 } : { up: 1.55 - 0.5 * away, out: 0.25, bend: 0.25 }, L: { up: -0.2, out: 0.7, bend: 1.1 }, tool: 'plane',
        at: (h) => [away ? all(h.chest, T(0.55 + 1.5 * away, 0.95 + 0.9 * sin(away * 2.2), 0.85 - 0.3 * away), Y(1.35), X(-0.5 + 0.8 * away), G(max(0.01, 1 - away * away))) : all(h.right, T(0, 0.10, 0.05), X(1.2), Y(1.2))] }
    }
    // ── the end ──
    case 'done': { const hop = max(0, sin(t * 9)) * 0.14 * (t < 2.1 ? 1 : 0), cheer = t < 2.1; return cheer ? { hip: HIP_Y + hop, head: [0, -0.18], R: { up: 2.7, out: -0.75, bend: 0.25 + hop }, L: { up: 2.7, out: -0.75, bend: 0.25 + hop } } : pose('hold', t, phase) }
    case 'failed': return { hip: up - 0.03, lean: 0.16, head: [0.12 * swing(t, 1.6), 0.42], R: { up: 0.15, out: 0.06, bend: 0.12 }, L: { up: 0.15, out: 0.06, bend: 0.12 } }
  }
}
function book(t: number, hip: number): Pose { // the eyes follow the lines; a page turns every 1.8 seconds
  const k = once(t, 1.8, 0.5), line = once(t, 0.9, 0.9)
  return { hip, head: [-0.10 + 0.20 * line, 0.34], R: { up: 0.66, out: -0.18 - (k < 1 ? 0.3 : 0), bend: 1.05 + (k < 1 ? 0.12 : 0) }, L: { up: 0.66, out: -0.18, bend: 1.05 }, tool: 'book',
    at: (h) => { const at = all(h.chest, T(0, 0.42, 0.64), X(-0.62)); return [at, k < 1 ? all(at, T(0, 0.05, 0), Z(0.25 + k * 2.65)) : null] } }
}

/** What each thing is made of; the parts that move by themselves come as separate meshes, in the order `at` places them. */
const pages = (k: Kit) => { for (const s of [-1, 1]) k.in(Z(s * 0.20), () => { k.in(T(s * 0.21, 0, 0), () => k.box(0.42, 0.05, 0.54, '#b03a48')); k.in(T(s * 0.20, 0.05, 0), () => k.box(0.37, 0.05, 0.48, '#fbf3df')); for (const z of [-0.15, -0.05, 0.05, 0.15]) k.in(T(s * 0.20, 0.08, z), () => k.box(0.27, 0.012, 0.035, '#9c8f7c')) }) }
export const TOOLS: Record<ToolName, ((k: Kit) => void)[]> = {
  book: [pages, (k) => k.in(T(0.19, 0, 0), () => k.box(0.36, 0.018, 0.46, '#fffaf0'))],
  glass: [(k) => k.in(all(X(1.4), T(0, 0.12, 0)), () => { k.box(0.075, 0.42, 0.075, '#7a4a28', WOOD); k.in(T(0, 0.48, 0), () => { k.hoop(0.25, 0.07, '#e0a83e', METAL, 10); k.in(X(PI / 2), () => k.loft([[-0.012, 0.22], [0.012, 0.22]], 10, '#a8ecec', GLOW)); k.in(all(T(-0.07, 0.07, 0.02), Z(0.8)), () => k.box(0.05, 0.17, 0.02, '#ffffff', GLOW)) }) })],
  globe: [(k) => { k.ball(0.27, '#3f8fc4', CLOTH, 9); for (const [a, y, w, h] of [[0, 0.08, 0.20, 0.18], [1.3, -0.06, 0.14, 0.22], [2.4, 0.09, 0.24, 0.14], [3.6, -0.02, 0.16, 0.20], [4.9, 0.06, 0.18, 0.16]]) k.in(all(Y(a), T(0, y, 0.225)), () => k.box(w, h, 0.08, '#86cc6c')) }, (k) => k.hoop(0.33, 0.035, '#e0a83e', METAL, 12)],
  crate: [(k) => { k.box(0.72, 0.36, 0.44, '#a8703c', WOOD, 1.06); for (const y of [-0.11, 0.09]) k.in(T(0, y, 0.225), () => k.box(0.74, 0.07, 0.03, '#c98d52', WOOD)); for (let i = 0; i < 6; i++) k.in(T(-0.27 + i * 0.10, 0.20, 0.02 * (i % 2)), () => k.box(0.05, 0.16, 0.34, ['#e8c08a', '#6fb8b4', '#d9d2c4', '#e8c08a', '#c9684c', '#6fb8b4'][i])) }, (k) => { k.box(0.36, 0.30, 0.04, '#f0d9a8'); k.in(T(0.10, 0.17, 0), () => k.box(0.14, 0.06, 0.04, '#f0d9a8')); k.in(T(0, 0, 0.025), () => k.box(0.26, 0.20, 0.02, '#fffaf0', GLOW)) }],
  bulb: [(k) => { k.ball(0.19, '#ffe27a', GLOW, 8); k.in(T(0, -0.23, 0), () => k.box(0.15, 0.12, 0.15, '#aeb4bd', METAL)); for (let i = 0; i < 6; i++) k.in(all(Z((i - 2.5) * 0.62), T(0, 0.33, 0)), () => k.box(0.05, 0.13, 0.05, '#fff3b8', GLOW)) }, ...[0, 1, 2].map(() => (k: Kit) => k.box(0.14, 0.14, 0.14, '#f7f0e4', GLOW))],
  board: [(k) => { k.box(0.52, 0.68, 0.05, '#8a5a30', WOOD); k.in(T(0, -0.02, 0.035), () => k.box(0.44, 0.56, 0.02, '#fbf3df')); k.in(T(0, 0.33, 0.05), () => k.box(0.18, 0.08, 0.05, '#aeb4bd', METAL)); for (const y of [0.16, 0.04, -0.08, -0.20]) { k.in(T(0.05, y, 0.05), () => k.box(0.24, 0.035, 0.012, '#9c8f7c')); k.in(T(-0.15, y, 0.05), () => k.box(0.07, 0.07, 0.014, '#3fae7c')) } }, (k) => k.in(all(X(0.75), T(0, 0.02, 0)), () => { k.box(0.05, 0.36, 0.05, '#ffc93c'); k.in(T(0, -0.21, 0), () => k.box(0.045, 0.06, 0.045, '#2b2830')) })],
  laptop: [(k) => { k.box(0.70, 0.05, 0.44, '#8d939e', METAL); k.in(T(0, 0.03, -0.02), () => k.box(0.60, 0.02, 0.28, '#2b2e38')); k.in(all(T(0, 0.02, 0.22), X(0.42), T(0, 0.23, 0)), () => { k.box(0.70, 0.46, 0.04, '#8d939e', METAL); k.in(T(0, 0, -0.025), () => k.box(0.62, 0.38, 0.02, '#8ff0d0', GLOW)); k.in(T(0, 0.02, 0.025), () => k.box(0.11, 0.11, 0.02, '#ff5c6c', GLOW)) }) }],
  wrench: [(k) => { k.in(T(0, -0.02, 0), () => { for (const s of [-1, 1]) k.in(all(T(s * 0.13, 0.05, 0), Z(s * -0.2)), () => k.box(0.08, 0.24, 0.09, '#c3c9d2', METAL)); k.in(T(0, -0.10, 0), () => k.box(0.30, 0.10, 0.09, '#c3c9d2', METAL)); k.in(T(0, -0.40, 0), () => k.box(0.10, 0.54, 0.08, '#c3c9d2', METAL)) }) }, (k) => { k.in(X(PI / 2), () => k.loft([[-0.07, 0.14], [0.07, 0.14]], 6, '#e0a83e', METAL)); k.in(T(0, 0, 0.08), () => k.box(0.09, 0.09, 0.02, '#4a3420')) }],
  scroll: [(k) => { k.box(0.56, 0.66, 0.03, '#f6e8c6'); for (const s of [-1, 1]) k.in(all(T(0, s * 0.35, 0.01), Z(PI / 2)), () => k.loft([[-0.33, 0.055], [0.33, 0.055]], 6, '#d9b77c')); for (const [y, w] of [[0.20, 0.40], [0.10, 0.36], [0, 0.40], [-0.10, 0.24]]) k.in(T(-0.2 + w / 2, y, 0.02), () => k.box(w, 0.035, 0.012, '#5a4a3c')) }, (k) => k.in(T(0, 0.02, 0.02), () => { k.box(0.035, 0.30, 0.035, '#f7f0e4'); k.in(all(T(0.05, 0.30, 0), Z(-0.15)), () => k.box(0.15, 0.46, 0.03, '#fffaf0', CLOTH, 0.35)) })],
  plane: [(k) => { for (const s of [-1, 1]) k.in(all(Z(s * 0.28), T(s * 0.13, 0, 0)), () => k.loft([[-0.012, 0.13, 0.22], [0.012, 0.13, 0.22]], 4, '#fffaf0')); k.in(T(0, -0.05, 0.02), () => k.box(0.03, 0.12, 0.42, '#d9e4ea')); k.in(T(0, 0.01, 0.27), () => k.box(0.06, 0.03, 0.12, '#ff5c6c')) }],
  mug: [(k) => k.in(all(X(1.5), T(0, 0.06, 0.05)), () => { k.loft([[-0.11, 0.095], [0.11, 0.105]], 8, '#e9e2d6', STONE); k.in(T(0, 0.112, 0), () => k.box(0.12, 0.01, 0.12, '#5a3420')); k.in(T(0.14, 0, 0), () => k.hoop(0.055, 0.03, '#e9e2d6', STONE, 6)) })],
  cards: [(k) => { for (const i of [-1, 0, 1]) k.in(all(Z(-i * 0.26), T(i * 0.05, 0.10, -i * 0.012)), () => { k.box(0.20, 0.30, 0.012, '#fffaf0'); k.in(T(0, 0, 0.012), () => k.box(0.14, 0.23, 0.01, '#b03a48')) }) }],
}

/** Every joint's place for this pose, `at` in the world. Unused things get no size. */
export function joints(p: Pose, at: Mat, wide = 1): Mat[] {
  const none = G(0), hips = all(at, T(p.x ?? 0, p.hip, 0)), chest = all(hips, Y(p.twist ?? 0), X(p.lean ?? 0), Z(p.tilt ?? 0)), [yaw, nod, roll = 0] = p.head ?? [0, 0], head = all(chest, T(0, 0.76, 0.02), Y(yaw), X(nod), Z(roll))
  const arm = (s: number, l: Limb) => { const up = all(chest, T(s * 0.42 * wide, 0.53, 0), Z(s * l.out), X(-l.up)), fore = all(up, T(0, -0.33, 0), X(-l.bend)); return [up, fore, all(fore, T(0, -0.40, 0.01))] }
  const leg = (s: number, l: Limb) => { const up = all(hips, T(s * 0.19 * wide, 0, 0), Z(s * l.out), X(-l.up)); return [up, all(up, T(0, -0.36, 0), X(l.bend))] }
  const still: Limb = { up: 0, out: 0, bend: 0 }, [rl, ll] = p.legs ?? [still, still], [ru, rf, right] = arm(1, p.R), [lu, lf, left] = arm(-1, p.L), things = p.at?.({ chest, head, right, left }) ?? []
  return [hips, chest, head, ru, rf, lu, lf, ...leg(1, rl), ...leg(-1, ll), p.own ? right : none, ...[0, 1, 2, 3].map((i) => things[i] ?? none)]
}
export const blinks = (t: number, phase: number) => abs(cos(phase * 7)) * 3 + 2.4 > (t + phase * 5) % 6 && (t + phase * 5) % 6 > abs(cos(phase * 7)) * 3 + 2.2
