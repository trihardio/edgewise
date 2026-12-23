// The Desk's people (Rassam, 2026-12-24): each a character with a job, never a robot (references/avoid/04). A face is a 16 by 16
// picture on the front of the head. `own` is the thing a person carries while nothing else needs that hand.
import { all, CLOTH, FACE, GLOW, HAIR, METAL, shade, SKIN, STONE, T, WOOD, X, Y, Z, type Kit } from './mesh'

type Colour = string
interface Person {
  skin: Colour; coat: Colour; sleeve?: Colour; cuff?: Colour; shirt?: Colour; pants?: Colour; boots?: Colour; belt?: Colour
  wide?: number; jaw?: number; nose?: number; robe?: boolean
  face: (d: Dab, shut: boolean) => void; head: (k: Kit) => void; body?: (k: Kit) => void; own?: (k: Kit) => void
}
/** The joints, in the order moves.ts places them. The last five carry whatever the person is using. */
export const HIPS = 0, CHEST = 1, HEAD = 2, ARM_R = 3, FORE_R = 4, ARM_L = 5, FORE_L = 6, LEG_R = 7, SHIN_R = 8, LEG_L = 9, SHIN_L = 10, OWN = 11, TOOL = 12, TOOL_2 = 13, TOOL_3 = 14, TOOL_4 = 15
export const HIP_Y = 0.74

// ── faces: 16 by 16 paint, x 0 to 15 from the viewer's left, y 0 at the top ──
const W = '#f7f0e4', K = '#17110f'
type Dab = (x: number, y: number, w: number, h: number, color: string) => void
function eyes(d: Dab, { iris = '#4a2f1c', y = 7, brow = K, mean = 0, tall = 3, lash = false } = {}, shut = false) {
  for (const s of [0, 1]) { const x = s ? 9 : 4
    if (shut) { d(x, y + 1, 3, 1, K); d(x, y, 3, 1, '#00000030') } else { d(x, y, 3, tall, W); d(s ? x : x + 1, y, 2, tall, iris); d(s ? x : x + 2, y + 1, 1, tall - 1, K); d(s ? x + 1 : x + 1, y, 1, 1, '#ffffff'); if (lash) d(s ? x + 3 : x - 1, y, 1, 1, K) }
    d(x, y + (shut ? 2 : tall), 3, 1, '#00000038')
    if (brow) for (let i = 0; i < 4; i++) { const inner = s ? i : 3 - i; d(s ? 9 + i : 3 + i, y - 2 + Math.round(mean * (1.5 - inner) * 0.5), 1, 1 + (inner < 2 ? 1 : 0), brow) } }
}
const smile = (d: Dab, y = 13, c = '#6b2b22') => { d(6, y, 4, 1, c); d(5, y - 1, 1, 1, c); d(10, y - 1, 1, 1, c) }

// ── tools and hats ───────────────────────────────────────────────────────────
const brimHat = (k: Kit, c: string, band: string, { r = 0.60, tall = 0.36, dent = true, curl = 0.05 } = {}) => k.in(all(T(0, 0.70, -0.01), X(-0.08)), () => {
  k.loft([[curl, r, r * 0.92], [-0.01, r * 0.80, r * 0.76], [0.02, 0.36, 0.35]], 10, c); k.loft([[0.0, 0.405, 0.385], [0.10, 0.40, 0.38]], 8, band)
  k.loft([[0.08, 0.39, 0.37], [tall * 0.8, 0.33, 0.30], [tall, dent ? 0.25 : 0.29, 0.22]], 8, c); if (dent) k.in(T(0, tall + 0.005, 0), () => k.box(0.12, 0.03, 0.34, shade(c, 0.55))) })
