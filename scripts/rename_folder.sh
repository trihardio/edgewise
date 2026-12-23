#!/usr/bin/env bash
# Renames this project's folder from Edgewise to Lemma, with everything that knows it by its full path: the Python environment,
# Claude's chats and memory for the folder, and the background API. Mac only, run once.
#
# First close every Claude tab, VS Code and the desktop app. Then, in the Terminal app:  bash "<this folder>/scripts/rename_folder.sh"
# It changes nothing when something still has the folder open, or when the new name is taken. Nothing is deleted.
set -euo pipefail

old="$(cd "$(dirname "$0")/.." && pwd -P)"
new="$(dirname "$old")/Lemma"
slug() { printf '%s' "$1" | LC_ALL=C sed 's/[^A-Za-z0-9]/-/g'; } # how Claude names a folder's chats (vault/recall.py does the same)
chats="$HOME/.claude/projects"
no() { echo "Nothing was changed. $1" >&2; exit 1; }

# ── checks, before anything changes ──
[ "$(basename "$old")" != Lemma ] || no "The folder is already called Lemma."
[ ! -e "$new" ] || no "There is already something at $new."
[ ! -e "$chats/$(slug "$new")" ] || no "Claude already has chats for $new, in $chats/$(slug "$new")."

[ "${TERM_PROGRAM:-}" != vscode ] || no "Run this in the Terminal app: VS Code has to be closed."

cd / # so this script does not hold the folder open itself
service=$(bash "$old/scripts/api_service.sh" status | sed -n 's/.*pid = \([0-9][0-9]*\).*/\1/p' | head -1)
installed=$(bash "$old/scripts/api_service.sh" status | grep -q 'not installed' && echo no || echo yes)
family() { echo "$1"; local c; for c in $(pgrep -P "$1" || true); do family "$c"; done; }
# the background API may have it open (it is stopped below), and so may this script and the Terminal it was started from
mine=" $$ $PPID $([ -z "$service" ] || family "$service" | tr '\n' ' ')"
busy=$(lsof -nP -FpRcn 2>/dev/null | awk -v dir="$old" -v mine="$mine" -v self=$$ '
  /^p/ { p = substr($0, 2) } /^R/ { r = substr($0, 2) } /^c/ { c = substr($0, 2) }
  /^n/ { n = substr($0, 2) "/"; if (index(n, dir "/") == 1 && r != self && !index(mine, " " p " ") && !(p in seen)) { seen[p] = 1; print "  " c " (process " p ")" } }' || true)
[ -z "$busy" ] || no "These still have the folder open. Close them and run this again:
$busy"

# ── the move ──
where="$old"
put_back() { # something failed: the background API starts again from wherever the folder is now
  [ "$installed" = no ] || bash "$where/scripts/api_service.sh" install || true
  if [ "$where" = "$old" ]; then echo "Stopped: the folder did not move. Running this again is safe." >&2
  else echo "The folder moved to $where, but a step after that failed. Show Claude the lines above." >&2; fi
}
trap put_back EXIT
[ "$installed" = no ] || bash "$old/scripts/api_service.sh" uninstall
mv "$old" "$new"
where="$new"

# full paths inside the Python environment, plain and as a web address (a space is %20 there)
if [ -d "$new/.venv" ]; then
  { grep -rlIF "$old" "$new/.venv/bin" "$new/.venv/pyvenv.cfg" || true
    find "$new/.venv/lib" -path '*/site-packages/*' \( -name '*.pth' -o -name direct_url.json \); } | sort -u | while IFS= read -r f; do
    OLD="$old" NEW="$new" perl -pi -e 'BEGIN { ($o, $n) = @ENV{qw(OLD NEW)}; ($p, $q) = map { s/ /%20/gr } $o, $n } s/\Q$o\E(?![^\/"'"'"'\s:)])/$n/g; s/\Q$p\E(?![^\/"\s])/$q/g' "$f"
  done
fi

# Claude's chats and memory, and what ~/.claude.json remembers about the folder (a copy of it is kept beside it)
[ ! -d "$chats/$(slug "$old")" ] || mv "$chats/$(slug "$old")" "$chats/$(slug "$new")"
if [ -f "$HOME/.claude.json" ] && [ -x "$new/.venv/bin/python" ]; then
  "$new/.venv/bin/python" - "$HOME/.claude.json" "$old" "$new" <<'PY'
import json, os, shutil, sys
path, old, new = sys.argv[1:]
with open(path, encoding="utf-8") as f:
    d = json.load(f)
p = d.get("projects", {})
if old in p and new not in p:
    shutil.copy2(path, path + ".before-rename")
    p[new] = p.pop(old)
    with open(path + ".new", "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)
    shutil.copymode(path, path + ".new")
    os.replace(path + ".new", path)
PY
fi

trap - EXIT
[ "$installed" = no ] || bash "$new/scripts/api_service.sh" install
echo "Done. The folder is now $new. Open Lemma.code-workspace in it, and close this Terminal window."
[ ! -d "$new/desktop/out/Lemma-darwin-arm64" ] || echo "The desktop app built from this folder still looks for the old one: run 'make desktop-app' in the new folder."
