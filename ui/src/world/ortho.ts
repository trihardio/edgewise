// The World screen's globe: an orthographic projection (the earth as seen from far away), centred on a longitude and
// latitude. Screen units are the globe's radius: (0, 0) is the centre, y grows upward, the rim is at distance 1.
// No imports: the Node test runner loads this file as it is (tests/world.test.ts).
const RAD = Math.PI / 180

export interface View { lon: number; lat: number } // the point at the centre of the disc, in degrees

/** A place on the disc, and whether it faces the viewer. A place on the far side is pushed out to the rim, so an
 *  outline that runs round the back closes along the edge instead of cutting across the front. */
export function project(v: View, lon: number, lat: number): [number, number, boolean] {
  const p = lat * RAD, d = (lon - v.lon) * RAD, p0 = v.lat * RAD
  const x = Math.cos(p) * Math.sin(d)
  const y = Math.cos(p0) * Math.sin(p) - Math.sin(p0) * Math.cos(p) * Math.cos(d)
  if (Math.sin(p0) * Math.sin(p) + Math.cos(p0) * Math.cos(p) * Math.cos(d) >= 0) return [x, y, true]
  const k = Math.hypot(x, y) || 1
  return [x / k, y / k, false]
}

/** The place under a point of the disc, or null off the disc. Longitude in -180..180. */
export function unproject(v: View, x: number, y: number): [number, number] | null {
  const r2 = x * x + y * y
  if (r2 > 1) return null
  const cc = Math.sqrt(1 - r2), s0 = Math.sin(v.lat * RAD), c0 = Math.cos(v.lat * RAD)
  const lat = Math.asin(Math.max(-1, Math.min(1, cc * s0 + y * c0))) / RAD
  const lon = v.lon + Math.atan2(x, cc * c0 - y * s0) / RAD
  return [((((lon + 180) % 360) + 360) % 360) - 180, lat]
}