const hairCap = (k: Kit, c: string, { down = 0.42, front = 0.66, puff = 1 } = {}) => { k.loft([[front, 0.415 * puff, 0.405], [0.80, 0.35 * puff, 0.35, 0, -0.02], [0.91, 0.19, 0.2, 0, -0.03]], 8, c, HAIR); k.in(T(0, 0, -0.13), () => k.loft([[down, 0.40 * puff, 0.28], [front + 0.03, 0.425 * puff, 0.30]], 8, c, HAIR)) }
const beard = (k: Kit, c: string, long = 0) => { k.loft([[-0.12 - long, 0.10, 0.09, 0, 0.16], [-0.04 - long * 0.5, 0.24, 0.17, 0, 0.14], [0.14, 0.335, 0.30, 0, 0.09], [0.22, 0.365, 0.335, 0, 0.05]], 8, c, HAIR) }
const tache = (k: Kit, c: string, w = 0.2) => { for (const s of [-1, 1]) k.in(all(T(s * w * 0.5, 0.215, 0.405), Z(-s * 0.28)), () => k.box(w * 1.15, 0.085, 0.09, c, HAIR, 0.8)) }
const specs = (k: Kit, c: string, r = 0.13) => { for (const s of [-1, 1]) { k.in(T(s * 0.165, 0.425, 0.435), () => k.hoop(r, 0.032, c, METAL, 8)); k.in(T(s * 0.36, 0.44, 0.2), () => k.box(0.03, 0.03, 0.45, c, METAL)) } k.in(T(0, 0.44, 0.44), () => k.box(0.08, 0.032, 0.03, c, METAL)) }
const GOLD = '#e0a83e', STEEL = '#aeb4bd'

