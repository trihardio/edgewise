// The Atlas picture, drawn on the graphics card (WebGL 2, no library): the glass brain, the links as fibres and the points. Light adds
// up in a buffer that can hold more than white, then one last pass spreads a soft glow and brings it back to the screen's range.
// AtlasView.tsx owns the camera and the names; it calls draw() only while something moves, so a still map costs nothing.
import type { V3 } from './layout'
import { dust, folds, membrane, tract, type Skin } from './layout'

export const REGIONS = 8 // the most regions the shaders can colour; the server sends six
const SEG = 16 // straight pieces in one fibre
const SPARKS = 2600

export interface Look {
  w: number; h: number; dpr: number
  cx: number; cy: number; S: number; yaw: number; pitch: number; zoom: number
  vis: Float32Array // 0..1 for each region
  lit: Float32Array // 0..1 for each point
  order: Uint16Array; count: number // the points to draw, far to near
  dim: number // 0 at rest, 1 with a point in focus
  own: number // how strongly the focused point's links show
  wave: number // how far they have grown outward; the light runs at the front
  born: number // 0..1, the map building up on opening
}
export interface Graph { pos: V3[]; region: number[]; key: string[]; links: number[]; size: number[]; star: boolean[]; edges: [number, number][] }
export type RGB = [number, number, number]

const HEAD = `#version 300 es
precision highp float;
uniform vec2 uView; uniform vec3 uAt; uniform vec4 uRot; uniform float uDpr;
uniform vec3 uCol[${REGIONS}]; uniform float uVis[${REGIONS}];
vec3 turn(vec3 p) { float y1 = p.x * uRot.x + p.y * uRot.y; return vec3(p.x * uRot.y - p.y * uRot.x, y1 * uRot.w - p.z * uRot.z, y1 * uRot.z + p.z * uRot.w); }
vec4 see(vec3 p) { // layout.ts project(), kept the same: screen x, y, depth, scale
  vec3 q = turn(p); float k = 5.0 / (5.0 - q.y);
  return vec4(uAt.x - uAt.z * q.x * k, uAt.y - uAt.z * q.z * k, q.y, k);
}
float facing(vec3 p, vec3 n) { return dot(turn(n), normalize(vec3(0.0, 5.0, 0.0) - turn(p))); } // 1 towards the viewer, 0 at the edge
vec4 put(vec2 s) { return vec4(s.x / uView.x * 2.0 - 1.0, 1.0 - s.y / uView.y * 2.0, 0.0, 1.0); }
vec3 deep(vec3 c) { return c * c * (1.6 - 0.6 * c); } // light that adds up washes out, so it starts richer than the ink
`
const FRAG = `#version 300 es
precision highp float;
out vec4 o;
`

const SKIN_V = `${HEAD}
layout(location=0) in vec3 p; layout(location=1) in vec3 n; layout(location=2) in vec3 r;
uniform float uDim, uBorn; out vec3 vC; out float vF;
void main() {
  vF = facing(p, n); gl_Position = put(see(p).xy);
  float show = mix(uVis[int(r.x)], uVis[int(r.y)], r.z);
  vC = deep(mix(uCol[int(r.x)], uCol[int(r.y)], r.z)) * mix(0.25, 1.0, show) * mix(1.0, 0.45, uDim) * uBorn;
}`
const SKIN_F = `${FRAG}in vec3 vC; in float vF;
void main() { float e = 1.0 - min(1.0, abs(vF)); o = vec4(vC * (0.012 + 0.34 * pow(e, 4.0)) * (vF > 0.0 ? 1.0 : 0.35), 0.0); }`

const FOLD_V = `${HEAD}
layout(location=0) in vec3 p; layout(location=1) in vec3 n; layout(location=2) in vec3 r;
layout(location=3) in vec3 p2; layout(location=4) in vec3 n2; layout(location=5) in vec3 r2;
uniform float uDim, uBorn; out vec3 vC; out float vS;
void main() {
  bool far = gl_VertexID > 1; float side = (gl_VertexID & 1) == 0 ? -1.0 : 1.0;
  vec4 a = see(p), b = see(p2);
  vec2 d = b.xy - a.xy; float len = length(d); d = len > 1e-4 ? d / len : vec2(1.0, 0.0);
  float edge = 0.5 + 1.0 / uDpr; vS = side * edge;
  gl_Position = put((far ? b : a).xy + vec2(-d.y, d.x) * side * edge);
  float f = far ? facing(p2, n2) : facing(p, n), rim = pow(1.0 - min(1.0, abs(f)), 2.0);
  float light = f > 0.0 ? 0.13 + 0.62 * rim : 0.02 + 0.16 * rim;
  vec3 g = far ? r2 : r; float show = mix(uVis[int(g.x)], uVis[int(g.y)], g.z);
  float grow = smoothstep(0.0, 0.25, uBorn * 1.25 - (1.54 - (far ? p2.x : p.x)) / 3.1);
  vC = deep(mix(uCol[int(g.x)], uCol[int(g.y)], g.z)) * light * mix(0.3, 1.0, show) * mix(1.0, 0.5, uDim) * grow;
}`
const FOLD_F = `${FRAG}in vec3 vC; in float vS; uniform float uDpr2;
void main() { o = vec4(vC * clamp((0.5 - abs(vS)) * uDpr2 + 0.5, 0.0, 1.0), 0.0); }`

