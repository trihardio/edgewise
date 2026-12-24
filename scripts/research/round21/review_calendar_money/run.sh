cd "$(dirname "$0")"; P="../../../../.venv/bin/python -W ignore"; for f in "$@"; do $P $f 2>&1 | sed 's/np.float64(\([^)]*\))/\1/g'; done
