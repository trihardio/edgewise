# Agent framework

Everything here is plain YAML + markdown. Change it, run `make map`, and look at the result in the
**Agent Canvas** (`make canvas`) or the **Agent Map** note in Obsidian.

```
agents/<bot>/agent.yaml          what the bot does: role, model, tools, subagents, internal workflow
agents/<bot>/prompt.md           the bot's lead-agent system prompt
agents/<bot>/subagents/<n>.md    one subagent: frontmatter (name, description, model, tools) + prompt
workflows/<id>.yaml              pipelines across bots
config/tools.yaml                every tool an agent may use
agents/_schema/*.json            JSON Schemas → autocomplete + validation in VS Code
```

## How the canvas reads your YAML (n8n-style)
| YAML | Canvas node |
|---|---|
| bot `inputs:` | ⚡ trigger "When <bot> is called" |
| `run: self` | 🤖 lead agent |
| `run: <subagent>` | 🔗 subagent |
| `parallel: [...]` | fan-out, then ⇉ Merge |
| consecutive steps with `when:` | 🔀 "Route by condition" switch, one output per branch |
| `model:` / `tools:` / `vault.*` tools / `json` output | 🧠 Model · 🔧 Tools · 📚 Memory · {} Output parser sub-nodes (dashed) |
| workflow `gate:` + `on_fail:` | ❓ IF node: true continues, false loops to `on_fail` |

## Recipes
**Add a subagent:** create `agents/<bot>/subagents/<name>.md` (copy a sibling), add the name to `subagents:` in
`agent.yaml`, and place it in `workflow:` (alone, or inside a `parallel:` list).

**Give a bot knowledge:** list vault notes under `knowledge:` in `agent.yaml` or the subagent frontmatter, by use
(`method`, `context`, `sizing`, `evidence`, `source`). The bot's prompt gets them grouped with each use's rule; a tool's
`notes:` in `config/tools.yaml` reach every agent that has the tool. `make map` warns about any market-knowledge note
no agent reads, and a Claude Code hook (`scripts/knowledge_hook.py`) asks for new notes to be wired as they are written.

**Change a model:** set `model:` in the subagent frontmatter (`haiku` for cheap/fast, `sonnet` default, `opus` for hard reasoning).

**Add a tool:** declare it in `config/tools.yaml` (`status: planned`), list it in an agent's `tools:`, and implement the function later.

**Add a workflow:** new `workflows/<id>.yaml`. Steps `run:` a bot (`news`) or a subagent (`research.technicals`).

**Disable a bot:** `enabled: false` (it stays on the map, greyed out).

`make map` fails on unknown subagents, tools, routes or workflow references, so typos can't slip through.
