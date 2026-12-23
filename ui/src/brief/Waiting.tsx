// What a stock or coin shows while its analysis is built: sparks that keep changing shape (Swarm.tsx), and one trading word
// explained at a time, so the wait teaches something. The seconds stay, so a stuck backend shows (2026-12-04).
import { useEffect, useState } from 'react'
import { api, STOCK_WAIT_S, useQuery } from '../api'
import { useElapsed } from '../desk/runs'
import { GLOSSARY } from '../lib/glossary'
import { Swarm } from './Swarm'

const WORDS = Object.values(GLOSSARY)

export function Waiting({ symbol, name, usual }: { symbol: string; name: string; usual: string }) {
  const [since] = useState(Date.now)
  const elapsed = useElapsed(since)
  const [word, setWord] = useState(() => Math.floor(Math.random() * WORDS.length))
  useEffect(() => { const t = setInterval(() => setWord((w) => (w + 1) % WORDS.length), 6000); return () => clearInterval(t) }, [])
  const spark = useQuery(`wait-spark:${symbol}`, () => api.sparklines([symbol])).data?.sparks[0]
  const [term, meaning] = WORDS[word]
  return (
    <div className="bf-wait">
      <p><b>Building the analysis for {name}</b> <span className="mute"><span className="num">{elapsed}</span>. Usually {usual}; it stops waiting at {STOCK_WAIT_S}s.</span></p>
      <Swarm name={name} prices={spark?.points} />
      <div className="bw-word" key={word}><small>While you wait</small><b>{term}</b><p>{meaning}</p></div>
    </div>
  )
}
