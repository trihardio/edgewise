// Web Mercator, as slippy map tiles use it: longitude and latitude to 0..1 of the world square (y grows southward).
// No imports: the Node test runner loads this file as it is (tests/world.test.ts).
export const MAX_LAT = 85.0511 // where the square ends
export const mercX = (lon: number) => (lon + 180) / 360
export function mercY(lat: number): number {
  const s = Math.sin((Math.max(-MAX_LAT, Math.min(MAX_LAT, lat)) * Math.PI) / 180)
  return 0.5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI)
}
export const unmercX = (x: number) => x * 360 - 180
export const unmercY = (y: number) => (Math.atan(Math.sinh(Math.PI * (1 - 2 * y))) * 180) / Math.PI

/** The tiles that cover a view: whole zoom level `z`, columns wrapped around the date line, rows kept on the square. */
export function tilesIn(x0: number, y0: number, x1: number, y1: number, z: number): { z: number; x: number; y: number; col: number }[] {
  const n = 2 ** z, out: { z: number; x: number; y: number; col: number }[] = []
  for (let col = Math.floor(x0 * n); col <= Math.floor(x1 * n); col++) {
    for (let y = Math.max(0, Math.floor(y0 * n)); y <= Math.min(n - 1, Math.floor(y1 * n)); y++) out.push({ z, x: ((col % n) + n) % n, y, col })
  }
  return out
}
