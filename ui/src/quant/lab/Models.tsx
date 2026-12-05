// The Quant "Models" tab: one page per model, picked from a second row of tabs. Each page is its own file in this folder
// and fetches its own data, so a page that fails to load leaves the others working.
import { useRef, useState, type KeyboardEvent } from 'react'
import { saved } from '../format'
import { CrossVenue } from './CrossVenue'
import { Correlation } from './Correlation'
import { GammaScalp } from './GammaScalp'
import { Garch } from './Garch'
import { Kalman } from './Kalman'
import { OrderFlow } from './OrderFlow'
import { Pca } from './Pca'
import './models.css'

const PAGES = ['GARCH', 'PCA', 'Correlation', 'Kalman filter', 'Gamma scalping', 'Order flow', 'Cross-venue'] as const
type Page = (typeof PAGES)[number]
const isPage = (v: unknown): v is Page => PAGES.includes(v as Page)

export function Models() {
  const [init, save] = saved<Page>('model', 'GARCH', isPage)
  const [page, setPage] = useState(init)
  const refs = useRef<(HTMLButtonElement | null)[]>([])
  const go = (p: Page) => { setPage(p); save(p) }
  const onKey = (e: KeyboardEvent) => {
    const i = PAGES.indexOf(page)
    const j = e.key === 'ArrowRight' ? (i + 1) % PAGES.length : e.key === 'ArrowLeft' ? (i + PAGES.length - 1) % PAGES.length
      : e.key === 'Home' ? 0 : e.key === 'End' ? PAGES.length - 1 : -1
    if (j < 0) return
    e.preventDefault(); go(PAGES[j]); refs.current[j]?.focus()
  }
  const at = PAGES.indexOf(page)
  return (
    <>
      <div className="seg q-models-tabs" role="tablist" aria-label="Models" onKeyDown={onKey}>
        {PAGES.map((p, i) => (
          <button key={p} ref={(el) => { refs.current[i] = el }} type="button" role="tab" id={`qm-tab-${i}`} aria-controls="qm-panel"
            aria-selected={page === p} tabIndex={page === p ? 0 : -1} onClick={() => go(p)}>{p}</button>))}
      </div>
      <div key={page} role="tabpanel" id="qm-panel" aria-labelledby={`qm-tab-${at}`}>
        {page === 'GARCH' ? <Garch />
          : page === 'PCA' ? <Pca />
          : page === 'Correlation' ? <Correlation />
          : page === 'Kalman filter' ? <Kalman />
          : page === 'Gamma scalping' ? <GammaScalp />
          : page === 'Order flow' ? <OrderFlow />
          : <CrossVenue />}
      </div>
    </>
  )
}
