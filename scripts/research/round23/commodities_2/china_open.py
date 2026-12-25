"""China Ranks with only what a foreigner may trade: 12 goods before 2026, nickel and lithium carbonate since January 2026. Against 200 random sets of as many goods."""
from base import *
import cn_chain as CC
from lead import log
z = Z.cn_panel(); W = pd.read_pickle(PC / "data/cn_chain.pkl")["all", "best third"][0]; op = "SC LU NR I P A M Y TA RM OI PK NI LC".split(); rng = np.random.default_rng(9)
def go(k): v = CC.cn_scale(W[k].reindex(columns=W.columns).fillna(0), z); return live(Z.cn_run(v, z, 1)), Z.cn_run(v, z, 2)
y, y2 = go(op); log("china", "14 goods open to foreigners", y, y2); print({a: float(b) for a, b in stat(y).items()}, "2x", round(sr(y2[y.index[0]:]), 2), yearly(y))
q = [sr(go(list(rng.choice(W.columns, 14, replace=False)))[0]) for _ in range(150)]; print("random 14 of all: mean", round(np.nanmean(q), 2), "5-95%", np.nanpercentile(q, [5, 95]).round(2)); y.rename("ret").rename_axis("date").to_frame().to_parquet(H / "data/china_open.parquet")
s = pd.read_parquet(H / "data/small_40k.parquet").ret; j = pd.concat([s, y], axis=1).set_axis(["w", "c"], axis=1)["2019-08":].fillna(0); print("the pair a foreigner can hold, both at 1x:", {a: float(b) for a, b in stat(j.sum(axis=1)).items()}, "correlation", round(j.w.corr(j.c), 2), yearly(j.sum(axis=1)), "| west alone", round(sr(j.w), 2))
