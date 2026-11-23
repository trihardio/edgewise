// Node and edge geometry for the workflow map. Ported from scripts/templates/agent_canvas.html (outPort, inPort,
// edgePath, ATTACH_PORT, wrap, fit) so the map matches the generated canvas exactly.
import type { MapEdge, MapNode, MapNodeKind } from '../api'

export const BOX = new Set<MapNodeKind>(['agent', 'sub', 'bot', 'workflow', 'vault'])
export const CIRCLE = new Set<MapNodeKind>(['model', 'tool', 'memory', 'parser'])
/** Where each attachment hangs on the agent's bottom edge (fraction of its width) and its port label. */
export const ATTACH_PORT: Record<string, [number, string]> = {
  model: [0.16, 'Model*'], memory: [0.39, 'Memory'], tool: [0.62, 'Tools'], parser: [0.86, 'Output'],
}

type Port = [number, number]

export const outPort = (n: MapNode, port = 0, ports = 1): Port =>
  n.kind === 'router' || n.kind === 'gate' ? [n.x + n.w, n.y + (n.h * (port + 1)) / (ports + 1)] : [n.x + n.w, n.y + n.h / 2]
export const inPort = (n: MapNode): Port => [n.x, n.y + n.h / 2]

export function edgePath(e: MapEdge, a: MapNode, b: MapNode): string {
  if (e.type === 'attach') {
    const f = (ATTACH_PORT[e.attach ?? ''] ?? [0.5])[0]
    const x1 = a.x + a.w * f, y1 = a.y + a.h, x2 = b.x + b.w / 2, y2 = b.y
    return `M${x1},${y1} C${x1},${y1 + 70} ${x2},${y2 - 70} ${x2},${y2}`
  }
  const [x1, y1] = outPort(a, e.port ?? 0, e.ports ?? 1)
  const [x2, y2] = inPort(b)
  if (x2 < x1 + 20) { // backwards (a gate's false branch to an earlier step): loop underneath
    const low = Math.max(a.y + a.h, b.y + b.h) + 90
    return `M${x1},${y1} C${x1 + 90},${y1} ${x1 + 90},${low} ${(x1 + x2) / 2},${low} S${x2 - 90},${y2} ${x2 - 6},${y2}`
  }
  const dx = Math.max(50, (x2 - x1) / 2)
  return `M${x1},${y1} C${x1 + dx},${y1} ${x2 - dx},${y2} ${x2 - 6},${y2}`
}

/** Greedy word wrap for SVG text; at most `lines` lines, the last one cut with an ellipsis if text was left over. */
export function wrap(s: string, max: number, lines = 3): string[] {
  const out: string[] = ['']
  for (const w of String(s).split(/\s+/)) {
    const cur = out[out.length - 1]
    if ((cur + ' ' + w).trim().length > max && cur) out.push(w)
    else out[out.length - 1] = (cur + ' ' + w).trim()
  }
  if (out.length <= lines) return out
  const kept = out.slice(0, lines)
  kept[lines - 1] = kept[lines - 1].slice(0, Math.max(1, max - 1)).trimEnd() + '…'
  return kept
}

/** The memory switch also covers the output parser, as in the generated canvas. */
export const layerKey = (layer?: string) => (layer === 'parser' ? 'memory' : layer)

export function bounds(nodes: MapNode[]) {
  return {
    minX: Math.min(...nodes.map((n) => n.x)) - 60,
    minY: Math.min(...nodes.map((n) => n.y)) - 60,
    maxX: Math.max(...nodes.map((n) => n.x + n.w)) + 60,
    maxY: Math.max(...nodes.map((n) => n.y + n.h)) + 130, // room for labels under the nodes
  }
}
