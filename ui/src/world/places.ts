// Where Lemma's five markets sit on a map: the hub and the World screen both draw them.
import type { Market } from '../api'

export const ALL: Market[] = ['idx', 'us', 'crypto', 'forex', 'commodity']
/** Where each market is drawn. Crypto trades everywhere, so it hangs in orbit off Australia. */
export const PLACE: Record<Market, { lon: number; lat: number; up: number; name: string; session: string; left?: boolean }> = {
  idx: { lon: 106.85, lat: -6.2, up: 0, name: 'IDX, Jakarta', session: 'IDX' },
  us: { lon: -74, lat: 40.7, up: 0, name: 'NYSE, New York', session: 'NYSE' },
  commodity: { lon: -87.6, lat: 41.9, up: 0, name: 'CME, Chicago', session: 'CME', left: true },
  forex: { lon: -0.1, lat: 51.5, up: 0, name: 'FX, London', session: 'FX' },
  crypto: { lon: 158, lat: -30, up: 0.17, name: 'Crypto, all day', session: 'Crypto' },
}
