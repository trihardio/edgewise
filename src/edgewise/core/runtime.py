"""Agent runtime (Phase 4, not implemented yet).

Plan:
- Build each bot as a lead agent whose system prompt is ``agents/<bot>/prompt.md`` and whose
  subagents come from ``agents/<bot>/subagents/*.md`` (Claude Agent SDK subagent definitions).
- Expose only the tools the agent declares, each wrapping the Python function in ``config/tools.yaml``.
- Execute ``workflow:`` steps in order. ``parallel:`` steps fan out (bounded by
  ``settings.agents.max_parallel_subagents``); ``when:`` is evaluated against resolved inputs.
- Cross-bot workflows (``workflows/*.yaml``) run the same way, plus ``gate:`` / ``on_fail:``.
- Log every run (inputs, step outputs, tokens, duration) to ``logs/runs/<timestamp>-<id>.json``
  so the UI can show a live and historical view of which agent did what.
"""

from __future__ import annotations

from typing import Any

from .registry import Registry


class AgentRuntime:
    def __init__(self, registry: Registry | None = None) -> None:
        self.registry = registry or Registry.load()

    def run_bot(self, bot_id: str, inputs: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError("Phase 4: agent runtime")

    def run_workflow(self, workflow_id: str, inputs: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError("Phase 4: agent runtime")
