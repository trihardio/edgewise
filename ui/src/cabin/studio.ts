// Draws the low-polygon people and their cabin small, on one shared WebGL canvas, and hands the pixels to whoever asked: the
// Desk's room, the bot in a live panel, a face beside a name. Paint is made in the shader, about 19 texels to a unit, with
// dark lines in the edges; a second pass puts one dark pixel around each figure. Nothing is smoothed.
import { CAST, person } from './cast'
import { cross, Kit, len, mul, STRIDE, sub, T, Y, type Mat } from './mesh'
import { joints, pose, TOOLS, type Move } from './moves'

const VS = `#version 300 es
in vec3 p,n,l,c,k; in vec2 uv,dim; in float bone; uniform mat4 vp,B[16]; out vec3 N,L,Cc,P; out vec2 U,Dm; flat out vec3 Kk;
void main(){ mat4 m=B[int(bone+.5)]; N=mat3(m)*n; L=l; Cc=c; U=uv; Dm=dim; Kk=k; vec4 w=m*vec4(p,1); P=w.xyz; gl_Position=vp*w; }`
const FS = `#version 300 es
precision highp float; precision highp int; in vec3 N,L,Cc,P; in vec2 U,Dm; flat in vec3 Kk; uniform sampler2D paint; uniform vec3 eye; uniform float who,time,glow; uniform bool room; uniform vec4 bars[26];
layout(location=0) out vec4 o; layout(location=1) out vec4 id;
float h(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float st(float v,float n){ return floor(v*n+.5)/n; }
vec3 lamp(vec3 at,vec3 col,vec3 n,float reach){ vec3 d=at-P; float r=length(d); return col*st(max(dot(n,d/r)*.75+.25,0.)/(1.+r*r*reach),7.); }
void main(){
  int k=int(Kk.x+.5); const float TX=19.; vec2 t=floor(U*TX),T=t+Kk.z*7.13,m=floor(Dm*TX); vec3 c=Cc,n=normalize(N),lit;
  id=vec4((mod(Kk.y,199.)+1.)/255.,who/255.,floor(gl_FragCoord.z*255.)/255.,fract(gl_FragCoord.z*255.)); 
  if(k==11){ // fire: tongues of paint climbing out of the logs
    vec2 q=vec2(U.x/Dm.x*2.-1.,U.y/Dm.y),e=floor(q*vec2(8.,13.))/vec2(8.,13.); float w=h(vec2(floor(e.x*8.)+Kk.z,floor(time*8.-e.y*6.)))*.62+.38*h(vec2(floor(e.x*4.),floor(time*5.-e.y*4.)+Kk.z)),v=(1.-abs(e.x)*1.05)*1.15-e.y*1.05+.42*(w-.5);
    if(v<.16) discard; o=vec4(v>.72?vec3(1.,.96,.66):v>.48?vec3(1.,.74,.22):v>.30?vec3(.98,.45,.12):vec3(.78,.20,.10),1); return; }
  if(k==9){ // a night with snow in it
    vec2 g=floor(U*21.); float d=0.; for(int i=0;i<3;i++){ float f=float(i); vec2 s=g+vec2(floor(sin(time*.5+f+g.y*.08)*2.),floor(time*(4.+f*3.))); d=max(d,step(.968,h(s+f*31.))*(1.-.22*f)); }
    float hill=5.+3.*sin(g.x*.21+Kk.z)+1.5*sin(g.x*.53); vec3 s=mix(vec3(.17,.27,.45),vec3(.06,.09,.20),st(U.y/Dm.y,6.)); if(g.y<hill) s=vec3(.50,.62,.80)*(.55+.12*step(.5,h(g))); if(g.y>=hill&&g.y<hill+6.&&mod(g.x+floor(Kk.z),7.)<3.-abs(g.y-hill)*.4) s=vec3(.05,.12,.14);
    o=vec4(mix(s,vec3(.92,.96,1.),d),1); return; }
  if(k==10){ // the chart of what the questions are about: real bars, newest at the right
    vec2 q=vec2(U.x/Dm.x,U.y/Dm.y),g=floor(q*vec2(104.,44.)); int i=int(g.x/4.); float x=mod(g.x,4.),y=g.y/44.; vec3 s=vec3(.035,.045,.05)+.02*step(.5,mod(g.y,2.)); if(mod(g.y,11.)<1.) s+=.05;
    vec4 b=bars[min(i,25)]; if(b.y>0.){ bool up=b.w>=b.x; vec3 q2=up?vec3(.27,.81,.61):vec3(1.,.30,.30); float lo=min(b.x,b.w)-.012,hi=max(b.x,b.w)+.012; if((x>.5&&x<3.5&&y>=lo&&y<=hi)||(x>1.5&&x<2.5&&y>=b.z-.01&&y<=b.y+.01)) s=q2; }
    o=vec4(s*1.05,1); return; }
  float g=h(T),streak=h(vec2(T.x,floor(t.y/3.)+Kk.z)),big=h(floor(T/3.)+3.7),amt=k==3||k==6?.45:k==7?1.15:k==2?1.2:k==4?1.25:k==8?1.3:1.;
  if(k==4&&Dm.x>Dm.y) streak=h(vec2(floor(t.x/5.)+Kk.z,T.y));
  c*=1.+amt*(.13*(g-.5)+.24*(streak-.5)*(k==7||k==4||k==2?1.35:.6)+.16*(big-.5));
  vec2 e=min(t,m-t); float edge=min(e.x,e.y);
  if(k!=5&&edge<1.&&min(m.x,m.y)>2.){ if(h(T*1.7+2.)>.22) c*=k==6||k==3?.90:.66; else if(k==2) c*=1.35; }
  if((k==1||k==2||k==7||k==8)&&t.y>=m.y-1.5&&min(m.x,m.y)>3.&&h(T+9.)>.35) c*=1.32;
  if(k==6&&L.z>.12){ vec4 f=texture(paint,vec2(L.x/.77+.5,1.-L.y/.84)); c=mix(c,f.rgb,f.a); if(L.y<.30&&L.y>.12&&abs(abs(L.x)-.23)<.075) c*=mix(vec3(1),vec3(1.05,.90,.87),1.-f.a); }
  vec3 key=normalize(vec3(-.55,.75,.75)),rim=normalize(vec3(.95,.25,-.45)); float d=max(dot(n,key),0.);
  if(room){ // firelight from the hearth, two lanterns, a little moon through the windows
    lit=vec3(.30,.27,.34)*(.72+.28*n.y)+vec3(.54,.50,.47)*st(max(dot(n,normalize(vec3(-.25,.55,.8))),0.),6.);
    lit+=lamp(vec3(0.,.95,.10),vec3(2.0,.92,.34)*glow,n,.11)+lamp(vec3(-5.6,3.3,.7),vec3(1.05,.78,.44),n,.13)+lamp(vec3(5.6,3.3,.7),vec3(1.05,.78,.44),n,.13); lit*=c; lit+=c*vec3(.10,.22,.42)*st(max(dot(n,normalize(vec3(-.5,.6,-.6))),0.),4.);
  } else { float q=st(.42+.80*d,7.)*mix(.80,1.05,smoothstep(0.,1.1,P.y)); lit=c*q*mix(vec3(.80,.82,1.08),vec3(1.10,1.02,.90),smoothstep(.5,1.,q)); float r=max(dot(n,rim),0.); lit+=vec3(.16,.50,.52)*step(.45,r)*r*(.35+c); }
  if(k==2){ float s=pow(max(dot(reflect(-key,n),normalize(eye-P)),0.),9.); lit+=step(.35,s)*vec3(.35,.32,.26)*(room?.7:1.); }
  if(k==5) lit=Cc*(1.02+.22*(g-.5)+.18*step(.5,big));
  o=vec4(floor(clamp(lit,0.,1.)*22.+.5)/22.,1);
}`
const QUAD = `#version 300 es
in vec2 a; void main(){ gl_Position=vec4(a,0,1); }`
const EDGE = `#version 300 es
precision highp float; uniform sampler2D col,ids; uniform ivec2 size; uniform vec2 pick; out vec4 o; ivec2 S[4]=ivec2[4](ivec2(1,0),ivec2(-1,0),ivec2(0,1),ivec2(0,-1));
float z(vec4 v){ return v.b+v.a/255.; }
void main(){ ivec2 p=ivec2(gl_FragCoord.xy); vec4 c=texelFetch(col,p,0),i=texelFetch(ids,p,0); float dark=1.,ring=0.; bool rim=false;
  for(int j=0;j<4;j++){ ivec2 q=p+S[j]; if(q.x<0||q.y<0||q.x>=size.x||q.y>=size.y) continue; vec4 a=texelFetch(col,q,0),b=texelFetch(ids,q,0);
    if(c.a<.5){ if(a.a>.5) rim=true; continue; } bool other=abs(b.r-i.r)>.001||abs(b.g-i.g)>.001; if(a.a>.5&&other&&z(i)-z(b)>.0004){ dark=min(dark,abs(b.g-i.g)>.001?.22:.45); for(int r=0;r<2;r++) if(pick[r]>0.&&abs(b.g*255.-pick[r])<.5&&abs(i.g*255.-pick[r])>.5) ring=max(ring,2.-float(r)); } }
  if(c.a<.5){ o=rim?vec4(.07,.05,.06,1):vec4(0); return; } o=ring>1.5?vec4(1.,.36,.42,1):ring>0.?vec4(.96,.94,.94,1):vec4(c.rgb*dark,1); }`

