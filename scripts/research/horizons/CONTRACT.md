# The two data shapes everything here shares

## 1. Fitted file: `config/horizons/<name>.json` (markets.json, idx_stock.json, coin.json)
```
{"fitted": "2026-12-24", "families": {"<family>": {"spans": {"1d": {
   "h": 1, "mix": [0.9, 0, "all"], "k": 40,
   "z": [5 numbers],            family quantiles (10, 25, 50, 75, 90%) of move / sigma, all finished outcomes
   "up": 0.53,                  family share of up moves
   "signals": ["r1m", ...], "mu": [...], "sd": [...], "coef": [intercept, ...],
   "range_ok": true, "direction_ok": false,      the pass marks in PREREG.md
   "record": {"held80": 79.8, "forecasts": 9000, "periods": 170, "from": "2013-01", "to": "2026-12",
              "hit": 53.1, "hit_base": 52.9}     percent; test period only; periods = non-overlapping ones
}, ...}}}}
```
## 2. What the app serves
`GET /api/horizons?group=idx|crypto|world` gives `{"group", "made_at", "items": [Horizons, ...]}`. Stock analysis and coin analysis
carry the same object under `horizons` (or null).
```
Horizons = {
  "symbol": "IDX:COMPOSITE", "name": "IHSG (Indonesia)", "as_of": "2026-12-23", "price": 5400.1,
  "past": [[unix seconds, close], ...],      the last 250 closes (365 for crypto)
  "unit": "pct" | "bp",          bp: `price` and the bounds are a yield in percent
  "verdict": "one or two plain sentences",
  "rows": [{"span": "1w", "label": "1 week", "until": "2026-12-31",
            "lo80": n, "lo50": n, "mid": n, "hi50": n, "hi80": n,      price levels
            "p_up": 0.55, "base_up": 0.54,                             shares, 0 to 1
            "call": "up" | "down" | null,                              only where direction_ok
            "edge": false, "range_ok": true, "judge": "ok" | "few",    few: under 10 non-overlapping test periods
            "base_ok": true | false | null,      the past share beat 50/50 on the test; null: not measured
            "record": {as above} | null, "note": "plain sentence or empty"}],
  "method": "plain text for the Info button", "source": "vault path"}
```
**Changed 2026-12-24:** a fitted span may carry `"plain": true` (about one separate past period): the range is then volatility alone,
centred on today's price, and the served row has `p_up` and `base_up` null. The page shows no chance for that row.
The bounds are for the close ON the date in `until`, not for every day until then: never write "stays between".
A span without enough history is left out of `rows`; the page must cope with 1 to 6 rows.
Words on the screen where there is no direction edge: "No measured direction edge: the chance shown is how often it rose before."