const SPARK_V = `${HEAD}
layout(location=0) in vec3 p; layout(location=1) in vec3 n; layout(location=2) in vec3 r;
uniform float uDim, uBorn, uZoom; out vec3 vC;
float rnd(float i) { return fract(sin(i * 12.9898) * 43758.5453); }
void main() {
  vec4 s = see(p); float f = facing(p, n), i = float(gl_VertexID), rim = 1.0 - min(1.0, abs(f)), show = mix(uVis[int(r.x)], uVis[int(r.y)], r.z);
  gl_Position = put(s.xy); gl_PointSize = (1.0 + 0.9 * rnd(i)) * s.w * uDpr * min(1.5, sqrt(uZoom));
  float light = (f > 0.0 ? 0.3 + 0.55 * rim : 0.05 + 0.2 * rim) * (0.25 + rnd(i + 0.5));
  vC = mix(deep(mix(uCol[int(r.x)], uCol[int(r.y)], r.z)), vec3(0.7), 0.18) * light * mix(0.25, 1.0, show) * mix(1.0, 0.4, uDim) * smoothstep(0.0, 0.2, uBorn * 1.2 - rnd(i + 0.25));
}`
const SPARK_F = `${FRAG}in vec3 vC; void main() { o = vec4(vC * (1.0 - smoothstep(0.25, 0.5, length(gl_PointCoord - 0.5))), 0.0); }`

const LINK_V = `${HEAD}
layout(location=0) in vec3 p0; layout(location=1) in vec3 p1; layout(location=2) in vec3 p2; layout(location=3) in vec3 p3; layout(location=4) in vec3 r;
uniform float uDim, uBorn, uOwn, uWave; out vec3 vC; out float vS, vW;
vec3 curve(float t) { float u = 1.0 - t; return u * u * u * p0 + 3.0 * u * u * t * p1 + 3.0 * u * t * t * p2 + t * t * t * p3; }
void main() {
  float t = float(gl_VertexID / 2) / float(${SEG}), side = (gl_VertexID & 1) == 0 ? -1.0 : 1.0;
  float show = uVis[int(r.x)] * uVis[int(r.y)];
  if (show < 0.01) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
  vec4 s = see(curve(t)), a = see(curve(t - 0.01)), b = see(curve(t + 0.01));
  vec2 d = b.xy - a.xy; float len = length(d); d = len > 1e-4 ? d / len : vec2(1.0, 0.0);
  float near = clamp((s.z + 1.3) / 2.6, 0.0, 1.0);
  vec3 c = mix(deep(uCol[int(r.x)]), deep(uCol[int(r.y)]), smoothstep(0.15, 0.85, t));
  if (uOwn > 0.0) {
    vW = 0.55; float front = uWave - t, run = exp(-front * front * 90.0);
    c = (mix(c, vec3(0.9), 0.12) * (0.62 + 0.38 * near) * smoothstep(-0.02, 0.04, front) + vec3(0.9, 0.86, 0.8) * run) * uOwn;
  } else {
    vW = 0.3;
    c *= r.z * mix(0.3, 1.0, near * near) * (0.55 + 0.45 * abs(2.0 * t - 1.0)) * mix(1.0, 0.22, uDim) * smoothstep(0.0, 0.35, uBorn * 1.5 - 0.45 - 0.7 * min(t, 1.0 - t));
  }
  vC = c * show; float edge = vW + 1.0 / uDpr; vS = side * edge;
  gl_Position = put(s.xy + vec2(-d.y, d.x) * side * edge);
}`
const LINK_F = `${FRAG}in vec3 vC; in float vS, vW; uniform float uDpr2;
void main() { o = vec4(vC * clamp((vW - abs(vS)) * uDpr2 + 0.5, 0.0, 1.0), 0.0); }`

