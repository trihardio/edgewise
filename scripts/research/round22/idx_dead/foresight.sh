#!/bin/sh
for b in leaders10 leaders5 neural10 neural3 vote trend rescue opener events; do PYTHONPATH=src .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round22/idx_dead/foresight.py $b 2>&1 | grep "base\|Error"; done
