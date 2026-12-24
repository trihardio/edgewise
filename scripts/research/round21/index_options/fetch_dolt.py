"""Real end-of-day option quotes (bid, ask, implied vol, delta) from DoltHub's free table post-no-preference/options. One request at a time.
python fetch_dolt.py <name> <symbols,comma> <days per request> <first day> <last day> [requests this run] [pandas frequency, e.g. W-WED]
[extra SQL condition]. Default condition: |delta| 0.03 to 0.60. Prints "all done" when nothing is left, so a loop can queue it in short parts."""
import sys, json, time, urllib.parse, urllib.request
from pathlib import Path
import pandas as pd
H = Path(__file__).resolve().parent
API = "https://www.dolthub.com/api/v1alpha1/post-no-preference/options/master?q="
COLS = "date act_symbol expiration strike call_put bid ask vol delta".split()


def ask(q, tries=6):
    for n in range(tries):
        try:
            r = urllib.request.Request(API + urllib.parse.quote(q), headers={"User-Agent": "paper-research-reader"})
            d = json.loads(urllib.request.urlopen(r, timeout=150).read())
            if d["query_execution_status"] in ("Success", "RowLimit"):
                return d["rows"], d["query_execution_status"]
            print("  status", d["query_execution_status"], d["query_execution_message"][:80], flush=True)
        except Exception as e:
            print("  retry", type(e).__name__, str(e)[:60], flush=True)
        time.sleep(10 * 2 ** min(n, 3))
    raise SystemExit("gave up")


def block(days, syms):
    cond = sys.argv[8] if len(sys.argv) > 8 else "abs(delta) between 0.03 and 0.6"
    q = ("select %s from option_chain where date in (%s) and act_symbol in (%s) and "
         % (",".join(COLS), ",".join(f"'{d:%Y-%m-%d}'" for d in days), ",".join(f"'{s}'" for s in syms))) + cond
    rows, st = ask(q)
    if len(rows) >= 1000 or st == "RowLimit":  # cut at 1,000 rows: halve and ask again
        h = len(days) // 2
        assert h, "one day is over the row limit"
        return block(days[:h], syms) + block(days[h:], syms)
    return rows


if __name__ == "__main__":
    name, syms, w, a, b = sys.argv[1], sys.argv[2].split(","), int(sys.argv[3]), sys.argv[4], sys.argv[5]
    left = int(sys.argv[6]) if len(sys.argv) > 6 else 10 ** 6
    out = H / "data" / name
    out.mkdir(parents=True, exist_ok=True)
    days = pd.date_range(a, b, freq=sys.argv[7] if len(sys.argv) > 7 else "B")
    step = w
    for i in reversed(range(0, len(days), step)):
        f = out / f"{days[i]:%Y-%m-%d}.parquet"
        if f.exists():
            continue
        if left == 0:
            raise SystemExit(0)
        left -= 1
        t = time.time()
        d = pd.DataFrame(block(list(days[i:i + step]), syms), columns=COLS)
        d.to_parquet(f.with_suffix(".part"))
        f.with_suffix(".part").rename(f)
        print(f.name, len(d), d.date.nunique(), f"{time.time() - t:.0f}s", flush=True)
        time.sleep(1)
    print("all done")