const DOT_V = `${HEAD}
layout(location=0) in vec3 p; layout(location=1) in vec4 r; layout(location=2) in float lit;
uniform float uZoom, uBorn; out vec3 vC; out float vR, vH, vA, vSoft, vStar, vHalf;
void main() {
  vec4 s = see(p); float near = clamp((s.z + 1.25) / 2.5, 0.0, 1.0), pop = 1.0 - pow(1.0 - clamp(uBorn * 2.2 - 0.5 - 0.7 * r.w, 0.0, 1.0), 3.0);
  vR = max(0.01, r.y * s.w * sqrt(uZoom) * pop * mix(0.86, 1.0, lit)); vStar = r.z; vSoft = mix(0.6, 0.0, near);
  vC = uCol[int(r.x)]; vA = uVis[int(r.x)] * mix(0.36, 1.0, near) * mix(0.13, 1.0, lit) * min(1.0, pop * 2.0);
  vH = mix(0.3, 0.75, clamp((r.y - 1.6) / 5.0, 0.0, 1.0));
  vHalf = vR * (vStar > 0.0 ? 6.5 : 4.0) + 1.5;
  gl_Position = put(s.xy); gl_PointSize = vHalf * 2.0 * uDpr;
}`
const DOT_F = `${FRAG}in vec3 vC; in float vR, vH, vA, vSoft, vStar, vHalf; uniform float uDpr2;
void main() {
  vec2 q = (gl_PointCoord - 0.5) * 2.0 * vHalf; float d = length(q), aa = 0.5 / uDpr2 + vSoft;
  float core = 1.0 - smoothstep(vR - aa, vR + aa, d), x = max(0.0, d - vR) / vR, fade = 1.0 - smoothstep(vHalf * 0.55, vHalf, d);
  vec3 rich = vC * vC * (1.6 - 0.6 * vC);
  float ball = clamp(1.0 - length(q + vec2(0.28, 0.3) * vR) / (vR * 1.15), 0.0, 1.0); // lit from the upper left
  vec3 body = mix(vC * 0.72, vC * 1.25 + 0.75, ball * ball * (0.45 + vH));
  vec3 glow = rich * vH * (0.5 * exp(-x * 1.9) + 0.3 * exp(-x * 5.0)) * fade;
  if (vStar > 0.0) { // the busiest points shine like stars
    vec2 m = abs(q); float ray = exp(-m.y * m.y * 3.0) * exp(-m.x / (vR * 1.7)) + exp(-m.x * m.x * 3.0) * exp(-m.y / (vR * 1.7));
    glow += (rich + 0.25) * ray * 0.55 * fade;
  }
  o = vec4((body * core + glow * (1.0 - core)) * vA, core * vA);
}`

const FULL_V = `#version 300 es
out vec2 uv; void main() { vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); uv = p; gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0); }`
const BLUR_F = `${FRAG}in vec2 uv; uniform sampler2D uTex; uniform vec2 uStep;
void main() {
  vec3 c = texture(uTex, uv).rgb * 0.227;
  c += (texture(uTex, uv + uStep * 1.385).rgb + texture(uTex, uv - uStep * 1.385).rgb) * 0.316;
  c += (texture(uTex, uv + uStep * 3.231).rgb + texture(uTex, uv - uStep * 3.231).rgb) * 0.0703;
  o = vec4(c, 1.0);
}`
const LAST_F = `${FRAG}in vec2 uv; uniform sampler2D uTex, uSoft; uniform vec3 uGround, uWarm; uniform vec2 uView, uMid; uniform float uS;
void main() {
  vec2 q = (vec2(uv.x, 1.0 - uv.y) * uView - uMid) / uS;
  vec3 light = texture(uTex, uv).rgb + texture(uSoft, uv).rgb * 0.75;
  vec3 c = uGround + uWarm * 0.045 * exp(-dot(q, q) * 0.55);
  c = c + (1.0 - c) * (1.0 - exp(-light * 1.35));
  float grain = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))); // breaks the steps a dark gradient shows
  o = vec4(c + (grain - 0.5) / 255.0, 1.0);
}`

