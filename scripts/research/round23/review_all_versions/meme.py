"""Flow Machine and Miner All with memecoins at 1.05% a side (round 22's list), old and new form."""
import sys
from mx import *
import fm
for p in ("scripts/research/round22/coin_books_2",): sys.path.insert(0, str(ROOT / p))
import sim
side = lambda cs: sim.sides(list(cs))
V = base(files); P, _ = yearly(V); s = side(cols); print("miner memecoins", int((s > .01).sum()), "of", len(cols))
a, b = acct(V, P, side=s), acct(V, THREE, side=s); print("miner live", stats(a.ret)); print("miner three", stats(b.ret)); print("gain", round((b.ret - a.ret).mean() * 36500, 2), weekly_t(b.ret - a.ret))
s = side(fm.cols); fm.SIDE = s; print("flow memecoins", int((s > .01).sum()), "of", len(fm.cols)); tr = fm.trend()
T = pd.read_parquet(ROOT / "scripts/research/round19/flowbook/data/T_blind_t2.parquet"); T.columns = [c[8:] for c in T]; T = T.reindex(index=fm.idx, columns=fm.cols).fillna(0).astype(float); L = fm.layers(T, tr)
pick = {2022: "trend", 2023: "trend", 2024: "trend+vt", 2025: "trend+vt", 2026: "trend"}
def chain(o):
    w = np.zeros(T.shape)
    for y in o: i, j = (fm.idx.searchsorted(pd.Timestamp(f"{v}-01-01", tz="UTC")) - 1 for v in (y, y + 1)); w[i:None if y == 2026 else j] = L[o[y]].to_numpy()[i:None if y == 2026 else j]
    return w, {y: fm.BAND[k] for y, k in o.items()}
w1, b1 = chain(pick); w2, b2 = chain({y: "trend" if k == "trend+vt" else "trend+vt" for y, k in pick.items()})
a, b = fm.account([w1], [b1], side=s), fm.account([w1, w2], [b1, b2], side=s); print("flow live", stats(a.ret)); print("flow two", stats(b.ret)); print("gain", round((b.ret - a.ret).mean() * 36500, 2), weekly_t(b.ret - a.ret))
sv = lambda n, r: r.rename("ret").rename_axis("date").tz_localize(None).to_csv(HERE / f"returns_{n}.csv", float_format="%.8f")
sv("flow_machine_two_layers_corrected", b.ret); sv("flow_machine_live_same_costs", a.ret)
sv("miner_all_three_bands_corrected", acct(V, THREE, side=side(cols)).ret); sv("miner_all_live_same_costs", acct(V, P, side=side(cols)).ret)
k = 2.; q = fm.account([w1, w2], [b1, b2], side=s, cmult=2.); print("flow two 2x", stats(q.ret)); print("miner three 2x", stats(acct(V, THREE, side=side(cols), k=2.).ret))
