"""Old and new coin books from one simulator each. Lean: the reviewer's account (review_coin_books_2/lib.py) with the live rule (Binance and Gate ranks added up, trades to target every day, no band). Venue Fade and Crash Net: his version tables, average against the January pick."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; V = HERE.parent / "review_coin_books_2"; sys.path.insert(0, str(V))
from lib import *
w = np.load(V / "data/w.npz"); s0 = days.get_loc(pd.Timestamp("2023-11-01")); bad = w["bad"]; W = {q: w[q].astype(float) for q in ("B", "G", "O", "BG", "Gx")}; out = {}
for cx, z in ((1., ""), (2., "_x2")):
    out["lean_old" + z] = account(ban(W["BG"], bad), 0., cx, s0=s0); out["lean_old_nolist" + z] = account(W["BG"], 0., cx, s0=s0); out["leanokx_old" + z] = account(ban(W["Gx"], bad), 0., cx, s0=s0)
    out["lean_all" + z] = roll_band(ban((W["B"] + W["G"] + W["O"]) / 3, bad), cost=cx)[0]; out["lean_two" + z] = roll_band(ban((W["BG"] + W["Gx"]) / 2, bad), cost=cx)[0]
x = pd.DataFrame(out); x.to_parquet(HERE / "data/pairs_lean.parquet"); print(x["2024-07-01":].apply(stat).to_string())
for a, f in (("lean_all", "lean_all_exchanges_all_coins"), ("lean_two", "lean_two_accounts_in_one_all_coins")): d = pd.read_csv(V / f"returns_{f}.csv", index_col=0, parse_dates=True).iloc[:, 0]; print(a, "largest gap to the reviewer's file", float((d - x[a].reindex(d.index)).abs().max()))
out = {}
for f, a, y0, start in (("vf_versions_0001", "venue", 2022, "2021-06-01"), ("cn_versions", "crash", 2021, "2020-02-01")):
    m = pd.read_parquet(HERE.parent / f"review_paper_gap/data/{f}.parquet"); m.index = m.index.tz_localize(None); m = m[start:"2026-11-30"]; one = []
    for y in range(y0, 2027): p = m[:str(y - 1)]; one.append(m.loc[str(y), (p.mean() / p.std()).fillna(-9).idxmax()])
    out[a + "_old"], out[a + "_new"] = pd.concat(one), m.mean(axis=1)[str(y0):]
y = pd.DataFrame(out); y.to_parquet(HERE / "data/pairs_events.parquet"); print(y.apply(lambda s: stat(s.dropna())).to_string())
