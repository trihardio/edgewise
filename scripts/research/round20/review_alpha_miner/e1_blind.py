"""The reviewer's blind miner without the five positioning facts (seeds 1 and 2 averaged) against the lab's code on the same cut menu; beta to the pool."""
from rv import *
P = panel(150, "none", "all"); o = {}
for kind in ("all", "new"):
    B = sum(np.load(f"data/own_{s}_{kind}_none_150.npy") for s in (1, 2)) / 2; S = scale(smooth(B), 1); o[f"own_{kind}"] = series(S, P); show(f"own {kind}, 2 bags, no positioning facts", o[f"own_{kind}"]); show("   2x cost", series(S, P, 2))
rd = lambda f: (lambda d: pd.Series(d.iloc[:, 1].to_numpy(), pd.to_datetime(d.iloc[:, 0], utc=True)))(pd.read_csv(f))  # noqa: E731
o |= {"lab_all_drop": rd("ret_lab_drop_all.csv"), "lab_new_drop": rd("ret_lab_drop_new.csv")}
pool = pd.Series(np.nanmean(np.where(P["u"][:-2] > 0, P["op"][2:] / P["op"][1:-1] - 1, np.nan), 1), D[:-2] + pd.Timedelta(days=1)); o["pool"] = pool
o = pd.DataFrame(o)["2022":"2026-11-30"]; print(o.corr().round(2).to_string()); print("beta to the pool", (o.cov()["pool"] / o["pool"].var()).round(3).to_dict())
for k in ("lab_all_drop", "lab_new_drop"): show(k, rd(f"ret_{k[:4]}drop_{k[4:7]}.csv")); print(rd(f"ret_{k[:4]}drop_{k[4:7]}.csv").index[[0, -1]])
