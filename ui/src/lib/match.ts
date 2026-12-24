// Finding an option by typing (components/Select.tsx).
const plain = (s: string) => s.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim()

/** Every word typed is somewhere in the text, in any order: "hold 52" finds "IDX 52-Week High Hold v10". */
export function hasWords(text: string, query: string): boolean {
  const t = plain(text)
  return plain(query).split(' ').every((w) => t.includes(w))
}
