// One node of the workflow map, drawn the way scripts/templates/agent_canvas.html draws it:
// card (agents, subagents, bots, workflows), D-shaped trigger, round sub-node, or icon-with-caption (router, merge, gate, output).
import {
  BookOpen, Braces, Brain, Clock, CornerDownLeft, GitBranch, Layers, Library, Link2, Merge, MessageSquare, Sparkles, Split, Workflow, Wrench, Zap,
  type LucideIcon,
} from 'lucide-react'
import { memo, type ReactNode } from 'react'
import type { MapEdge, MapNode } from '../api'
import { ATTACH_PORT, BOX, CIRCLE, wrap } from './mapGeometry'
import { spriteURL } from './Sprite'

const ICONS: Record<string, LucideIcon> = {
  trigger: Zap, agent: Sparkles, sub: Link2, bot: Layers, workflow: Workflow, router: Split, merge: Merge, gate: GitBranch,
  output: CornerDownLeft, vault: Library, model: Brain, tool: Wrench, memory: BookOpen, parser: Braces,
  chat: MessageSquare, clock: Clock, bolt: Zap, out: CornerDownLeft,
}
const iconFor = (n: MapNode) => ICONS[n.info.icon ?? ''] ?? ICONS[n.kind] ?? Sparkles

export interface Wiring { ports: number; attach: Record<string, number> }

export function wiringOf(n: MapNode, edges: MapEdge[]): Wiring {
  let ports = 1
  const attach: Record<string, number> = {}
  for (const e of edges) {
    if (e.from !== n.id) continue
    if (e.type === 'attach') attach[e.attach ?? ''] = (attach[e.attach ?? ''] ?? 0) + 1
    else ports = Math.max(ports, e.ports ?? 1)
  }
  return { ports, attach }
}

interface Props {
  n: MapNode
  wiring: Wiring
  avatar?: string // PNG data URL from the API, else the code-drawn sprite
  selected: boolean
  dim: boolean
  onPick: (id: string) => void
}

