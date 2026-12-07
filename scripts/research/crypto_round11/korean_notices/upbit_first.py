"""Cross-check: first Upbit KRW candle of every live KRW market against the KRW listing notices (no price is used).

Public quotation API, default client identity, about 4 requests a second:
  https://api.upbit.com/v1/market/all                      live markets (delisted markets are missing)
  https://api.upbit.com/v1/candles/months?market=&count=200 first month of the market's life
  https://api.upbit.com/v1/candles/days?market=&to=&count=31 first day inside that month
Saved: data/cache/round11_korean_notices/upbit_first_krw.json; result: upbit_first_check.csv / .json.
A market counts as matched when a LIST_KRW notice for the ticker falls 0 to 30 days before its first KRW day (KST)
or on that day.
"""
import json
import sys
import time
import urllib.request
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import events  # noqa: E402

F = events.ROOT / "data" / "cache" / "round11_korean_notices" / "upbit_first_krw.json"


def get(url: str):
    for k in range(3):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                j = json.loads(r.read())
            time.sleep(0.25)
            return j
        except urllib.error.HTTPError as ex:
            if ex.code != 429 or k == 2:
                raise
            time.sleep(10)


def fetch() -> dict:
    have = json.loads(F.read_text()) if F.exists() else {}
    mk = [m["market"] for m in get("https://api.upbit.com/v1/market/all?isDetails=false") if m["market"].startswith("KRW-")]
    for m in mk:
        if m in have:
            continue
        mo = get(f"https://api.upbit.com/v1/candles/months?market={m}&count=200")
        assert isinstance(mo, list) and mo, (m, str(mo)[:200])
        first_month = min(x["candle_date_time_kst"] for x in mo)
        nxt = (pd.Timestamp(first_month[:10]) + pd.offsets.MonthBegin(1)).strftime("%Y-%m-%dT00:00:00")
        dy = get(f"https://api.upbit.com/v1/candles/days?market={m}&to={nxt}%2B09:00&count=31")
        assert isinstance(dy, list) and dy, (m, str(dy)[:200])
        have[m] = dict(first_month=first_month[:10], first_day=min(x["candle_date_time_kst"] for x in dy)[:10], n_months=len(mo))
        F.parent.mkdir(parents=True, exist_ok=True)
        F.write_text(json.dumps(have, indent=0))
    return have


def main():
    have = fetch()
    e = pd.read_csv(events.OUT / "events.csv", parse_dates=["t"])
    ls = e[(e.type == "LIST_KRW") & e.ticker.notna()]
    rows = []
    for m, v in have.items():
        tk = m[4:]
        d = pd.Timestamp(v["first_day"], tz="Asia/Seoul")
        n = ls[ls.ticker == tk]
        lag = [(d - t.tz_convert("Asia/Seoul").normalize()).days for t in n.t]
        ok = [x for x in lag if 0 <= x <= 30]
        rows.append(dict(market=m, first_day=v["first_day"], notice=bool(ok), lag_days=min(ok) if ok else None,
                         any_notice=len(n) > 0))
    R = pd.DataFrame(rows).sort_values("first_day")
    R["year"] = R.first_day.str[:4]
    R.to_csv(events.OUT / "upbit_first_check.csv", index=False)
    s = R[R.first_day >= "2018-01-01"].groupby("year").agg(markets=("market", "size"), with_notice=("notice", "sum")).reset_index()
    out = dict(live_krw_markets=len(R), first_before_2018=int((R.first_day < "2018-01-01").sum()), by_year=s.to_dict("records"),
               missing_2022_on=R[(R.first_day >= "2022-01-01") & ~R.notice].market.tolist(),
               lag_days_median=float(R.lag_days.median()))
    (events.OUT / "upbit_first_check.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out)[:3000])


if __name__ == "__main__":
    main()
