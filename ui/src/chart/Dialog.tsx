// A modal built on the native <dialog>: showModal() makes the rest of the app inert (focus stays
// inside), Escape closes, and the browser returns focus to what had it before.
import { useEffect, useRef, type ReactNode } from 'react'

export function Dialog({ open, onClose, label, className, children }: {
  open: boolean; onClose: () => void; label: string; className?: string; children: ReactNode
}) {
  const ref = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    const d = ref.current
    if (!d) return
    if (open && !d.open) d.showModal()
    if (!open && d.open) d.close()
  }, [open])
  return (
    <dialog
      ref={ref}
      className={'dlg ' + (className ?? '')}
      aria-label={label}
      onClose={onClose}
      // a click on the backdrop lands on the <dialog> itself; the content box fills it otherwise
      onMouseDown={(e) => { if (e.target === e.currentTarget) onClose() }}
    >
      {open && children}
    </dialog>
  )
}
