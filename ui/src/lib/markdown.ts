// Block parser for bot answers: headings, paragraphs, lists (one nested level), tables, code, rules, quotes and the
// "★ Insight ───" boxes some answers carry. Pure TypeScript, rendered by components/DeskMarkdown.tsx; `npm test` runs it.

export interface Item { text: string; sub: string[]; tail: string } // tail: indented text after the sub-list
export type Block =
  | { kind: 'h'; level: number; text: string }
  | { kind: 'p'; text: string }
  | { kind: 'ul' | 'ol'; start: number; items: Item[] }
  | { kind: 'code'; text: string }
  | { kind: 'table'; head: string[]; rows: string[][] }
  | { kind: 'hr' }
  | { kind: 'quote'; text: string }
  | { kind: 'note'; title: string; lines: string[] }

/** `| a | b |` -> ['a', 'b']; `\|` stays a literal pipe. */
export const cells = (row: string) =>
  row.trim().replace(/^\|/, '').replace(/(?<!\\)\|$/, '').split(/(?<!\\)\|/).map((c) => c.trim().replace(/\\\|/g, '|'))

const TABLE_RULE = /^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$/

export function parseBlocks(src: string): Block[] {
  const lines = src.replace(/\r\n?/g, '\n').split('\n')
  const out: Block[] = []
  let para: string[] = []
  const flush = () => { if (para.length) out.push({ kind: 'p', text: para.join('\n') }); para = [] }
  const openList = () => {
    const b = out[out.length - 1]
    return !para.length && b && (b.kind === 'ul' || b.kind === 'ol') ? b : null
  }

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i]
    if (/^\s*```/.test(line)) {
      flush()
      const body: string[] = []
      for (i++; i < lines.length && !/^\s*```/.test(lines[i]); i++) body.push(lines[i])
      out.push({ kind: 'code', text: body.join('\n') })
      continue
    }
    if (/^\s*`?★/.test(line)) { // "`★ Insight ─────`" ... "`─────`": a note, not a line of backticks and dashes
      flush()
      const lines2: string[] = []
      for (i++; i < lines.length && !/^\s*`?─{3,}`?\s*$/.test(lines[i]); i++) {
        if (lines[i].trim()) lines2.push(lines[i].replace(/^\s*[-*+]\s+/, '').trim())
      }
      out.push({ kind: 'note', title: line.replace(/[`★─]/g, '').trim() || 'Note', lines: lines2 })
      continue
    }
    if (/^\s*([-*_])(\s*\1){2,}\s*$/.test(line)) { flush(); out.push({ kind: 'hr' }); continue }
    const h = /^(#{1,6})\s+(.*)$/.exec(line)
    if (h) { flush(); out.push({ kind: 'h', level: h[1].length, text: h[2].replace(/\s#+\s*$/, '') }); continue }
    if (/^\s*\|/.test(line) && TABLE_RULE.test(lines[i + 1] ?? '')) {
      flush()
      const head = cells(line), rows: string[][] = []
      for (i += 2; i < lines.length && /^\s*\|/.test(lines[i]); i++) rows.push(cells(lines[i]))
      i--
      out.push({ kind: 'table', head, rows })
      continue
    }
    if (/^\s*>/.test(line)) {
      flush()
      const body: string[] = []
      for (; i < lines.length && /^\s*>/.test(lines[i]); i++) body.push(lines[i].replace(/^\s*>\s?/, ''))
      i--
      out.push({ kind: 'quote', text: body.join('\n') })
      continue
    }
    const li = /^(\s*)(?:([-*+])|(\d+)[.)])\s+(.*)$/.exec(line)
    if (li) {
      const list = openList()
      if (li[1].length >= 2 && list) { list.items[list.items.length - 1].sub.push(li[4]); continue }
      flush()
      const kind = li[2] ? 'ul' : 'ol'
      const last = out[out.length - 1]
      const item = { text: li[4], sub: [], tail: '' }
      if (last && last.kind === kind) last.items.push(item)
      else out.push({ kind, start: li[3] ? Number(li[3]) : 1, items: [item] })
      continue
    }
    if (line.trim() === '') { flush(); continue }
    const list = openList()
    if (list && /^\s{2,}\S/.test(line)) { // indented text under a list item belongs to that item
      const it = list.items[list.items.length - 1]
      if (it.sub.length) it.tail = (it.tail ? it.tail + ' ' : '') + line.trim()
      else it.text += ' ' + line.trim()
      continue
    }
    para.push(line)
  }
  flush()
  return out
}
