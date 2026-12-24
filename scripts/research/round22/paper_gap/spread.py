"""Were the first days bad luck inside the tested spread?  Test-style returns of 22, 23 and 24 Dec (to 07:00) from the live weights, at 00:00 prices,
without the one-off opening cost, against the book's own tested days."""
import env, sys, os
sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
from sim import run, MID, DATA
R = env.ROOT / "scripts/research"
FILES = {"flow_v2": "round19/review_flowbook/rebuilt_flow_v2_fixed.csv", "flow_machine": "round19/review_flowbook/rebuilt_flow_machine.csv",
         "ml_book": "round19/review_ml_crypto/rebuilt_book_chooser.csv", "ml_picker": "round19/review_ml_crypto/rebuilt_picker_chooser_with_december.csv",
         "miner_all": "round20/review_alpha_miner/miner_all_corrected.csv", "big_money_lean": "round20/review_insider_crypto/big_money_lean_rebuilt.csv",
         "lean_okx": None, "flow_book": None, "trend_book": None}
sys.path.insert(0, str(R / "round20")); import same as r20
FILES["lean_okx"] = "round21/more_venues/returns_lean_okx_listed.csv"
rows = []
for n, f in FILES.items():
    W = pd.read_parquet(DATA / f"w_{n}.parquet"); W.columns = [int(c) for c in W.columns]
    wait = 14400 if n in ("big_money_lean", "lean_okx") else 0
    days = [d for d in W.columns]
    r = run([MID[d] + wait for d in days], [W[d][W[d].abs() > 0] for d in days], MID[24] + 7 * 3600 - 60, fee0=False)
    day = (r.eq / r.eq.shift(1) - 1).dropna() if False else (r["eq"] / r["eq"].shift(1).fillna(1e5) - 1).iloc[1:]
    got = [round(100 * x, 2) for x in day]
    tot = 100 * (r["eq"].iloc[-1] / 1e5 - 1)
    line = dict(book=n, first=days[0], by_day=got, total=round(tot, 2))
    if f:
        q = R / f; q = q if q.exists() else q.with_name("returns_" + q.name); t = r20.load(q).dropna(); t = t[t.index >= "2024-01-01"]
        s = t.rolling(len(day)).sum().dropna() * 100
        line |= dict(tested_sd=round(100 * t.std(), 2), pct_of_tested=round(100 * (s <= tot).mean(), 1), worst=round(s.min(), 2), n=len(t), to=str(t.index[-1])[:10])
    rows.append(line)
print(pd.DataFrame(rows).to_string(index=False))
