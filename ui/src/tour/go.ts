// Which place the guide points at: the walkthrough (all), or one place Pip was asked about.
import { useSyncExternalStore } from 'react'
import { firstVisit, setState } from '../lib/store'
import { STOPS, type Place } from './places'

export interface Guide { place: Place | null; all: boolean } // no place in the walkthrough: its welcome card
const SEEN = 'lemma.tour.seen'
const seen = () => { try { return localStorage.getItem(SEEN) !== null } catch { return true } }

let guide: Guide | null = firstVisit && !seen() ? { place: null, all: true } : null
const listeners = new Set<() => void>()
const set = (g: Guide | null) => { guide = g; listeners.forEach((l) => l()) }
export const useGuide = () => useSyncExternalStore((l) => { listeners.add(l); return () => listeners.delete(l) }, () => guide)

export function startTour() { setState({ theoOpen: false, shortcutsOpen: false, scanOpen: false }); set({ place: null, all: true }) }
export function pointAt(place: Place) { setState({ theoOpen: false }); set({ place, all: false }) }
export function endGuide() { try { localStorage.setItem(SEEN, '1') } catch { /* it will offer itself again */ } set(null) }

/** One stop on or back; past the last stop it shows the closing card (`place` stays the last one, `done` in Tour.tsx). */
export const stopAt = (i: number) => set({ place: i < 0 ? null : STOPS[Math.min(i, STOPS.length - 1)], all: true })