export interface Guest { id: string; move: Move; at: Mat; phase?: number; shut?: boolean }
export interface View { eye: number[]; aim: number[]; half: number } // half: half the width of what is seen at `aim`
type Mesh = { buffer: WebGLVertexArrayObject; count: number }
const bones = (list: Mat[]) => new Float32Array(Array.from({ length: 16 }, (_, i) => list[i] ?? list[0]).flat())

function open() {
  const canvas = document.createElement('canvas'), gl = canvas.getContext('webgl2', { antialias: false, premultipliedAlpha: true, preserveDrawingBuffer: true })
  if (!gl) return null
  const program = (vs: string, fs: string) => {
    const p = gl.createProgram()!
    for (const [type, src] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]] as const) { const s = gl.createShader(type)!; gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s) ?? 'shader'); gl.attachShader(p, s) }
    gl.linkProgram(p)
    const seen = new Map<string, WebGLUniformLocation | null>()
    return { p, u: (n: string) => { if (!seen.has(n)) seen.set(n, gl.getUniformLocation(p, n)); return seen.get(n)! } }
  }
  const main = program(VS, FS), edge = program(QUAD, EDGE)
  const texture = () => { const t = gl.createTexture()!; gl.bindTexture(gl.TEXTURE_2D, t); for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b); return t }
  const color = texture(), ids = texture(), depth = gl.createRenderbuffer()!, frame = gl.createFramebuffer()!
  const quad = gl.createVertexArray()!; gl.bindVertexArray(quad); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW)
  const a = gl.getAttribLocation(edge.p, 'a'); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0)
  const mesh = (build: (k: Kit) => void): Mesh => {
    const k = new Kit(); build(k)
    const buffer = gl.createVertexArray()!; gl.bindVertexArray(buffer); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(k.v), gl.STATIC_DRAW)
    let off = 0; for (const [n, s] of [['p', 3], ['n', 3], ['uv', 2], ['dim', 2], ['l', 3], ['c', 3], ['k', 3], ['bone', 1]] as const) { const at = gl.getAttribLocation(main.p, n); if (at >= 0) { gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, s, gl.FLOAT, false, STRIDE * 4, off * 4) } off += s }
    return { buffer, count: k.v.length / STRIDE }
  }
  const kept = new Map<string, Mesh>(), faces = new Map<string, WebGLTexture>()
  const keep = (key: string, build: (k: Kit) => void) => { let m = kept.get(key); if (!m) kept.set(key, (m = mesh(build))); return m }
  const face = (id: string, shut: boolean) => {
    const key = id + shut; let t = faces.get(key); if (t) return t
    const c = document.createElement('canvas'), g = c.getContext('2d')!; c.width = c.height = 16
    CAST[id].face((x, y, w, h, col) => { g.fillStyle = col; g.fillRect(x, y, w, h) }, shut)
    t = texture(); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c); faces.set(key, t); return t
  }
  let W = 0, H = 0
  const size = (w: number, h: number) => {
    if (w === W && h === H) return
    W = canvas.width = w; H = canvas.height = h
    for (const t of [color, ids]) { gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null) }
    gl.bindRenderbuffer(gl.RENDERBUFFER, depth); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, w, h)
    gl.bindFramebuffer(gl.FRAMEBUFFER, frame); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, color, 0); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT1, gl.TEXTURE_2D, ids, 0); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, depth); gl.drawBuffers([gl.COLOR_ATTACHMENT0, gl.COLOR_ATTACHMENT1])
  }
  /** One picture into `to`, whose size it takes. `room` builds the place they are in; `pick` gets the red outline, `over` a white one. */
  return (to: HTMLCanvasElement, view: View, guests: Guest[], t: number, room?: { key: string; build: (k: Kit) => void; bars: Float32Array }, pick = -1, over = -1) => {
    size(to.width, to.height)
    gl.bindFramebuffer(gl.FRAMEBUFFER, frame); gl.viewport(0, 0, W, H); gl.enable(gl.DEPTH_TEST); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT)
    gl.useProgram(main.p); gl.uniformMatrix4fv(main.u('vp'), false, sight(view, W / H)); gl.uniform3fv(main.u('eye'), view.eye); gl.uniform1f(main.u('time'), t); gl.uniform1i(main.u('room'), room ? 1 : 0)
    gl.uniform1f(main.u('glow'), 0.88 + 0.16 * Math.abs(Math.sin(Math.floor(t * 8) * 12.9898) * 0.7 + Math.sin(Math.floor(t * 8) * 4.1) * 0.3)); gl.activeTexture(gl.TEXTURE0); gl.uniform1i(main.u('paint'), 0)
    const draw = (m: Mesh, b: Mat[]) => { gl.uniformMatrix4fv(main.u('B'), false, bones(b)); gl.bindVertexArray(m.buffer); gl.drawArrays(gl.TRIANGLES, 0, m.count) }
    gl.bindTexture(gl.TEXTURE_2D, face('_generic', false)) // never the picture being drawn to
    if (room) { gl.uniform4fv(main.u('bars'), room.bars); gl.uniform1f(main.u('who'), 0); draw(keep(room.key, room.build), [T(0, 0, 0)]) }
    guests.forEach((g, i) => {
      const o = CAST[g.id] ?? CAST._generic, id = CAST[g.id] ? g.id : '_generic', p = pose(g.move, t, g.phase), b = joints(p, g.at, o.wide)
      gl.bindTexture(gl.TEXTURE_2D, face(id, !!g.shut)); gl.uniform1f(main.u('who'), i + 1); draw(keep(id, (k) => person(k, o)), b)
      if (p.tool) TOOLS[p.tool].forEach((build, j) => draw(keep(`${p.tool}${j}`, (k) => { k.bone = 0; build(k) }), [b[12 + j]]))
    })
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.disable(gl.DEPTH_TEST); gl.useProgram(edge.p); gl.uniform1i(edge.u('col'), 0); gl.uniform1i(edge.u('ids'), 1); gl.uniform2i(edge.u('size'), W, H); gl.uniform2f(edge.u('pick'), pick + 1, over + 1)
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, ids); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, color); gl.clear(gl.COLOR_BUFFER_BIT); gl.bindVertexArray(quad); gl.drawArrays(gl.TRIANGLES, 0, 3)
    const g = to.getContext('2d')!; g.clearRect(0, 0, W, H); g.drawImage(canvas, 0, 0)
  }
}
/** World to screen. The room's buttons use it too, so they stand where the people do. */
export function sight({ eye, aim, half }: View, aspect: number): Mat {
  const far = len(sub(eye, aim)), z = sub(eye, aim).map((v) => v / far), l = Math.hypot(z[0], z[2]) || 1, x = [z[2] / l, 0, -z[0] / l], y = cross(z, x), s = far / half, n = Math.max(0.5, far - 12), F = far + 14
  return mul([s, 0, 0, 0, 0, s * aspect, 0, 0, 0, 0, -(F + n) / (F - n), -1, 0, 0, (-2 * F * n) / (F - n), 0], mul([x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, 0, 0, 0, 1], T(-eye[0], -eye[1], -eye[2])))
}

const safely = () => { try { return open() } catch (e) { console.warn('The Desk is drawn without its people:', e); return null } }
let shared: ReturnType<typeof open> | undefined
/** The one studio; null where the computer has no WebGL 2. */
export const studio = () => (shared === undefined ? (shared = safely()) : shared)

export const FACE_VIEW: View = { eye: [0, 2.05, 6], aim: [0, 2.0, 0], half: 0.72 }, BODY_VIEW: View = { eye: [0, 1.75, 9], aim: [0, 1.42, 0], half: 1.5 }
const pictures = new Map<string, string>()
/** A still as a data URL: the face beside a name, a person on the workflow map. */
export function still(id: string, what: 'face' | 'body'): string {
  const key = id + what; let url = pictures.get(key)
  if (url === undefined) { const c = document.createElement('canvas'); c.width = c.height = what === 'face' ? 44 : 128; const s = studio(); s?.(c, what === 'face' ? FACE_VIEW : BODY_VIEW, [{ id, move: 'hold', at: Y(what === 'face' ? 0.22 : 0.35) }], 0); url = s ? c.toDataURL() : ''; pictures.set(key, url) }
  return url
}
