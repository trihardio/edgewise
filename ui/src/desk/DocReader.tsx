// The crawler view of a Research Analyst run: the company page being read, its marked lines highlighted, a thread from
// the reader to each mark as it lands, and a find bar under it (the word found, k of N, counts by category, the line).
// Live, it plays the pages as they arrive, one mark at a time. Afterwards (live=false) it can be browsed: pick a page and
// a category, step through the marks. Text and marks are the backend's (research/company_docs.py); nothing is invented.
import { ChevronLeft, ChevronRight, ExternalLink } from 'lucide-react'
import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from 'react'
import { hostOf, type DocHit, type DocPage, type Step } from './live'
import './docreader.css'

const THREADS = 10 // threads drawn at once: the newest marks
/** "bumiresources.com/en/about-us"; a long address keeps its site and last part: "sec.gov/…/aapl-20260926.htm"; a
 * filed PDF goes by its name ("Annual report 2025 · AnnualReport2025-BUMI-att2.pdf"). */
function where(d: DocPage) {
  if (d.pages && d.title) return d.title
  try {
    const u = new URL(d.url)
    const path = u.pathname.replace(/\/$/, '')
    return u.hostname.replace(/^www\./, '') + (path.length > 32 ? `/…/${path.split('/').pop()}` : path)
  } catch { return d.url }
}
const keyOf = (h: DocHit) => `${h.line}:${h.start}`

/** A line's text with its marks wrapped; a mark overlapping the one before it stays plain (it is still counted). */
function Line({ text, marks, cur, refs }: { text: string; marks: DocHit[]; cur: DocHit | undefined; refs: Map<string, HTMLElement> }) {
  const parts: ReactNode[] = []
  let at = 0
  for (const h of [...marks].sort((a, b) => a.start - b.start)) {
    if (h.start < at) continue
    parts.push(text.slice(at, h.start))
    parts.push(
      <mark key={keyOf(h)} data-tone={h.tone || undefined} data-cur={h === cur || undefined}
        ref={(el) => { if (el) refs.set(keyOf(h), el); else refs.delete(keyOf(h)) }}>{text.slice(h.start, h.end)}</mark>,
    )
    at = h.end
  }
  parts.push(text.slice(at))
  return <p className={marks.length ? 'dr-line dr-hit' : 'dr-line'}>{parts}</p>
}

