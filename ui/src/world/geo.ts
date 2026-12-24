// The world's outline for the hub and the World map: Natural Earth 1:110m countries (public domain), packed from
// world-atlas 2.0.2 into rings of [lon, lat, lon, lat, …] with a centre per country. Fetched once as a static file.
import url from './world-110m.json?url'

export interface Country { id: string; name: string; iso3?: string; c: [number, number]; rings: number[][] }
export interface World { source: string; countries: Country[] }

let pending: Promise<World> | null = null
export const loadWorld = (): Promise<World> =>
  (pending ??= fetch(url, { signal: AbortSignal.timeout(60_000) }).then((r) => {
    if (!r.ok) throw new Error(`The world outline did not load (HTTP ${r.status})`)
    return r.json() as Promise<World>
  }).catch((e) => { pending = null; throw e }))

/** Is there land at this point? The outline painted once on a 1-degree raster. */
export function landMask(w: World): (lon: number, lat: number) => boolean {
  const cv = document.createElement('canvas')
  cv.width = 360; cv.height = 180
  const g = cv.getContext('2d', { willReadFrequently: true })!
  for (const c of w.countries) for (const r of c.rings) {
    for (const shift of [-360, 0, 360]) { // an outline that crosses the date line is painted whole on both sides of it
      g.beginPath()
      let px = 0
      for (let i = 0; i < r.length; i += 2) {
        let lon = r[i]
        if (i) lon += 360 * Math.round((px - lon) / 360)
        px = lon
        if (i) g.lineTo(lon + 180 + shift, 90 - r[i + 1]); else g.moveTo(lon + 180 + shift, 90 - r[i + 1])
      }
      g.closePath(); g.fill()
    }
  }
  const px = g.getImageData(0, 0, 360, 180).data
  return (lon, lat) => px[(Math.min(179, Math.max(0, Math.floor(90 - lat))) * 360 + Math.min(359, Math.max(0, Math.floor(lon + 180)))) * 4 + 3] > 127
}

/** A CSS colour token as r, g, b (the canvas maps mix their own alphas). */
export function inkOf(el: Element, token: string): [number, number, number] {
  const h = getComputedStyle(el).getPropertyValue(token).trim().replace('#', '')
  return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16) || 0) as [number, number, number]
}
export const rgba = (c: [number, number, number], a: number) => `rgba(${c[0]},${c[1]},${c[2]},${Math.max(0, Math.min(1, a)).toFixed(3)})`