/** Null where the browser has no WebGL 2; the view then draws a plain map itself. */
export function picture(cv: HTMLCanvasElement) {
  const got = cv.getContext('webgl2', { alpha: false, antialias: false, depth: false, stencil: false })
  if (!got) return null
  const gl = got
  const wide = !!gl.getExtension('EXT_color_buffer_float') || !!gl.getExtension('EXT_color_buffer_half_float')

  const program = (v: string, f: string) => {
    const p = gl.createProgram()!
    for (const [kind, src] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]] as const) { const s = gl.createShader(kind)!; gl.shaderSource(s, src); gl.compileShader(s); gl.attachShader(p, s) }
    gl.linkProgram(p)
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error([gl.getProgramInfoLog(p), ...(gl.getAttachedShaders(p) ?? []).map((s) => gl.getShaderInfoLog(s))].join('\n'))
    const at = new Map<string, WebGLUniformLocation | null>()
    return { p, u: (n: string) => { if (!at.has(n)) at.set(n, gl.getUniformLocation(p, n)); return at.get(n)! } }
  }
  const P = { skin: program(SKIN_V, SKIN_F), fold: program(FOLD_V, FOLD_F), spark: program(SPARK_V, SPARK_F), link: program(LINK_V, LINK_F), dot: program(DOT_V, DOT_F), blur: program(FULL_V, BLUR_F), last: program(FULL_V, LAST_F) }

  /** One buffer of floats and how its columns feed the shader; `each` 1 reads a row for a whole shape, 0 for one corner. */
  const table = (cols: number[], each: 0 | 1) => {
    const vao = gl.createVertexArray()!, buf = gl.createBuffer()!, row = cols.reduce((s, c) => s + c, 0) * 4
    gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, buf)
    let off = 0
    cols.forEach((c, i) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, c, gl.FLOAT, false, row, off); gl.vertexAttribDivisor(i, each); off += c * 4 })
    const t = { vao, n: 0, fill(d: number[]) { gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(d), gl.STATIC_DRAW); t.n = d.length * 4 / row } }
    return t
  }
  const skinT = table([3, 3, 3], 0), foldT = table([3, 3, 3, 3, 3, 3], 1), sparkT = table([3, 3, 3], 0)
  const linkT = table([3, 3, 3, 3, 3], 1), ownT = table([3, 3, 3, 3, 3], 1), dotT = table([3, 4], 0)
  const litB = gl.createBuffer()!, orderB = gl.createBuffer()!, bare = gl.createVertexArray()!
  gl.bindVertexArray(dotT.vao)
  gl.bindBuffer(gl.ARRAY_BUFFER, litB); gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 1, gl.FLOAT, false, 0, 0)
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, orderB)
  gl.bindVertexArray(null)

  // the picture's three stages: full size, then two quarter-size copies for the glow
  const stages = [0, 1, 2].map(() => ({ tex: gl.createTexture()!, fbo: gl.createFramebuffer()!, w: 0, h: 0 }))
  const fit = (w: number, h: number) => {
    if (stages[0].w === w && stages[0].h === h) return
    cv.width = w; cv.height = h
    stages.forEach((s, i) => {
      s.w = i ? Math.max(1, w >> 2) : w; s.h = i ? Math.max(1, h >> 2) : h
      gl.bindTexture(gl.TEXTURE_2D, s.tex)
      if (wide) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, s.w, s.h, 0, gl.RGBA, gl.HALF_FLOAT, null)
      else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, s.w, s.h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null)
      for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v)
      gl.bindFramebuffer(gl.FRAMEBUFFER, s.fbo); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, s.tex, 0)
    })
  }

  let g: Graph | null = null
  const colour = new Float32Array(REGIONS * 3)
  let ground: RGB = [0, 0, 0], warm: RGB = [0, 0, 0]
  const row = (i: number, j: number, seed: number, weight: number) => {
    const { pos, region, key } = g!, [a, b] = tract(pos[i], pos[j], key[region[i]], key[region[j]], seed)
    return [...pos[i], ...a, ...b, ...pos[j], region[i], region[j], weight]
  }

  return {
    /** The glass: `slot` turns a region's key into its place in the colour list. */
    glass(slot: (key: string) => number) {
      const lines = folds(), flat = (s: Skin) => [...s.p, ...s.n, slot(s.a), slot(s.b), s.mix]
      skinT.fill(membrane().flatMap(flat)); foldT.fill(lines.flatMap(([a, b]) => [...flat(a), ...flat(b)])); sparkT.fill(dust(SPARKS, lines).flatMap(flat))
    },
    inks(regions: RGB[], back: RGB, light: RGB) { colour.fill(0.6); regions.slice(0, REGIONS).forEach((c, i) => colour.set(c, i * 3)); ground = back; warm = light },
    graph(next: Graph) {
      g = next
      const most = Math.max(1, ...next.links)
      dotT.fill(next.pos.flatMap((p, i) => [...p, next.region[i], next.size[i], next.star[i] ? 1 : 0, 1 - Math.sqrt(next.links[i] / most)]))
      // a point with hundreds of links would burn a white hole, so its fibres are each fainter
      linkT.fill(next.edges.flatMap(([i, j], k) => row(i, j, k % 97, 0.24 / Math.pow(Math.max(next.links[i], next.links[j], 1), 0.22))))
    },
    /** The links of the point in focus, each running outward from it. */
    own(i: number, near: number[]) { if (g) ownT.fill(near.flatMap((j, k) => row(i, j, k % 97, 1))) },
    draw(s: Look) {
      if (!g || gl.isContextLost()) return
      fit(Math.round(s.w * s.dpr), Math.round(s.h * s.dpr))
      const use = (p: typeof P.skin) => {
        gl.useProgram(p.p)
        gl.uniform2f(p.u('uView'), s.w, s.h); gl.uniform3f(p.u('uAt'), s.cx, s.cy, s.S)
        gl.uniform4f(p.u('uRot'), Math.sin(s.yaw), Math.cos(s.yaw), Math.sin(s.pitch), Math.cos(s.pitch))
        gl.uniform1f(p.u('uDpr'), s.dpr); gl.uniform1f(p.u('uDpr2'), s.dpr); gl.uniform1f(p.u('uZoom'), s.zoom)
        gl.uniform3fv(p.u('uCol'), colour); gl.uniform1fv(p.u('uVis'), s.vis)
        gl.uniform1f(p.u('uDim'), s.dim); gl.uniform1f(p.u('uBorn'), s.born)
      }
      const full = stages[0]
      gl.bindFramebuffer(gl.FRAMEBUFFER, full.fbo); gl.viewport(0, 0, full.w, full.h)
      gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT)
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE)
      use(P.skin); gl.bindVertexArray(skinT.vao); gl.drawArrays(gl.TRIANGLES, 0, skinT.n)
      use(P.fold); gl.bindVertexArray(foldT.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, foldT.n)
      use(P.spark); gl.bindVertexArray(sparkT.vao); gl.drawArrays(gl.POINTS, 0, sparkT.n)
      use(P.link); gl.uniform1f(P.link.u('uOwn'), 0); gl.bindVertexArray(linkT.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, SEG * 2 + 2, linkT.n)
      if (s.own > 0.005 && ownT.n) {
        gl.uniform1f(P.link.u('uOwn'), s.own); gl.uniform1f(P.link.u('uWave'), s.wave)
        gl.bindVertexArray(ownT.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, SEG * 2 + 2, ownT.n)
      }
      gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA)
      use(P.dot); gl.bindVertexArray(dotT.vao)
      gl.bindBuffer(gl.ARRAY_BUFFER, litB); gl.bufferData(gl.ARRAY_BUFFER, s.lit, gl.DYNAMIC_DRAW)
      gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, s.order.subarray(0, s.count), gl.DYNAMIC_DRAW)
      gl.drawElements(gl.POINTS, s.count, gl.UNSIGNED_SHORT, 0)

      gl.disable(gl.BLEND); gl.bindVertexArray(bare); gl.activeTexture(gl.TEXTURE0)
      gl.useProgram(P.blur.p); gl.uniform1i(P.blur.u('uTex'), 0)
      const pass = (from: number, to: number, x: number, y: number) => {
        gl.bindFramebuffer(gl.FRAMEBUFFER, stages[to].fbo); gl.viewport(0, 0, stages[to].w, stages[to].h)
        gl.bindTexture(gl.TEXTURE_2D, stages[from].tex); gl.uniform2f(P.blur.u('uStep'), x / stages[1].w, y / stages[1].h); gl.drawArrays(gl.TRIANGLES, 0, 3)
      }
      pass(0, 1, 1, 0); pass(1, 2, 0, 1); pass(2, 1, 2.2, 0); pass(1, 2, 0, 2.2)
      gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, cv.width, cv.height)
      gl.useProgram(P.last.p)
      gl.uniform1i(P.last.u('uTex'), 0); gl.uniform1i(P.last.u('uSoft'), 1)
      gl.uniform3fv(P.last.u('uGround'), ground); gl.uniform3fv(P.last.u('uWarm'), warm)
      gl.uniform2f(P.last.u('uView'), s.w, s.h); gl.uniform2f(P.last.u('uMid'), s.cx, s.cy); gl.uniform1f(P.last.u('uS'), s.S)
      gl.bindTexture(gl.TEXTURE_2D, full.tex); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, stages[2].tex)
      gl.drawArrays(gl.TRIANGLES, 0, 3)
      gl.bindTexture(gl.TEXTURE_2D, null); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, null)
    },
    /** Gives the memory back at once instead of when the browser gets to it. */
    end() { gl.getExtension('WEBGL_lose_context')?.loseContext() },
  }
}