export const CAST: Record<string, Person> = {
  lemma: { skin: '#eeb08a', coat: '#3a3541', sleeve: '#f1ebe0', cuff: '#d8cfc0', shirt: '#f1ebe0', pants: '#2f4a63', boots: '#6b3f28', face: (d, s) => { eyes(d, { iris: '#2f8f86', brow: '#8f4a1d' }, s); smile(d) },
    head: (k) => { hairCap(k, '#c8692a', { front: 0.68 }); k.in(all(T(0.06, 0.88, 0.20), Z(-0.16), X(0.15)), () => k.box(0.62, 0.20, 0.34, '#dd7f35', HAIR, 0.75)); k.in(all(T(-0.17, 0.99, 0.16), Z(0.3)), () => k.box(0.30, 0.15, 0.26, '#e9964a', HAIR, 0.6)); specs(k, '#f0c25a') },
    body: (k) => { for (const s of [-1, 1]) k.in(all(T(s * 0.10, 1.385, 0.27), Z(s * 0.12)), () => k.box(0.17, 0.13, 0.08, '#ff5c6c', CLOTH, 1)); k.in(T(0, 1.385, 0.29), () => k.box(0.07, 0.08, 0.08, '#c93c4d')) },
    own: (k) => k.in(all(X(1.45), T(0, 0.02, 0.0)), () => { k.in(T(0, 0.30, 0), () => { k.box(0.24, 0.05, 0.24, GOLD, METAL); }); k.in(T(0, 0.02, 0), () => { k.box(0.27, 0.06, 0.27, GOLD, METAL) }); k.in(T(0, 0.16, 0), () => k.box(0.18, 0.24, 0.18, '#ffd98a', GLOW)); for (const [x, z] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) k.in(T(x * 0.11, 0.16, z * 0.11), () => k.box(0.035, 0.26, 0.035, '#8a5f1f', METAL)); k.in(T(0, 0.38, 0), () => k.hoop(0.08, 0.03, GOLD, METAL, 6)) }) },
  research: { skin: '#e2a27a', coat: '#b98a4e', shirt: '#efe7d6', pants: '#5a4632', boots: '#3a271c', belt: '#5a3b22', nose: 1.25, face: (d, s) => { eyes(d, { iris: '#6b4423', brow: '#4a2c17', mean: 1 }, s); d(6, 13, 4, 1, '#6b2b22') },
    head: (k) => { hairCap(k, '#5a3820', { front: 0.64 }); brimHat(k, '#8a5a30', '#33211a'); tache(k, '#5a3820') },
    body: (k) => { for (const s of [-1, 1]) k.in(all(T(s * 0.17, 1.33, 0.235), Z(s * -0.55), X(-0.1)), () => k.box(0.15, 0.24, 0.06, '#d3a565')); k.in(T(0, 1.18, 0.275), () => k.box(0.075, 0.40, 0.03, '#7a2f2a')); k.loft([[0.50, 0.40, 0.30], [0.76, 0.34, 0.25]], 8, '#a87c44') },
    own: (k) => k.in(all(X(1.4), T(0, 0.12, 0)), () => { k.box(0.07, 0.42, 0.07, '#7a4a28', WOOD); k.in(T(0, 0.46, 0), () => { k.hoop(0.23, 0.065, GOLD, METAL, 10); k.in(X(Math.PI / 2), () => k.loft([[-0.012, 0.21], [0.012, 0.21]], 10, '#9fe6e6', GLOW)) }) }) },
  news: { skin: '#c98358', coat: '#37a39b', pants: '#33435c', boots: '#e8e2d6', jaw: 0.92, nose: 0.82, face: (d, s) => { eyes(d, { iris: '#3b2417', brow: '#1d1414', lash: true, tall: 4, y: 6 }, s); d(6, 13, 4, 1, '#a83c3c'); d(7, 14, 2, 1, '#c85050') },
    head: (k) => { hairCap(k, '#2a2028', { front: 0.66, down: 0.02, puff: 1.06 }); k.in(all(T(-0.06, 0.72, 0.34), Z(0.1)), () => k.box(0.62, 0.17, 0.14, '#3b2d38', HAIR, 0.92)); k.in(T(0, 0.42, 0), () => k.hoop(0.52, 0.07, STEEL, METAL, 8, -0.25, 0.25)); for (const s of [-1, 1]) k.in(all(T(s * 0.50, 0.40, 0), Z(Math.PI / 2)), () => { k.loft([[-0.075, 0.17], [0.075, 0.17]], 8, '#26232b'); k.in(T(0, -s * 0.085, 0), () => k.loft([[-0.02, 0.105], [0.02, 0.105]], 8, '#ffd166', GLOW)) }); k.in(all(T(-0.36, 0.22, 0.30), Y(0.72), Z(0.12)), () => k.box(0.42, 0.03, 0.03, STEEL, METAL)); k.in(T(-0.17, 0.17, 0.46), () => k.box(0.11, 0.08, 0.08, '#17141a')) },
    body: (k) => { k.loft([[1.38, 0.20], [1.50, 0.18]], 8, '#2d8a83'); k.in(T(0, 1.05, 0.262), () => k.box(0.46, 0.09, 0.03, '#f5e6c0')); k.in(T(0, 1.05, -0.32), () => { k.box(0.44, 0.52, 0.20, '#4b4f5c', METAL); k.in(T(0.15, 0.72, 0), () => k.box(0.035, 0.95, 0.035, STEEL, METAL)); k.in(T(0.15, 1.22, 0), () => k.box(0.08, 0.08, 0.08, '#ff6a4d', GLOW)) }) },
    own: (k) => k.in(all(X(1.4), T(0, 0.10, 0)), () => { k.loft([[-0.16, 0.05], [0.20, 0.075]], 6, '#26232b'); k.loft([[0.18, 0.10], [0.24, 0.10]], 8, GOLD, METAL); k.in(T(0, 0.35, 0), () => k.ball(0.145, STEEL, METAL, 8)) }) },
  'strategy-lab': { skin: '#e8ab86', coat: '#2f7d5c', cuff: GOLD, robe: true, boots: '#4a2f1c', belt: '#6b4423', nose: 1.4, face: (d, s) => eyes(d, { iris: '#3f9fc0', brow: '#f4f0e6', mean: 0.6 }, s),
    head: (k) => { hairCap(k, '#e9e4da', { front: 0.60, down: -0.06, puff: 1.08 }); beard(k, '#f1ede4', 0.50); tache(k, '#fffaf0', 0.27); k.in(all(T(0, 0.68, -0.02), X(-0.1)), () => { k.loft([[0.07, 0.68, 0.62], [0, 0.52, 0.49], [0.03, 0.36, 0.35]], 10, '#2a6e8c'); k.loft([[0.01, 0.415, 0.40], [0.13, 0.385, 0.37]], 8, GOLD); k.loft([[0.10, 0.385, 0.37], [0.36, 0.25, 0.24, 0.02, -0.03], [0.50, 0.14, 0.14, 0.10, -0.08], [0.60, 0.03, 0.03, 0.26, -0.10]], 8, '#3385a8'); k.in(all(T(-0.05, 0.25, 0.30), X(-0.5), Z(0.3)), () => k.box(0.11, 0.11, 0.02, '#ffe08a', GLOW)) }) },
    own: (k) => k.in(all(X(1.4), T(0, 0.10, 0)), () => { k.loft([[-0.02, 0.15], [0.06, 0.22], [0.20, 0.23], [0.32, 0.12]], 8, '#6ff0c8', GLOW); k.loft([[0.32, 0.075], [0.50, 0.075]], 6, '#cdf3ee', METAL); k.loft([[0.50, 0.10], [0.55, 0.10]], 6, '#a86b32', WOOD); k.in(T(0.05, 0.70, 0), () => k.box(0.08, 0.08, 0.08, '#6ff0c8', GLOW)); k.in(T(-0.06, 0.84, 0), () => k.box(0.055, 0.055, 0.055, '#a8ffe2', GLOW)) }) },
  insider: { skin: '#c79a78', coat: '#4a4656', shirt: '#26242c', pants: '#2b2932', boots: '#1f1c22', belt: '#2a2730', nose: 1.1, face: (d) => d(6, 13, 4, 1, '#5a2a22'),
    head: (k) => { hairCap(k, '#2f2726', { front: 0.62 }); brimHat(k, '#3a3746', '#59c2b8', { r: 0.70, tall: 0.34 }); for (const s of [-1, 1]) k.in(T(s * 0.165, 0.43, 0.40), () => k.box(0.24, 0.17, 0.06, '#121016', METAL)); k.in(T(0, 0.45, 0.41), () => k.box(0.12, 0.04, 0.05, '#121016', METAL)); k.loft([[-0.02, 0.24, 0.22, 0, 0.06], [0.12, 0.33, 0.32, 0, 0.04]], 8, '#4b3a34', HAIR) },
    body: (k) => { for (const s of [-1, 1]) k.in(all(T(s * 0.21, 1.46, 0.10), Z(s * -0.35), X(-0.12)), () => k.box(0.18, 0.36, 0.30, '#5a5568')); k.loft([[1.36, 0.23, 0.22], [1.50, 0.21, 0.21]], 8, '#59c2b8') },
    own: (k) => k.in(all(X(1.4), T(0, 0.14, 0.02), X(Math.PI / 2)), () => { k.loft([[-0.03, 0.13], [0.03, 0.13]], 10, GOLD, METAL); k.in(T(0, 0.035, 0), () => k.box(0.05, 0.02, 0.14, '#fff0b8', GLOW)) }) },
  world: { skin: '#f2b896', coat: '#3a8f7a', pants: '#5b4a3c', boots: '#7a4a2c', jaw: 0.9, nose: 0.8, face: (d, s) => { eyes(d, { iris: '#3f9a4c', brow: '#9c3f1f', lash: true, tall: 4, y: 6 }, s); smile(d, 13, '#b0443c') },
    head: (k) => { hairCap(k, '#b8482a', { front: 0.66, down: 0.18, puff: 1.04 }); k.in(all(T(0.10, 0.74, 0.32), Z(-0.12)), () => k.box(0.58, 0.16, 0.16, '#cf5a34', HAIR, 0.85)); k.in(T(0, 1.02, -0.10), () => k.ball(0.20, '#cf5a34', HAIR, 7)); for (const s of [-1, 1]) k.in(T(s * 0.43, 0.20, 0.02), () => k.box(0.06, 0.08, 0.06, GOLD, METAL)) },
    body: (k) => { k.loft([[1.36, 0.20], [1.53, 0.18]], 8, '#2f7866'); for (const y of [0.95, 1.08]) k.loft([[y, 0.375, 0.262], [y + 0.05, 0.385, 0.266]], 8, '#e9dcc0') },
    own: (k) => k.in(all(X(1.4), T(0, 0.30, 0)), () => { k.ball(0.20, '#3f8fc4', CLOTH, 8); for (const [x, y, z, w, h] of [[-0.08, 0.06, 0.15, 0.16, 0.14], [0.10, -0.05, 0.14, 0.12, 0.12], [0.15, 0.08, -0.04, 0.10, 0.12], [-0.15, -0.04, -0.06, 0.10, 0.16]]) k.in(T(x, y, z), () => k.box(w, h, 0.10, '#7fc46a')); k.in(Z(0.35), () => k.hoop(0.25, 0.035, GOLD, METAL, 10)); k.in(T(0, -0.27, 0), () => k.box(0.16, 0.05, 0.16, '#7a4a28', WOOD)) }) },
  'pump-review': { skin: '#8a5434', coat: '#c0702f', shirt: '#e6d9bd', pants: '#3d4552', boots: '#2e221c', belt: '#4a3020', nose: 1.2, face: (d, s) => eyes(d, { iris: '#2a170e', brow: '#1a1210', mean: 0.8 }, s),
    head: (k) => { hairCap(k, '#1d1614', { front: 0.60 }); beard(k, '#231a17', 0.06); tache(k, '#2d211d'); k.in(all(T(0, 0.68, 0), X(-0.10)), () => { k.loft([[0, 0.44, 0.44], [0.13, 0.50, 0.50, 0, 0.02], [0.24, 0.33, 0.34]], 8, '#5d5f52'); k.in(T(0, 0.03, 0.46), () => k.box(0.52, 0.05, 0.26, '#45473d', CLOTH, 1)); for (const s of [-1, 1]) k.in(all(T(s * 0.15, 0.14, 0.51), X(-0.3)), () => { k.hoop(0.10, 0.045, GOLD, METAL, 8); k.box(0.13, 0.13, 0.03, '#9fe6e6', GLOW) }) }) },
    body: (k) => { for (const s of [-1, 1]) k.in(T(s * 0.20, 1.12, 0.25), () => k.box(0.06, 0.52, 0.05, '#4a3020')) },
    own: (k) => k.in(all(X(1.4), T(0, 0.30, 0.02)), () => { k.in(X(Math.PI / 2), () => { k.loft([[-0.05, 0.22], [0.05, 0.22]], 10, GOLD, METAL); k.in(T(0, 0.055, 0), () => k.loft([[-0.01, 0.17], [0.01, 0.17]], 10, '#f7f0e0', GLOW)) }); k.in(all(T(0.05, 0.05, 0.08), Z(-0.8)), () => k.box(0.035, 0.16, 0.02, '#c93c4d')); k.in(T(0, -0.25, 0), () => k.box(0.08, 0.10, 0.08, GOLD, METAL)) }) },
  'trade-planner': { skin: '#e3a184', coat: '#2f4468', shirt: '#f1ebe0', pants: '#e4dccb', boots: '#2a2220', nose: 1.15, face: (d, s) => eyes(d, { iris: '#3f86b8', brow: '#e9e4da' }, s),
    head: (k) => { hairCap(k, '#e4dfd5', { front: 0.58 }); beard(k, '#f1ede4', 0.02); tache(k, '#fffaf0', 0.22); k.in(all(T(0, 0.66, 0), X(-0.12)), () => { k.loft([[0, 0.43, 0.42], [0.13, 0.43, 0.42]], 8, '#1f2b45'); k.loft([[0.12, 0.44, 0.43], [0.22, 0.55, 0.54], [0.31, 0.44, 0.43]], 8, '#f4efe4'); k.in(T(0, 0.0, 0.46), () => k.box(0.50, 0.05, 0.24, '#141a28', METAL)); k.in(T(0, 0.12, 0.44), () => k.box(0.15, 0.15, 0.05, GOLD, METAL)) }) },
    body: (k) => { for (const s of [-1, 1]) { k.in(T(s * 0.40, 1.42, 0), () => k.box(0.26, 0.07, 0.26, GOLD, METAL)); for (const y of [0.92, 1.08]) k.in(T(s * 0.17, y, 0.262), () => k.box(0.06, 0.06, 0.04, GOLD, METAL)) } },
    own: (k) => k.in(all(X(1.4), T(0, 0.02, 0)), () => { k.loft([[-0.16, 0.10], [0.14, 0.10]], 8, '#7a4a28', WOOD); k.loft([[0.12, 0.115], [0.17, 0.115]], 8, GOLD, METAL); k.loft([[0.17, 0.08], [0.40, 0.08]], 8, GOLD, METAL); k.loft([[0.40, 0.095], [0.45, 0.095]], 8, '#9fe6e6', GLOW) }) },
  'average-down': { skin: '#b87850', coat: '#e2932f', sleeve: '#4a5563', shirt: '#4a5563', pants: '#41526b', boots: '#8a5a34', belt: '#4a3020', wide: 1.08, face: (d, s) => { eyes(d, { iris: '#3a2413', brow: '#1e1613' }, s); d(6, 13, 4, 1, '#5a2a22') },
    head: (k) => { hairCap(k, '#241a16', { front: 0.60 }); k.loft([[-0.02, 0.22, 0.21, 0, 0.06], [0.14, 0.335, 0.33, 0, 0.04]], 8, '#3a2a22', HAIR); tache(k, '#241a16', 0.17); k.in(all(T(0, 0.64, 0), X(-0.08)), () => { k.loft([[0, 0.54, 0.56], [0.05, 0.54, 0.56]], 10, '#f0b22e'); k.loft([[0.04, 0.46, 0.46], [0.22, 0.41, 0.42], [0.36, 0.22, 0.24]], 8, '#ffc93c'); k.in(T(0, 0.24, 0), () => k.box(0.10, 0.30, 0.86, '#ffdf7a', CLOTH, 1, 0.45)); k.in(T(0, 0.17, 0.46), () => { k.box(0.17, 0.15, 0.08, '#2b2830'); k.in(T(0, 0, 0.05), () => k.box(0.10, 0.09, 0.03, '#fff6c8', GLOW)) }) }) },
    body: (k) => { for (const s of [-1, 1]) k.in(T(s * 0.26, 1.10, 0.262), () => k.box(0.08, 0.54, 0.04, '#fff2b0')); k.loft([[0.94, 0.41, 0.264], [1.01, 0.42, 0.27]], 8, '#fff2b0') },
    own: (k) => k.in(all(X(1.4), T(0, 0.16, 0)), () => { for (const [i, h] of [0.40, 0.27, 0.14].entries()) k.in(T(-0.17 + i * 0.17, h / 2, 0), () => k.box(0.17, h, 0.22, ['#c9683c', '#b5562f', '#9c4524'][i], STONE)) }) },
  portfolio: { skin: '#dba27e', coat: '#8c3d4e', shirt: '#f1ebe0', pants: '#3f3444', boots: '#2e2230', jaw: 0.9, nose: 0.9, face: (d, s) => { eyes(d, { iris: '#5a7a3c', brow: '#b8b2ac', lash: true }, s); smile(d, 13, '#a83c4c') },
    head: (k) => { hairCap(k, '#cfcac6', { front: 0.66, puff: 1.03 }); k.in(T(0, 0.76, 0.28), () => k.box(0.60, 0.14, 0.20, '#e2ddd8', HAIR, 0.8)); k.in(T(0, 1.00, -0.16), () => k.ball(0.18, '#dcd6d1', HAIR, 7)); specs(k, GOLD, 0.115); for (const s of [-1, 1]) k.in(T(s * 0.43, 0.20, 0.02), () => k.box(0.07, 0.07, 0.07, '#fffaf0', GLOW)) },
    body: (k) => { for (let i = -2; i < 3; i++) k.in(T(i * 0.085, 1.36 - 0.045 * (2 - Math.abs(i)), 0.25), () => k.box(0.07, 0.07, 0.07, '#fffaf0', GLOW)); for (const s of [-1, 1]) k.in(all(T(s * 0.16, 1.26, 0.25), Z(s * -0.4)), () => k.box(0.12, 0.28, 0.05, '#a34a5d')) },
    own: (k) => k.in(all(X(1.4), T(0, 0.02, 0)), () => { k.box(0.06, 0.56, 0.06, GOLD, METAL); k.in(T(0, 0.40, 0), () => k.hoop(0.13, 0.06, GOLD, METAL, 8)); for (const y of [-0.22, -0.10]) k.in(T(0.09, y, 0), () => k.box(0.14, 0.06, 0.05, GOLD, METAL)) }) },
  backtest: { skin: '#f0bd9c', coat: '#ece6da', shirt: '#3b4452', pants: '#4a4f5c', boots: '#2a2622', jaw: 0.92, nose: 1.1, face: (d, s) => { eyes(d, { iris: '#4a86c0', brow: '#efeae0', mean: -0.6 }, s); smile(d) },
    head: (k) => { hairCap(k, '#efeae0', { front: 0.70, puff: 1.08 }); for (const [x, y, z, a] of [[-0.40, 0.62, 0, 0.9], [0.40, 0.62, 0, -0.9], [-0.30, 0.86, 0, 0.5], [0.30, 0.86, 0, -0.5], [-0.10, 0.96, 0.02, 0.15], [0.12, 0.96, -0.02, -0.2], [-0.42, 0.42, -0.10, 1.2], [0.42, 0.42, -0.10, -1.2]]) k.in(all(T(x, y, z), Z(a)), () => k.box(0.20, 0.30, 0.26, '#fffaf0', HAIR, 0.25)); tache(k, '#fffaf0', 0.16); for (const s of [-1, 1]) k.in(all(T(s * 0.16, 0.68, 0.40), X(-0.25)), () => { k.hoop(0.12, 0.05, '#7a5a34', METAL, 8); k.box(0.17, 0.17, 0.03, '#8fe0d8', GLOW) }) },
    body: (k) => { k.in(T(0.20, 1.14, 0.265), () => { k.box(0.14, 0.13, 0.03, '#d2cbbd'); k.in(T(0.02, 0.09, 0.01), () => k.box(0.03, 0.12, 0.03, '#c93c4d')) }); k.loft([[0.48, 0.38, 0.29], [0.76, 0.34, 0.25]], 8, '#ddd6c8') },
    own: (k) => k.in(all(X(1.4), T(0, 0.24, 0)), () => { for (const y of [-0.23, 0.23]) k.in(T(0, y, 0), () => k.box(0.32, 0.055, 0.32, '#8a5a34', WOOD)); k.loft([[-0.20, 0.13], [-0.10, 0.12], [0, 0.03]], 6, '#ffd98a', GLOW); k.loft([[0, 0.03], [0.10, 0.12], [0.20, 0.13]], 6, '#bfeeea', METAL); for (const [x, z] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) k.in(T(x * 0.13, 0, z * 0.13), () => k.box(0.03, 0.42, 0.03, GOLD, METAL)) }) },
  screener: { skin: '#d19069', coat: '#5a7391', shirt: '#d9c49a', pants: '#7a6a50', boots: '#4a3020', belt: '#4a3020', nose: 1.25, face: (d, s) => eyes(d, { iris: '#4f7f8a', brow: '#9a918a' }, s),
    head: (k) => { hairCap(k, '#8f8680', { front: 0.58 }); beard(k, '#a49a92', 0.16); tache(k, '#b8aea6', 0.24); brimHat(k, '#d6a955', '#6a3f22', { r: 0.74, tall: 0.34, curl: 0.14 }) }, body: (k) => k.loft([[1.36, 0.22, 0.21], [1.47, 0.20, 0.20]], 8, '#c4503c'),
    own: (k) => k.in(all(X(1.4), T(0, 0.14, 0.12), X(0.5)), () => { k.loft([[-0.05, 0.16], [0.06, 0.29]], 10, STEEL, METAL); for (let i = 0; i < 7; i++) k.in(T(Math.sin(i * 2.4) * 0.05 * Math.sqrt(i), 0.07, Math.cos(i * 2.4) * 0.05 * Math.sqrt(i)), () => k.box(0.075, 0.06, 0.075, '#ffd24a', GLOW)) }) },
  _generic: { skin: '#d6a07c', coat: '#5d5866', shirt: '#e9e2d6', pants: '#3b3a44', boots: '#3a2c26', face: (d, s) => { eyes(d, {}, s); smile(d) }, head: (k) => hairCap(k, '#4a3a32', { front: 0.66 }) },
}

