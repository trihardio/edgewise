// Warped bands of ink, with a separate layer of fine paper grain.
const INKS = [
  [40, 44, 75],    // indigo
  [70, 50, 109],   // violet
  [116, 49, 95],   // wine
  [139, 67, 47],   // rust
  [72, 64, 40],    // ochre
  [44, 53, 43],    // olive
  [40, 44, 75],
]

export function marbling(u: number, v: number) {
  const x = u * 8.2
  const y = v * 6.4
  const bend = Math.sin(y * 0.88 - x * 0.37) + 0.46 * Math.sin(y * 1.8 + x * 0.92)
  return 0.49
    + 0.27 * Math.sin(x * 0.8 + y * 0.66 + 1.9 * bend)
    + 0.16 * Math.cos(y * 1.12 - x * 0.62 + Math.sin(x * 1.38 + y * 0.7))
    + 0.07 * Math.sin(x * 1.9 + y * 1.43)
}

export function inkAt(value: number, shade = 1) {
  const index = Math.max(0, Math.min(INKS.length - 1.001, value * (INKS.length - 1)))
  const base = Math.floor(index)
  const fraction = index - base
  const mix = fraction * fraction * (3 - 2 * fraction)
  return INKS[base].map((channel, i) => (channel + mix * (INKS[base + 1][i] - channel)) * shade)
}

export function paintMarbling(canvas: HTMLCanvasElement, width: number, height: number, dpr: number) {
  canvas.width = Math.round(width * dpr)
  canvas.height = Math.round(height * dpr)
  const ctx = canvas.getContext('2d')
  if (!ctx) return

  const plate = document.createElement('canvas')
  plate.width = Math.ceil(width / 4)
  plate.height = Math.ceil(height / 4)
  const paint = plate.getContext('2d')
  if (!paint) return
  const colors = paint.createImageData(plate.width, plate.height)
  for (let y = 0; y < plate.height; y++) {
    const v = y / plate.height
    for (let x = 0; x < plate.width; x++) {
      const u = x / plate.width
      const vignette = 1 - 0.38 * ((2 * u - 1) ** 2 + (1.6 * v - 0.48) ** 2) / 2
      colors.data.set([...inkAt(marbling(u, v), vignette), 255], (y * plate.width + x) * 4)
    }
  }
  paint.putImageData(colors, 0, 0)
  ctx.drawImage(plate, 0, 0, canvas.width, canvas.height)
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)

  const grain = document.createElement('canvas')
  grain.width = grain.height = 256
  const pixels = grain.getContext('2d')
  if (!pixels) return
  const dust = pixels.createImageData(grain.width, grain.height)
  let seed = 31
  for (let i = 0; i < dust.data.length; i += 4) {
    seed = Math.imul(seed, 1664525) + 1013904223 | 0
    const speck = (seed >>> 16) / 65535
    const light = speck > 0.5 ? 255 : 0
    dust.data.set([light, light, light, 49 * Math.abs(speck * 2 - 1) ** 2], i)
  }
  pixels.putImageData(dust, 0, 0)
  const pattern = ctx.createPattern(grain, 'repeat')
  if (pattern) {
    ctx.fillStyle = pattern
    ctx.fillRect(0, 0, width, height)
  }
}
