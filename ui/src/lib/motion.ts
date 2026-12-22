// The sliding selection ink. When a tab (or a screen on the function strip) takes the selection from a sibling, its underline
// (the ::after drawn in styles/base.css and app.css) starts where the old one was and slides across, so the eye
// follows one mark instead of watching one fade out and another fade in. A FLIP on the pseudo-element: the CSS
// end state is untouched, so a tab bar that draws its selection another way (no ::after) is left alone.

const GROUP = '[role="tablist"], .fn-strip'
const ON: Record<string, string> = { 'aria-selected': 'true', 'aria-current': 'page' }
const SLIDE = { duration: 240, easing: 'cubic-bezier(0.23, 1, 0.32, 1)' } // --dur-pane and --ease in tokens.css

/** Where an element's underline sits on screen, or null when it draws none. */
function ink(el: Element): { x: number; w: number } | null {
  const s = getComputedStyle(el, '::after')
  if (s.content === 'none' || s.display === 'none' || s.position !== 'absolute') return null
  const left = parseFloat(s.left)
  const w = parseFloat(s.width)
  if (!Number.isFinite(left) || !(w > 0)) return null
  return { x: el.getBoundingClientRect().left + left, w }
}

export function startSelectionInk() {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)')
  new MutationObserver((records) => {
    if (reduce.matches) return
    const from = new Map<Element, Element>()
    const to = new Map<Element, Element>()
    for (const r of records) {
      const el = r.target as Element
      const on = ON[r.attributeName ?? '']
      const group = el.parentElement?.closest(GROUP)
      if (!on || !group) continue
      const now = el.getAttribute(r.attributeName!) === on
      if (now && r.oldValue !== on) to.set(group, el)
      else if (!now && r.oldValue === on) from.set(group, el)
    }
    for (const [group, el] of to) {
      const prev = from.get(group)
      const a = prev?.isConnected ? ink(prev) : null
      const b = a ? ink(el) : null
      if (!prev || !a || !b) continue
      el.animate(
        [
          { transform: `translateX(${a.x - b.x}px) scaleX(${a.w / b.w})`, transformOrigin: 'left', opacity: 1 },
          { transform: 'none', transformOrigin: 'left', opacity: 1 },
        ],
        { ...SLIDE, pseudoElement: '::after' },
      )
      // the old mark goes at once, so only the sliding one is seen
      prev.animate([{ opacity: 0 }, { opacity: 0 }], { duration: SLIDE.duration, pseudoElement: '::after' })
    }
  }).observe(document.body, { subtree: true, attributes: true, attributeFilter: Object.keys(ON), attributeOldValue: true })
}
