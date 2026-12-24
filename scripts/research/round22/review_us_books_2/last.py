"""How much hangs on autumn 2026, where part of the 8-K table is in UTC; the fresh limit when those stamps are moved back five or four hours; combined book of both models."""
from base import *
a = np.load(RS / "round20/review_us_fundamentals/data/evL_a.npz", allow_pickle=True); t = pd.to_datetime(a["ta"], unit="s", utc=True).tz_convert("America/New_York"); w = t >= "2026-10-01"; print("autumn report stamps by New York hour", pd.Series(t[w].hour).value_counts().sort_index().to_dict())
z_ = np.load(H_ / "data/fd1.npz"); R = panel(); s0 = int(np.searchsorted(days, np.datetime64("2026-09-15"))); m16 = yr >= 2016
for n, nm in (("l", "live score"), ("r", "reviewer's score")):
    E = {k[4:]: z_[k] for k in z_.files if k.startswith(n + "_E_")}; q = (E["i"] >= s0) & E["ok"] & (E["sc"] > .97) & (E["mc"] >= 5e7) & (E["mc"] < 2e9); print(nm, "picks after 15 September", q.sum(), "ages", E["age"][q].tolist()); E["age"] = np.where((E["i"] >= s0) & (E["age"] >= 0), E["age"] + 1, E["age"]); print("   limit 3 would flip for", ((E["age"] == 3) & q).sum())
    for tag, keep in (("autumn dates one session older", E["age"] < 3), ("nothing bought after 15 September", (E["age"] < 3) & (E["i"] < s0))): M, I, _ = grid(R, E, keep); C = pick(M); show("  hedged, " + tag, hedged(chain(M, C), chain(I, C))[0])
x = (z_["l_hL"] + z_["r_hL"]) / 2; y = (z_["l_h0"] + z_["r_h0"]) / 2; show("half each model, fresh, hedged", x); show("half each model, as on paper, hedged", y); diff("gain", x, y)
