#!/usr/bin/env bash
# Keeps `make api` (:8000) running as a macOS launchd agent: it starts at login, comes back within ~10 s when it stops,
# and does not depend on VS Code or a Claude tab, so the Lemma tab finds the API whenever it opens or reloads.
# Usage: scripts/api_service.sh install | uninstall | status
set -euo pipefail

label=com.lemma.api
former=com.edgewise.api  # its label until 2026-12-24: an agent installed before then is replaced
plist="$HOME/Library/LaunchAgents/$label.plist"
log="$HOME/Library/Logs/lemma-api.log"
repo="$(cd "$(dirname "$0")/.." && pwd)"
domain="gui/$(id -u)"
# macOS lets a launchd job read ~/Documents only when its program has Full Disk Access. /usr/bin/make is a shim that
# hands over to this binary, so this is the one launchd starts and the one Rassam grants (D-158).
make_bin="$(xcrun -f make 2>/dev/null || echo /usr/bin/make)"

stop() {
  local l
  for l in "$former" "$label"; do
    launchctl bootout "$domain/$l" 2>/dev/null || true
    # bootout returns before the job is gone; bootstrapping too early fails with "Input/output error".
    for _ in $(seq 50); do launchctl print "$domain/$l" >/dev/null 2>&1 || break; sleep 0.2; done
  done
  rm -f "$HOME/Library/LaunchAgents/$former.plist"
}

case "${1:-status}" in
  install)
    mkdir -p "$(dirname "$plist")" "$(dirname "$log")"
    # PATH comes from the shell that installs, so the API finds `claude` and node as it does under `make api`.
    cat >"$plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$label</string>
  <key>ProgramArguments</key>
  <array><string>$make_bin</string><string>-C</string><string>$repo</string><string>api</string></array>
  <key>WorkingDirectory</key><string>$repo</string>
  <key>EnvironmentVariables</key>
  <dict><key>PATH</key><string>$PATH</string></dict>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>StandardOutPath</key><string>$log</string>
  <key>StandardErrorPath</key><string>$log</string>
</dict>
</plist>
EOF
    plutil -lint "$plist" >/dev/null
    stop
    launchctl bootstrap "$domain" "$plist"
    echo "API agent $label installed: starts at login, restarts when it stops. Log: $log"
    echo "Needs Full Disk Access for $make_bin (System Settings > Privacy & Security); it starts within 10 s of the grant."
    ;;
  uninstall)
    stop
    rm -f "$plist"
    echo "API agent $label removed; the API on :8000 is stopped."
    ;;
  status)
    for l in "$label" "$former"; do
      launchctl print "$domain/$l" 2>/dev/null | grep -E "^\s*(state|pid|last exit code) =" && exit 0
    done
    echo "$label is not installed"
    ;;
  *)
    echo "usage: $0 install | uninstall | status" >&2
    exit 2
    ;;
esac
