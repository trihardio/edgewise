"""Claims 1 and 2 rebuilt."""
from lib import *
s0 = days.get_loc(pd.Timestamp("2023-10-15")); W = {}
for e in "BGO": W[e] = all243(facts(e), s0); print(e, "first day with a book", days[np.flatnonzero(np.abs(W[e]).sum(1))[0]].date(), "coins a day", round(float((np.abs(W[e][-600:]) > 0).sum(1).mean()), 1), flush=True)
fb, fg = facts("B"), facts("G"); W["BG"] = all243({q: rk(fb[q] + fg[q]) for q in fb}, s0)
import json
LAB = RS / "round21/more_venues/data"; live = json.loads((LAB / "lists/okx.json").read_text()); live = live.get("data", live) if isinstance(live, dict) else live
now = {x["instId"].split("-")[0]: int(x["listTime"]) for x in live if x["instId"].endswith("-USDT-SWAP")}; on = np.zeros((n, k), bool); ms = (days + pd.Timedelta(hours=4)).as_unit("ms").asi8
for j, c in enumerate(C):                                      # OKX's list of the day: first and last stamp of its own funding archive, or listed today since listTime
    s = re.sub(r"^1(?:000)+", "", c[:-4]); p = RS / f"round20/carry/data/okx_fund/{s}.parquet"; a = b = None
    if p.exists(): t = pd.read_parquet(p, columns=["funding_time"]).funding_time.astype("int64"); a, b = int(t.min()), int(t.max())
    if s in now: b = 2 ** 62; a = now[s] if a is None else a
    if a is not None: on[:, j] = (ms >= a) & (ms <= b)
print("members on OKX", {y: round(float((on & M)[days.year == y].sum() / M[days.year == y].sum()), 2) for y in (2024, 2025, 2026)})
W["Gx"] = all243(facts("G", on), s0); fl = flags(); bad = fl[0] | fl[1]; print("flagged coin-days among members since April 2024: loan", int((fl[0] & M)[days >= "2024-04-01"].sum()), "unlock", int((fl[1] & M)[days >= "2024-04-01"].sum()))
np.savez_compressed(H / "data/w.npz", bad=bad, on=on, **{q: v.astype("float32") for q, v in W.items()})
sets = {"Lean All Exchanges": (W["B"] + W["G"] + W["O"]) / 3, "Both live lean accounts": (W["BG"] + W["Gx"]) / 2}
for name, w in sets.items():
    x, p, X = roll_band(ban(w, bad)); print("\n==", name, "band by half year", p); print("rolling", stat(x)); x.rename("ret").rename_axis("date").to_csv(H / f"data/mine_{name.replace(' ', '_')}.csv")
    for b in BANDS: print("  band", b, stat(X[b]["2024-07-01":]))
    print("  2x costs", stat(roll_band(ban(w, bad), cost=2.)[0])); print("  no list", stat(roll_band(w)[0]))
