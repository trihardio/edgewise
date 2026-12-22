// Theo's button in the top bar and in the chart's side strip (D-216). It used to float over the bottom right corner of
// every screen, on top of whatever stood there.
import { MessageCircle } from 'lucide-react'
import { setState, useStore } from '../lib/store'
import './theo.css'

export function TheoButton({ strip }: { strip?: boolean }) {
  const open = useStore((s) => s.theoOpen)
  return (
    <button type="button" className={strip ? 'tb-btn tl-btn theo-strip' : 'theo-btn'} aria-expanded={open} aria-controls="theo-panel"
      aria-label={open ? 'Close Theo' : 'Ask Theo, the Lemma agent'} title={strip ? 'Ask Theo' : undefined} onClick={() => setState({ theoOpen: !open })}>
      <MessageCircle size={strip ? 20 : 16} strokeWidth={strip ? 1.6 : 1.8} aria-hidden="true" />
      {!strip && <span>Ask Theo</span>}
    </button>
  )
}