function NodeBase({ n, wiring, avatar, selected, dim, onPick }: Props) {
  const Icon = iconFor(n)
  const bot = n.info.bot
  const cls = ['mn', `mn-${n.kind}`, selected && 'is-sel', dim && 'is-dim', n.layer && `layer-${n.layer}`].filter(Boolean).join(' ')
  const r = n.w / 2
  const body: ReactNode[] = []

  if (CIRCLE.has(n.kind)) {
    body.push(<circle key="b" cx={r} cy={r} r={r} className="mn-body" />)
    body.push(<Icon key="i" x={r - 11} y={r - 11} size={22} strokeWidth={1.6} className="mn-ico" aria-hidden="true" />)
    wrap(n.label, 18).forEach((ln, i) => body.push(<text key={`l${i}`} x={r} y={n.h + 16 + i * 14} textAnchor="middle" className="mn-below">{ln}</text>))
    body.push(<path key="p" d={`M${r - 5},-1 l5,-6 l5,6 z`} className="mn-port" />)
  } else {
    if (n.kind === 'trigger') {
      body.push(<path key="b" className="mn-body" d={`M${n.h / 2},0 H${n.w - 10} a10,10 0 0 1 10,10 V${n.h - 10} a10,10 0 0 1 -10,10 H${n.h / 2} a${n.h / 2},${n.h / 2} 0 0 1 0,-${n.h} z`} />)
      body.push(<Zap key="z" x={-22} y={n.h / 2 - 8} size={16} strokeWidth={1.8} className="mn-bolt" aria-hidden="true" />)
    } else {
      body.push(<rect key="b" width={n.w} height={n.h} rx={10} className="mn-body" />)
    }
    if (BOX.has(n.kind)) {
      const sprite = bot ? avatar ?? spriteURL(bot) : undefined
      const box = sprite ? 64 : 40
      const tx = sprite ? 84 : 66
      body.push(<rect key="ib" x={sprite ? 10 : 14} y={(n.h - box) / 2} width={box} height={box} rx={9} className={sprite ? 'mn-iconbox mn-stagebox' : 'mn-iconbox'} />)
      if (sprite) body.push(<image key="im" href={sprite} x={10} y={(n.h - box) / 2} width={box} height={box} className="mn-sprite" preserveAspectRatio="xMidYMid meet" />)
      else body.push(<Icon key="i" x={34 - 11} y={n.h / 2 - 11} size={22} strokeWidth={1.6} className="mn-ico" aria-hidden="true" />)
      const lines = wrap(n.label, sprite ? 15 : 18)
      lines.forEach((ln, i) => body.push(<text key={`l${i}`} x={tx} y={n.h / 2 + 5 + (i - (lines.length - 1) / 2) * 16} className="mn-label">{ln}</text>))
      body.push(<rect key="ac" x={0} y={8} width={3} height={n.h - 16} rx={1.5} className="mn-accent" />)
      if (n.info.model) body.push(<text key="md" x={n.w - 10} y={16} textAnchor="end" className="mn-meta">{n.info.model}</text>)
    } else {
      const sz = n.kind === 'merge' ? 26 : 24
      body.push(<Icon key="i" x={n.w / 2 - sz / 2} y={n.h / 2 - sz / 2} size={sz} strokeWidth={1.6} className="mn-ico mn-ico-big" aria-hidden="true" />)
      const caption = wrap(n.label, 20)
      caption.forEach((ln, i) => body.push(<text key={`l${i}`} x={n.w / 2} y={n.h + 18 + i * 14} textAnchor="middle" className="mn-below">{ln}</text>))
      // a gate shows its condition under its name, so the branch is readable without opening it
      if (n.kind === 'gate' && n.info.condition) {
        wrap(n.info.condition, 26, 2).forEach((ln, i) => body.push(<text key={`c${i}`} x={n.w / 2} y={n.h + 18 + caption.length * 14 + 4 + i * 12} textAnchor="middle" className="mn-cond">{ln}</text>))
      }
    }

    // ports: one in on the left, one or several out on the right, attachments on the bottom edge
    if (n.kind !== 'trigger') body.push(<rect key="in" x={-5} y={n.h / 2 - 6} width={7} height={12} rx={1.5} className="mn-port" />)
    if (n.kind === 'router' || n.kind === 'gate') {
      for (let i = 0; i < wiring.ports; i++) {
        const py = (n.h * (i + 1)) / (wiring.ports + 1)
        body.push(<circle key={`o${i}`} cx={n.w} cy={py} r={5.5} className="mn-port" />)
        body.push(<text key={`n${i}`} x={n.w - 12} y={py + 3.5} textAnchor="end" className="mn-pl">{i}</text>)
      }
    } else if (n.kind !== 'output') {
      body.push(<circle key="o" cx={n.w} cy={n.h / 2} r={5.5} className="mn-port" />)
    }
    for (const [k, count] of Object.entries(wiring.attach)) {
      const [f, name] = ATTACH_PORT[k] ?? [0.5, k]
      const x = n.w * f
      body.push(<path key={`a${k}`} d={`M${x},${n.h - 5} l5,5 l-5,5 l-5,-5 z`} className="mn-port" />)
      body.push(<text key={`t${k}`} x={x} y={n.h + 20} textAnchor="middle" className="mn-pl">{k === 'tool' ? `${name} (${count})` : name}</text>)
    }
  }

  return (
    <g className={cls} transform={`translate(${n.x},${n.y})`} data-id={n.id} role="button" tabIndex={0}
      aria-label={`${n.info.type ?? n.kind}: ${n.label}`} aria-pressed={selected}
      onClick={(e) => { e.stopPropagation(); onPick(n.id) }}
      onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); onPick(n.id) } }}>
      {body}
    </g>
  )
}

export const NodeView = memo(NodeBase)
