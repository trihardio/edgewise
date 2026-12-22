cd "$(dirname "$0")"; PY="$PWD/../../../../.venv/bin/python"
run(){ echo "## $*"; env "$1" "$2" TAG="$3" "$PY" -W ignore ../heavy.py "$PY" -W ignore mybook.py ${4:-2} v 2>&1 | grep -E '^(used|main|plain|lab|[A-Z][a-z]+Error|KeyError)' | sed 's/np.float64//g' | head -${5:-4}; }
