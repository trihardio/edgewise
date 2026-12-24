#!/bin/sh
# runp.sh script.py part -> data/<script>_<part>.log, through the queue. A part that is already queued or done is skipped.
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"; n=$(basename "$1" .py)_$2; d=scripts/research/round22/review_coin_books_2
[ -e "$d/data/$n.log" ] && exit 0
.venv/bin/python scripts/heavy.py .venv/bin/python "$d/$1" "$2" > "$d/data/$n.log" 2>&1; echo "exit $?" >> "$d/data/$n.log"
