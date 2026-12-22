// Renders a bot answer parsed by lib/markdown.ts as React elements. Bold, italics, inline code and http(s) links
// inside a line; everything else stays literal text. No HTML is ever injected.
import { useState, type ReactNode } from 'react'
import { sections } from '../desk/answer'
import { parseBlocks, type Block } from '../lib/markdown'
import './deskmarkdown.css'

/** `code`, **bold**, *italic* and [text](https://…) inside a line; everything else is literal text. */
export function inline(text: string): ReactNode[] {
  const out: ReactNode[] = []
  const re = /`([^`]+)`|\*\*([^*]+)\*\*|\*([^*\s][^*]*?)\*|\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/g
  let at = 0
  for (let m = re.exec(text); m; m = re.exec(text)) {
    if (m.index > at) out.push(text.slice(at, m.index))
    const k = m.index
    if (m[1] !== undefined) out.push(<code key={k}>{m[1]}</code>)
    else if (m[2] !== undefined) out.push(<strong key={k}>{m[2]}</strong>)
    else if (m[3] !== undefined) out.push(<em key={k}>{m[3]}</em>)
    else out.push(<a key={k} href={m[5]} target="_blank" rel="noreferrer noopener">{m[4]}</a>)
    at = m.index + m[0].length
  }
  if (at < text.length) out.push(text.slice(at))
  return out
}

// a cell that is only a number (with sign, %, R, x or a unit) lines up on the right, like a ledger
const NUMERIC = /^[−+-]?[$]?[\d.,]+\s*(%|R|x|bps)?$/

function render(b: Block, i: number): ReactNode {
  switch (b.kind) {
    case 'h': return <p key={i} className={`md-h md-h${Math.min(b.level, 3)}`} role="heading" aria-level={Math.min(b.level + 1, 6)}>{inline(b.text)}</p>
    case 'code': return <pre key={i} className="md-code num"><code>{b.text}</code></pre>
    case 'hr': return <hr key={i} className="md-hr" />
    case 'quote': return <blockquote key={i} className="md-quote">{inline(b.text)}</blockquote>
    case 'note':
      return (
        <aside key={i} className="md-note">
          <p className="label">{b.title}</p>
          {b.lines.length > 1 ? <ul>{b.lines.map((l, j) => <li key={j}>{inline(l)}</li>)}</ul> : <p>{inline(b.lines[0] ?? '')}</p>}
        </aside>
      )
    case 'table': {
      const numeric = b.head.map((_, k) => b.rows.length > 0 && b.rows.every((r) => !r[k] || NUMERIC.test(r[k])))
      return (
        <div key={i} className="md-table" tabIndex={0} role="region" aria-label="Table">
          <table>
            <thead><tr>{b.head.map((c, j) => <th key={j} scope="col" className={numeric[j] ? 'md-n' : undefined}>{inline(c)}</th>)}</tr></thead>
            <tbody>
              {b.rows.map((r, j) => (
                <tr key={j}>{b.head.map((_, k) => <td key={k} className={NUMERIC.test(r[k] ?? '') ? 'num md-n' : undefined}>{inline(r[k] ?? '')}</td>)}</tr>
              ))}
            </tbody>
          </table>
        </div>
      )
    }
    case 'ul':
    case 'ol': {
      const List = b.kind
      return (
        <List key={i} start={b.kind === 'ol' && b.start !== 1 ? b.start : undefined}>
          {b.items.map((it, j) => (
            <li key={j}>
              {inline(it.text)}
              {it.sub.length > 0 && <ul>{it.sub.map((s, k) => <li key={k}>{inline(s)}</li>)}</ul>}
              {it.tail && <p>{inline(it.tail)}</p>}
            </li>
          ))}
        </List>
      )
    }
    case 'p': return <p key={i}>{inline(b.text)}</p>
  }
}

export function DeskMarkdown({ source }: { source: string }) {
  return <div className="md selectable">{parseBlocks(source).map(render)}</div>
}

/** The start of a section's first text, shown beside its closed heading. */
const peek = (blocks: Block[]) => {
  const b = blocks.find((x) => x.kind === 'p' || x.kind === 'ul' || x.kind === 'ol')
  const text = (b?.kind === 'p' ? b.text : b?.kind === 'ul' || b?.kind === 'ol' ? b.items[0]?.text ?? '' : '').replace(/[*`]|\]\([^)]*\)|\[/g, '')
  return text.length > 140 ? `${text.slice(0, text.lastIndexOf(' ', 140))}…` : text
}

/** A long answer, one fold per heading: the text before the first heading and the first section stand open (every section
 * does with `open`, for an answer that has no figures above it). One heading or none: plain text. */
export function FoldedMarkdown({ source, open = false }: { source: string; open?: boolean }) {
  const [all, setAll] = useState(open)
  const { intro, list } = sections(parseBlocks(source))
  if (list.length < 2) return <DeskMarkdown source={source} />
  return (
    <div className="md-folds">
      {intro.length > 0 && <div className="md selectable">{intro.map(render)}</div>}
      {/* keyed by `all`, so the button sets every fold again after some were opened by hand */}
      <div key={String(all)}>
        {list.map((s, i) => (
          <details key={i} className="md-fold" open={all || i === 0}>
            <summary><b>{inline(s.title)}</b><span aria-hidden="true">{peek(s.blocks)}</span></summary>
            <div className="md selectable">{s.blocks.map(render)}</div>
          </details>
        ))}
      </div>
      <button type="button" className="md-all" onClick={() => setAll(!all)}>{all ? 'Close the sections' : 'Open every section'}</button>
    </div>
  )
}
