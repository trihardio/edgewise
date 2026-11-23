#!/usr/bin/env bash
# Premarket gappers scanner (US stocks) and 24h gainers scanner (crypto).
#
#   ./premarket_gappers.sh            # US stocks  -> ./premarket_gappers_YYYY-MM-DD.json (New York date)
#   ./premarket_gappers.sh crypto     # crypto     -> ./crypto_gappers_YYYY-MM-DD.json    (UTC date)
#
# Data:
#   - Lists: Yahoo Finance gainers pages (stocks: /markets/stocks/gainers/, crypto: /markets/crypto/gainers/),
#     downloaded with curl and parsed in code, so prices and percentages are exactly what Yahoo shows.
#     Before the US open Yahoo's "Change %" is the premarket move against the previous close (= the gap).
#   - Catalysts: Benzinga quote pages through Claude Code's WebFetch (`claude -p`, model haiku), because
#     benzinga.com refuses plain downloads (HTTP 403). One call per name, 5 at a time. Uses your Claude plan.
#     Yahoo's /quote/{TICKER}/news/ is NOT used: it returns HTTP 503.
#
# Volume, read this: Yahoo publishes no premarket volume. Its gainers table "Volume" is a full-session volume
# (on 2026-11-23 premarket, KYMR's 1.279M equalled its 2026-11-20 session volume), and its 1-minute premarket
# bars carry volume 0. STOCK_VOLUME_MODE decides what the volume filter and field use (see below).
#
# A failed catalyst lookup gives catalyst=null, headlines=[] for that name; the scan carries on.
set -euo pipefail

MODE="${1:-stocks}"
case "$MODE" in stocks|crypto) ;; *) echo "usage: $0 [stocks|crypto]" >&2; exit 2 ;; esac

# ── settings ─────────────────────────────────────────────────────────────────
MIN_GAP_PCT="${MIN_GAP_PCT:-5}"            # stocks: premarket gap %, crypto: 24h change %
MIN_PRICE="${MIN_PRICE:-3}"                # stocks only (USD)
MIN_VOLUME="${MIN_VOLUME:-50000}"          # stocks: shares (see STOCK_VOLUME_MODE)
STOCK_VOLUME_MODE="${STOCK_VOLUME_MODE:-session}"
#   session = filter on Yahoo's last full-session volume and write it in "premarket_volume" (labelled here, not real premarket)
#   none    = no volume filter, "premarket_volume": null
CRYPTO_MIN_VOLUME_USD="${CRYPTO_MIN_VOLUME_USD:-1000000}"  # crypto: 24h volume in USD
CRYPTO_MIN_MCAP_USD="${CRYPTO_MIN_MCAP_USD:-50000000}"     # crypto: market cap in USD (drops micro-caps)
TOP_N="${TOP_N:-10}"
PARALLEL="${PARALLEL:-5}"
CATALYST_TIMEOUT="${CATALYST_TIMEOUT:-120}"  # seconds per name

UA='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
TMP="$(mktemp -d "${TMPDIR:-/tmp}/gappers.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT
command -v claude >/dev/null || { echo "claude CLI not found on PATH (needed for the Benzinga lookups)" >&2; exit 1; }
TIMEOUT_BIN="$(command -v timeout || command -v gtimeout || true)"

if [ "$MODE" = stocks ]; then
  URL="https://finance.yahoo.com/markets/stocks/gainers/?start=0&count=100"
  OUT="./premarket_gappers_$(TZ=America/New_York date +%F).json"
else
  URL="https://finance.yahoo.com/markets/crypto/gainers/?start=0&count=100"
  OUT="./crypto_gappers_$(date -u +%F).json"
fi

# ── 1. list ──────────────────────────────────────────────────────────────────
code="$(curl -s -L -m 30 -A "$UA" -o "$TMP/page.html" -w '%{http_code}' "$URL" || true)"
[ "$code" = 200 ] || { echo "Yahoo gainers page returned HTTP ${code:-no response}: $URL" >&2; exit 1; }

