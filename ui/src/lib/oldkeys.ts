// The app's first name was Edgewise. What a browser saved as `edgewise.*` moves to `lemma.*`, once. main.tsx imports this ahead of
// everything else, because some modules read their saved value while they load.
export function moveOldKeys(store: Pick<Storage, 'length' | 'key' | 'getItem' | 'setItem' | 'removeItem'>) {
  const old = Array.from({ length: store.length }, (_, i) => store.key(i)).filter((k) => k !== null).filter((k) => k.startsWith('edgewise.'))
  for (const k of old) {
    const now = 'lemma.' + k.slice('edgewise.'.length)
    if (store.getItem(now) === null) store.setItem(now, store.getItem(k)!)
    store.removeItem(k)
  }
}

try { moveOldKeys(localStorage) } catch { /* storage is blocked or full: the old keys stay for the next start */ }
