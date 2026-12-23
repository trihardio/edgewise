// The last answer of the slow screens, kept on disk (IndexedDB, so no memory), so a refresh or a new launch shows them at
// once while the new ones are fetched (D-227). Live prices, orders and positions are never kept: an old one could mislead.
const KEPT = /^(q:|lab|pca:|gamma-sessions:|world|brief:|crypto-brief:|stock:|stock-list|coin:|heatmap:)/
const MAX_AGE = 3 * 86_400_000
export const isKept = (key: string) => KEPT.test(key) && key !== 'brief:call' && !key.startsWith('lab:kalman')

interface Row { at: number; value: unknown }
let opened: Promise<IDBDatabase | null> | undefined
const open = () => (opened ??= new Promise((done) => {
  if (typeof indexedDB === 'undefined') return done(null)
  const r = indexedDB.open('lemma-answers', 1)
  r.onupgradeneeded = () => r.result.createObjectStore('answers')
  r.onsuccess = () => { done(r.result); sweep(r.result) }
  r.onerror = () => done(null) // private window: screens load as before
}))
function sweep(db: IDBDatabase) {
  const cur = db.transaction('answers', 'readwrite').objectStore('answers').openCursor()
  cur.onsuccess = () => { const c = cur.result; if (!c) return; if (Date.now() - (c.value as Row).at > MAX_AGE) c.delete(); c.continue() }
}

export async function keep(key: string, value: unknown) {
  const db = isKept(key) ? await open() : null
  if (db) db.transaction('answers', 'readwrite').objectStore('answers').put({ at: Date.now(), value } satisfies Row, key)
}

export async function recall(key: string): Promise<Row | null> {
  const db = isKept(key) ? await open() : null
  if (!db) return null
  return new Promise((done) => {
    const r = db.transaction('answers').objectStore('answers').get(key)
    r.onsuccess = () => { const row = r.result as Row | undefined; done(row && Date.now() - row.at <= MAX_AGE ? row : null) }
    r.onerror = () => done(null)
  })
}
