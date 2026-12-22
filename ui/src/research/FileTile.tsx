// The file you click to open a stock's research file (ResearchFile.tsx): on a Brief pick and on the Stock analysis tab.
import { FileText } from 'lucide-react'
import { lazy, Suspense, useState } from 'react'
import { Dialog } from '../chart/Dialog'
import './file.css'

const ResearchFile = lazy(() => import('./ResearchFile'))

export function FileTile({ ticker, name }: { ticker: string; name?: string }) {
  const [open, setOpen] = useState(false)
  return (
    <>
      <button type="button" className="rf-tile" onClick={() => setOpen(true)} aria-haspopup="dialog">
        <span className="rf-tile-page" aria-hidden="true"><FileText size={18} strokeWidth={1.6} /></span>
        <span><b>{ticker} research file</b><small>{name ? `${name}: ` : ''}business, growth, debt, value, price and both sides of the case</small></span>
        <span className="rf-tile-go" aria-hidden="true">Open</span>
      </button>
      <Dialog open={open} onClose={() => setOpen(false)} label={`${ticker} research file`} className="rf">
        <Suspense fallback={<p className="rf-wait" role="status">Opening the file</p>}><ResearchFile ticker={ticker} onClose={() => setOpen(false)} /></Suspense>
      </Dialog>
    </>
  )
}
