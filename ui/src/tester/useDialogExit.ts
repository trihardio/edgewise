// A dialog that is mounted only while its owner wants it (`{x && <Dialog…/>}`) would vanish the moment the owner drops
// it, so the native exit never plays. This keeps it for the exit: `close()` turns `open` off, and the owner's onClose
// runs once the dialog has left (--dur-exit, 110ms, plus a frame).
import { useEffect, useRef, useState } from 'react'

export function useDialogExit(onClose: () => void) {
  const [open, setOpen] = useState(true)
  const gone = useRef(false)
  const timer = useRef(0)
  useEffect(() => () => window.clearTimeout(timer.current), [])
  const close = () => {
    if (gone.current) return
    gone.current = true
    setOpen(false)
    timer.current = window.setTimeout(onClose, 130)
  }
  return [open, close] as const
}