export function DocReader({ step, live }: { step: Step; live: boolean }) {
  const all = step.docs ?? []
  const list = live ? all : all.filter((d) => d.hits?.length)
  const still = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches
  const [p, setP] = useState(0) // the page on show
  const [k, setK] = useState(0) // live: marks revealed on it; browse: the focused mark
  const [cat, setCat] = useState<string | null>(null)
  const page = list[Math.min(p, list.length - 1)]
  const hits = page?.hits ?? []
  const marks = live ? hits.slice(0, still ? hits.length : k) : hits.filter((h) => !cat || h.cat === cat)
  const cur = live ? marks[marks.length - 1] : marks[Math.min(k, marks.length - 1)]

  // live playback: one mark at a time (a page takes about 3 seconds), then the next page once it has arrived
  useEffect(() => {
    if (!live) return
    if (still) { if (p !== list.length - 1) setP(list.length - 1); return }
    const t = k < hits.length ? setTimeout(() => setK(k + 1), Math.max(90, Math.min(350, 3000 / hits.length)))
      : p < list.length - 1 ? setTimeout(() => { setP(p + 1); setK(0) }, hits.length ? 900 : 700) : undefined
    return () => clearTimeout(t)
  }, [live, still, p, k, hits.length, list.length])

  // keep the focused mark in view and the threads on their marks while the text slides
  const wrap = useRef<HTMLDivElement>(null)
  const block = useRef<HTMLDivElement>(null)
  const refs = useRef(new Map<string, HTMLElement>()).current
  const [ends, setEnds] = useState<{ key: string; x: number; y: number; tone: string; cur: boolean }[]>([])
  const [w, setW] = useState(0)
  useLayoutEffect(() => {
    const box = wrap.current, text = block.current
    if (!box || !text) return
    const el = cur && refs.get(keyOf(cur))
    const max = Math.max(0, text.scrollHeight - box.clientHeight)
    const y = el ? Math.min(max, Math.max(0, el.offsetTop - box.clientHeight * 0.45)) : 0
    text.style.transform = `translateY(${-y}px)`
    const threaded = (live ? marks.slice(-THREADS) : marks)
    let raf = 0
    const t0 = performance.now()
    const measure = () => {
      const b = box.getBoundingClientRect()
      setW(b.width)
      setEnds(threaded.flatMap((h) => {
        const r = refs.get(keyOf(h))?.getBoundingClientRect()
        if (!r) return []
        const my = r.top - b.top - 1 // the thread ends on the mark's top edge, not across its word
        return my < 26 || my > b.height ? [] : [{ key: keyOf(h), x: r.left - b.left + r.width / 2, y: my, tone: h.tone, cur: h === cur }]
      }))
      if (performance.now() - t0 < 520) raf = requestAnimationFrame(measure) // the slide lasts 450ms
    }
    measure()
    return () => cancelAnimationFrame(raf)
  }, [p, k, cat, page, live]) // marks and cur follow from these

  if (!page) return null
  const read = all.filter((d) => !d.error).length
  const missed = all.filter((d) => d.error)
  const term = cur && page.lines?.[cur.line]?.slice(cur.start, cur.end)
  const count = live ? marks.length : marks.length ? Math.min(k, marks.length - 1) + 1 : 0
  const step1 = (d: number) => setK((x) => (marks.length ? (x + d + marks.length) % marks.length : 0))
  const tally = Object.entries(page.tally ?? {}).sort((a, b) => b[1] - a[1])
  const sent = live ? hits.length : marks.length
  const total = !live && cat ? page.tally?.[cat] ?? 0 : page.found ?? 0 // all marks of the page, or of the category picked
  return (
    <div className={live ? 'dr dr-live' : 'dr'}>
      <div className="dr-head">
        {live ? (
          <span className="dr-src"><b>{page.source}</b> <span className="mono mute">{where(page)}</span></span>
        ) : (
          <div className="dr-tabs" role="tablist" aria-label="Pages read">
            {list.map((d, i) => (
              <button key={d.url} type="button" role="tab" aria-selected={i === p} className="dr-tab"
                onClick={() => { setP(i); setK(0); setCat(null) }}>
                {where(d)} <span className="num mute">{d.found}</span>
              </button>
            ))}
          </div>
        )}
        <span className="dr-count mute">
          page <span className="num">{Math.min(p, list.length - 1) + 1}</span> of <span className="num">{list.length}</span>
          {page.cached && <> · read <span className="num">{new Date(page.cached).toLocaleDateString([], { day: 'numeric', month: 'short' })}</span></>}
          <a href={page.url} target="_blank" rel="noopener noreferrer" className="dr-open" aria-label={`Open ${where(page)}`}><ExternalLink size={13} strokeWidth={1.8} aria-hidden="true" /></a>
        </span>
      </div>

      <div className="dr-page" ref={wrap} aria-label={`Text of ${where(page)}, marked lines highlighted`}>
        <span className="dr-hub">{hostOf(page.url)}</span>
        <svg className="dr-threads" aria-hidden="true" width={w} height="100%">
          {ends.map((e) => (
            <line key={`${p}-${e.key}`} x1={w / 2} y1={12} x2={e.x} y2={e.y} pathLength={1} data-tone={e.tone || undefined} data-cur={e.cur || undefined} />
          ))}
        </svg>
        <div className="dr-text" ref={block}>
          {page.error ? <p className="dr-note">Not read: {page.error}</p>
            : !page.lines?.length ? <p className="dr-note">Read. Nothing on this page names a figure or a risk word.</p>
            : page.lines.map((text, i) => (text === null ? <p key={i} className="dr-gap" aria-hidden="true">⋯</p>
              : <Line key={i} text={text} marks={marks.filter((h) => h.line === i)} cur={cur} refs={refs} />))}
        </div>
      </div>

      <div className="dr-find">
        <div className="dr-find-top">
          <span>{term ? <>Found <b>{term}</b></> : page.error ? 'Not read' : 'Reading…'}</span>
          <span className="dr-k">
            {!live && marks.length > 1 && <button type="button" className="btn btn-quiet btn-sm" onClick={() => step1(-1)} aria-label="Previous mark"><ChevronLeft size={14} aria-hidden="true" /></button>}
            <span className="num">{count}</span> of <span className="num">{sent}</span>
            {total > sent && <> shown · <span className="num">{total}</span></>} found
            {!live && marks.length > 1 && <button type="button" className="btn btn-quiet btn-sm" onClick={() => step1(1)} aria-label="Next mark"><ChevronRight size={14} aria-hidden="true" /></button>}
          </span>
        </div>
        {tally.length > 0 && (
          <div className="dr-chips">
            {live ? <>{tally.map(([c, n]) => <span key={c} className="dr-chip" data-on={cur?.cat === c || undefined}>{c} <span className="num">{n}</span></span>)}</> : (
              <>
                <button type="button" className="dr-chip" aria-pressed={!cat} onClick={() => { setCat(null); setK(0) }}>All <span className="num">{hits.length}</span></button>
                {tally.map(([c, n]) => (
                  <button key={c} type="button" className="dr-chip" aria-pressed={cat === c} onClick={() => { setCat(c); setK(0) }}
                    disabled={!hits.some((h) => h.cat === c)}>{c} <span className="num">{n}</span></button>
                ))}
              </>
            )}
          </div>
        )}
        {cur && page.lines?.[cur.line] && (
          <p className="dr-cur"><span className="dr-cur-text">{page.lines[cur.line]}</span><span className="dr-tag" data-tone={cur.tone || undefined}>{cur.cat}{page.pages?.[cur.line] ? ` · p. ${page.pages[cur.line]}` : ''}</span></p>
        )}
      </div>
      {!live && (
        <p className="dr-foot mute">
          {read} page{read === 1 ? '' : 's'} read{missed.length > 0 && <>, {missed.length} not read ({missed.map((d) => `${where(d)}: ${d.error}`).join('; ')})</>}.
          Marks are word rules (a term with a figure, a risk word, what the company does), not a verdict.
        </p>
      )}
    </div>
  )
}
