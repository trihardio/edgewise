// A modal built on the native <dialog>: showModal() makes the rest of the app inert (focus stays
// inside), Escape closes, and the browser returns focus to what had it before.
import { useEffect, useRef, type ReactNode } from 'react'
import { usePresence } from '../components/ui'

export function Dialog({ open, onClose, label, className, children }: {
  open: boolean; onClose: () => void; label: string; className?: string; children: ReactNode
}) {
  const ref = useRef<HTMLDialogElement>(null)
  const shown = usePresence(open) // the content stays for the dialog's 110 ms exit (base.css), so it does not leave an empty box
  const last = useRef(children) // what the parent last drew while open: a parent that empties its content on close still leaves it intact
  if (open) last.current = children
  // d.close() (the parent turned `open` off: Ok, Cancel, backdrop) fires `close` too; only a close the parent did not ask for (Esc) reaches onClose, so a Cancel handler never undoes an accepted Ok
  const wanted = useRef(open)
  wanted.current = open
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
      onClose={() => { if (wanted.current) onClose() }}
      // a click on the backdrop lands on the <dialog> itself; the content box fills it otherwise
      onMouseDown={(e) => { if (e.target === e.currentTarget) onClose() }}
    >
      {shown && (open ? children : last.current)}
    </dialog>
  )
}