/** The body everyone shares, each part built around its own joint. */
export function person(k: Kit, o: Person) {
  const { skin, coat, pants = '#3b3a44', boots = '#4a3426', wide = 1 } = o, sleeve = o.sleeve ?? coat
  k.bone = HIPS; if (o.robe) k.loft([[-0.72, 0.50, 0.42], [-0.29, 0.40, 0.33], [0.12, 0.31, 0.25]], 8, coat); else k.loft([[-0.07, 0.29 * wide, 0.20], [0.08, 0.32 * wide, 0.23]], 8, pants)
  for (const [leg, shin] of [[LEG_R, SHIN_R], [LEG_L, SHIN_L]]) {
    k.bone = leg; k.loft([[-0.40, 0.13, 0.135], [0.02, 0.155, 0.17]], 6, pants)
    k.bone = shin; k.loft([[-0.20, 0.125, 0.13], [0.03, 0.13, 0.137]], 6, pants); k.in(T(0, -0.27, 0.05), () => k.box(0.27, 0.22, 0.44, boots, CLOTH, 0.86))
  }
  k.bone = CHEST; k.in(T(0, -HIP_Y, 0), () => {
    k.loft([[0.70, 0.31 * wide, 0.22], [0.80, 0.33 * wide, 0.235], [1.14, 0.40 * wide, 0.26], [1.36, 0.36 * wide, 0.22], [1.45, 0.17, 0.15]], 8, coat)
    if (o.shirt) k.in(all(T(0, 1.16, 0.235), X(-0.09)), () => k.loft([[-0.30, 0.02, 0.02], [0.24, 0.15, 0.03]], 4, o.shirt!))
    if (o.belt) { k.loft([[0.74, 0.335 * wide, 0.245], [0.84, 0.345 * wide, 0.252]], 8, o.belt); k.in(T(0, 0.79, 0.25), () => k.box(0.13, 0.13, 0.05, '#d9a441', METAL)) }
    o.body?.(k); k.loft([[1.38, 0.12], [1.52, 0.12]], 6, shade(skin, 0.8), SKIN)
  })
  for (const [s, up, fore] of [[1, ARM_R, FORE_R], [-1, ARM_L, FORE_L]]) {
    k.bone = up; k.loft([[-0.34, 0.11], [-0.18, 0.125], [0.04, 0.145], [0.10, 0.09]], 6, sleeve)
    k.bone = fore; k.loft([[-0.24, 0.125], [0.05, 0.11]], 6, sleeve); k.loft([[-0.29, 0.138], [-0.22, 0.138]], 6, o.cuff ?? shade(sleeve, 0.7))
    k.in(T(0, -0.40, 0.01), () => { k.box(0.21, 0.24, 0.23, skin, SKIN, 1.05); k.in(all(T(-s * 0.12, 0.03, 0.06), Z(-s * 0.5)), () => k.box(0.08, 0.18, 0.1, skin, SKIN)) })
  }
  k.bone = HEAD; const nose = o.nose ?? 1
  k.loft([[0, 0.20, 0.20, 0, 0.05], [0.10, 0.31 * (o.jaw ?? 1), 0.30, 0, 0.03], [0.34, 0.385, 0.36], [0.62, 0.385, 0.375], [0.78, 0.30, 0.31, 0, -0.02], [0.84, 0.16, 0.18, 0, -0.02]], 8, skin, FACE)
  k.in(all(T(0, 0.335, 0.40), X(-0.15)), () => k.box(0.115 * nose, 0.16 * nose, 0.12 * nose, shade(skin, 1.05), SKIN, 0.6, 0.35))
  for (const s of [-1, 1]) k.in(T(s * 0.40, 0.36, -0.01), () => k.box(0.08, 0.19, 0.13, shade(skin, 0.92), SKIN))
  o.head(k)
  k.bone = OWN; o.own?.(k)
}