MODE="$MODE" MIN_GAP_PCT="$MIN_GAP_PCT" MIN_PRICE="$MIN_PRICE" MIN_VOLUME="$MIN_VOLUME" \
STOCK_VOLUME_MODE="$STOCK_VOLUME_MODE" CRYPTO_MIN_VOLUME_USD="$CRYPTO_MIN_VOLUME_USD" \
CRYPTO_MIN_MCAP_USD="$CRYPTO_MIN_MCAP_USD" TOP_N="$TOP_N" \
python3 - "$TMP/page.html" "$TMP/picks.json" <<'PY'
import html, json, os, re, sys
src, dst = sys.argv[1], sys.argv[2]
mode = os.environ['MODE']
s = open(src, encoding='utf-8', errors='replace').read()

def num(text):
    """'1.279M' -> 1279000.0, '852,460' -> 852460.0, '--' -> None"""
    t = text.strip().replace(',', '')
    m = re.fullmatch(r'([+-]?\d+(?:\.\d+)?)([KMBT]?)', t)
    if not m:
        return None
    return float(m.group(1)) * {'': 1, 'K': 1e3, 'M': 1e6, 'B': 1e9, 'T': 1e12}[m.group(2)]

tbody = s[s.find('<tbody'):s.find('</tbody>')]
if not tbody:
    sys.exit('No table on the Yahoo page: the layout may have changed.')
rows = []
for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', tbody, re.S):
    cells = {}
    for attrs, inner in re.findall(r'<td([^>]*)>(.*?)</td>', tr, re.S):
        key = re.search(r'data-testid-cell="([^"]+)"', attrs)
        if key:
            cells[key.group(1)] = inner
    if 'ticker' not in cells:
        continue
    stream = dict(re.findall(r'data-field="(\w+)"[^>]*?data-value="([^"]*)"', tr))
    text = lambda k: html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', cells.get(k, '')))).strip()
    chg = float(stream['fulldayChangePercent']) if stream.get('fulldayChangePercent') else num(text('full_day_change_percent').rstrip('%'))
    # The price cell only shows Yahoo's rounded text (crypto "0.03"); the exact price follows from the exact
    # change and change % it carries: price = change * (1 + 100 / change%). Rounded text is the fallback.
    absolute = float(stream['fulldayChange']) if stream.get('fulldayChange') else None
    price = absolute * (1 + 100 / chg) if absolute is not None and chg else num(text('full_day_price').split(' ')[0])
    rows.append({
        'symbol': text('ticker'), 'price': price, 'change_pct': chg,
        'volume': num(text('dayvolume')), 'mcap': num(text('intradaymarketcap')),
    })
if not rows:
    sys.exit('Parsed 0 rows from the Yahoo page: the layout may have changed.')

states = re.findall(r'marketState\\?":\\?"(\w+)', s)
state = max(set(states), key=states.count) if states else 'UNKNOWN'

if mode == 'stocks':
    vol_mode = os.environ['STOCK_VOLUME_MODE']
    keep = [r for r in rows if r['change_pct'] is not None and r['change_pct'] > float(os.environ['MIN_GAP_PCT'])
            and r['price'] is not None and r['price'] > float(os.environ['MIN_PRICE'])
            and (vol_mode == 'none' or (r['volume'] or 0) > float(os.environ['MIN_VOLUME']))]
else:
    keep = [r for r in rows if r['change_pct'] is not None and r['change_pct'] > float(os.environ['MIN_GAP_PCT'])
            and (r['volume'] or 0) > float(os.environ['CRYPTO_MIN_VOLUME_USD'])
            and (r['mcap'] or 0) > float(os.environ['CRYPTO_MIN_MCAP_USD'])]
keep.sort(key=lambda r: r['change_pct'], reverse=True)
keep = keep[:int(os.environ['TOP_N'])]
json.dump({'market_state': state, 'parsed': len(rows), 'picks': keep}, open(dst, 'w'))
print(f'{len(rows)} rows parsed, {len(keep)} pass the filters (Yahoo market state: {state})', file=sys.stderr)
PY

if [ "$MODE" = stocks ]; then
  state="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["market_state"])' "$TMP/picks.json")"
  case "$state" in PRE|PREPRE) ;; *) echo "Note: Yahoo market state is $state, not PRE: 'gap %' is the move against the previous close at this moment, not a premarket gap." >&2 ;; esac
fi

# ── 2. catalysts (Benzinga via WebFetch), failures become null ───────────────
python3 -c 'import json,sys; [print(r["symbol"]) for r in json.load(open(sys.argv[1]))["picks"]]' "$TMP/picks.json" > "$TMP/symbols.txt"

