// Which exchanges list a coin: Binance's and Bybit's logos beside its name, both when it trades on both.
// Binance: simple-icons. Bybit: web3icons (cropped to the wordmark, white parts in the text colour). Both are trademarks
// of their owners, shown only to name the exchange.
import type { Venue } from '../api'
import './venue-logos.css'

const NAME: Record<Venue, string> = { binance: 'Binance', bybit: 'Bybit' }

const BINANCE = 'M16.624 13.9202l2.7175 2.7154-7.353 7.353-7.353-7.352 2.7175-2.7164 4.6355 4.6595 4.6356-4.6595zm4.6366-4.6366L24 12l-2.7154 2.7164L18.5682 12l2.6924-2.7164zm-9.272.001l2.7163 2.6914-2.7164 2.7174v-.001L9.2721 12l2.7164-2.7154zm-9.2722-.001L5.4088 12l-2.6914 2.6924L0 12l2.7164-2.7164zM11.9885.0115l7.353 7.329-2.7174 2.7154-4.6356-4.6356-4.6355 4.6595-2.7174-2.7154 7.353-7.353z'
const BYBIT = [
  'M4.99306 14.9996H3V10.3743H4.91334C5.84343 10.3743 6.38422 10.8806 6.38422 11.6738C6.38422 12.1867 6.0361 12.5189 5.7956 12.6291C6.0826 12.7594 6.45065 13.0517 6.45065 13.6682C6.45065 14.5319 5.84211 14.9996 4.99306 14.9996ZM4.83893 11.1795H3.92877V12.2451H4.83893C5.23356 12.2451 5.45412 12.0312 5.45412 11.7123C5.45412 11.3948 5.23356 11.1795 4.83893 11.1795ZM4.89872 13.057H3.92877V14.1944H4.89872C5.31992 14.1944 5.52056 13.9353 5.52056 13.623C5.52056 13.3108 5.31992 13.0583 4.89872 13.0583V13.057Z',
  'M9.28744 13.1022V14.9996H8.36399V13.1022L6.93297 10.3743H7.94279L8.8317 12.2385L9.70864 10.3743H10.7185L9.28744 13.1022Z',
  'M13.3546 14.9996H11.3616V10.3743H13.2749C14.205 10.3743 14.7458 10.8806 14.7458 11.6738C14.7458 12.1867 14.3977 12.5189 14.1572 12.6291C14.4442 12.7594 14.8122 13.0517 14.8122 13.6682C14.8122 14.5319 14.2037 14.9996 13.3546 14.9996ZM13.2005 11.1795H12.2903V12.2451H13.2005C13.5951 12.2451 13.8157 12.0312 13.8157 11.7123C13.8157 11.3948 13.5951 11.1795 13.2005 11.1795ZM13.2603 13.057H12.2903V14.1944H13.2603C13.6815 14.1944 13.8821 13.9353 13.8821 13.623C13.8821 13.3108 13.6815 13.0583 13.2603 13.0583V13.057Z',
  'M19.755 11.1795V14.9996H18.8262V11.1795H17.5812V10.3743H21V11.1795H19.755Z',
].join('')
const BYBIT_I = 'M15.8287 13.6257V9.00044H16.7588V13.6257H15.8287Z'

/** `venues` is missing on rows saved before 2026-11-29: those name the exchange in the symbol (BYBIT:BTCUSDT.P). */
export function VenueLogos({ venues, symbol }: { venues?: Venue[] | null; symbol: string }) {
  const list = venues ?? (['binance', 'bybit'] as Venue[]).filter((v) => symbol.toLowerCase().startsWith(`${v}:`))
  if (!list.length) return null
  const label = `On ${list.map((v) => NAME[v]).join(' and ')}`
  return (
    <span className="vl" role="img" aria-label={label} title={label}>
      {list.includes('binance') && <svg className="vl-binance" viewBox="0 0 24 24" aria-hidden="true"><path d={BINANCE} /></svg>}
      {list.includes('bybit') && <svg className="vl-bybit" viewBox="2.5 8.5 19 7" aria-hidden="true"><path d={BYBIT} /><path className="vl-i" d={BYBIT_I} /></svg>}
    </span>
  )
}