lookup() {
  local sym="$1" what page out
  if [ "$MODE" = stocks ]; then
    page="$sym"; what="$sym stock"
  else
    page="$(printf '%s' "${sym%-USD}" | sed -E 's/[0-9]+$//')-USD"   # Yahoo's BULLA36769-USD -> Benzinga's BULLA-USD
    what="${page%-USD} crypto"
  fi
  local prompt="Use the WebFetch tool once on https://www.benzinga.com/quote/${page} with this exact prompt: \"What recent news or catalyst is driving ${what} today? Return a one-sentence summary, then up to 2 recent headlines verbatim. Just the data — no commentary.\"
Then reply with ONLY one JSON object and nothing else: {\"catalyst\": \"<the one-sentence summary>\", \"headlines\": [\"<headline copied verbatim>\"]} with at most 2 headlines.
If WebFetch fails, or the page has no recent news for ${page}, reply exactly: {\"catalyst\": null, \"headlines\": []}"
  out="$TMP/cat_$(printf '%s' "$sym" | tr -c 'A-Za-z0-9._-' _).json"
  ${TIMEOUT_BIN:+$TIMEOUT_BIN "$CATALYST_TIMEOUT"} claude -p "$prompt" --model haiku --output-format json \
    --allowedTools "WebFetch(domain:www.benzinga.com)" --max-turns 4 > "$out" 2>/dev/null || true
}
export -f lookup
export MODE TMP TIMEOUT_BIN CATALYST_TIMEOUT
if [ -s "$TMP/symbols.txt" ]; then
  echo "Looking up catalysts for $(wc -l < "$TMP/symbols.txt" | tr -d ' ') names on Benzinga ($PARALLEL at a time)..." >&2
  tr '\n' '\0' < "$TMP/symbols.txt" | xargs -0 -n 1 -P "$PARALLEL" bash -c 'lookup "$1"' _
fi

# ── 3. save + summary ────────────────────────────────────────────────────────
MODE="$MODE" STOCK_VOLUME_MODE="$STOCK_VOLUME_MODE" python3 - "$TMP" "$OUT" <<'PY'
import datetime, json, os, re, sys
tmp, out = sys.argv[1], sys.argv[2]
mode = os.environ['MODE']
picks = json.load(open(os.path.join(tmp, 'picks.json')))['picks']

def catalyst(sym):
    path = os.path.join(tmp, 'cat_' + re.sub(r'[^A-Za-z0-9._-]', '_', sym) + '.json')
    try:
        text = json.load(open(path)).get('result') or ''
        obj = json.loads(re.search(r'\{.*\}', text, re.S).group(0))
        cat = obj.get('catalyst')
        cat = cat.strip() if isinstance(cat, str) and cat.strip() else None
        heads = [h.strip() for h in obj.get('headlines') or [] if isinstance(h, str) and h.strip()][:2]
        return cat, heads
    except Exception:
        return None, []

gappers = []
for i, r in enumerate(picks, 1):
    cat, heads = catalyst(r['symbol'])
    row = {'rank': i, 'symbol': r['symbol'], 'price': float(f"{r['price']:.6g}") if r['price'] < 1 else round(r['price'], 2)}
    if mode == 'stocks':
        row['gap_pct'] = round(r['change_pct'], 2)
        row['premarket_volume'] = None if os.environ['STOCK_VOLUME_MODE'] == 'none' else (int(r['volume']) if r['volume'] is not None else None)
    else:
        row['change_24h_pct'] = round(r['change_pct'], 2)
        row['volume_24h_usd'] = int(r['volume']) if r['volume'] is not None else None
        row['market_cap_usd'] = int(r['mcap']) if r['mcap'] is not None else None
    row['catalyst'] = cat
    row['headlines'] = heads
    gappers.append(row)

doc = {'scanned_at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), 'gappers': gappers}
with open(out, 'w') as f:
    json.dump(doc, f, indent=2, ensure_ascii=False)
    f.write('\n')

key = 'gap_pct' if mode == 'stocks' else 'change_24h_pct'
top = ', '.join(f"{g['symbol']} ({g[key]:g}%) — {g['catalyst'] or 'no catalyst found'}" for g in gappers[:3])
label = 'Premarket Gappers' if mode == 'stocks' else 'Crypto Gainers (24h)'
print(f"{label}: {len(gappers)} names. Top: {top}" if gappers else f"{label}: 0 names pass the filters.")
print(f"Saved {out}", file=sys.stderr)
PY
