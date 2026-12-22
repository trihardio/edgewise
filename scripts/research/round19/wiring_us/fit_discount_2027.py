"""Fit Discount Snapback's four forecasts for 2027 with the lab's own procedure, and save them for `edgewise.forwardtest.us_discount`.

The lab refits every January on earlier data (cef_model.py, cef_up.py) but stopped at 2026. This runs the same code with y = 2027 on
data to 2026-12-21 and writes plain arrays, because LightGBM is not in the project's .venv. It also saves the lab's facts and forecasts
for the parity checks. Run: python heavy.py ../../../.venv/bin/python wiring_us/fit_discount_2027.py <folder for the check data>
"""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "wildcard"))
from cef_up import *  # noqa: E402,F403  (the lab's panel, cost estimate, LightGBM)

OUT = HERE.parents[3] / "config/round19"; CHECK = pathlib.Path(sys.argv[1])
src = open(M.__file__).read().split('if __name__ == "__main__":')[1]; body = "\n".join(l[4:] for l in src.splitlines() if l.strip()); body = body.split("for y in range(2003, 2027):")[0]
g = dict(vars(M)); exec(body, g); L, feat, d, Q = g["L"], g["feat"], g["d"], g["Q"]
Y27 = pd.Timestamp(2027, 1, 1) - pd.Timedelta(days=20); save, last = {}, L[d >= "2025-01-01"][feat]; P = pd.DataFrame(index=last.index)
for t in ("C5", "C10"):
    w0 = (d < Y27) & L[t].notna().to_numpy(); xm, sd = Q[w0].mean(0), Q[w0].std(0) + 1e-9; Z1 = (Q[w0] - xm) / sd; yy = L[t].to_numpy()[w0].clip(-.1, .1); w = np.linalg.solve(Z1.T @ Z1 + 1e-2 * w0.sum() * np.eye(len(feat)), Z1.T @ yy)
    P["lin" + t] = ((last.to_numpy() - xm) / sd) @ w; save |= {f"lin_{t}_mean": xm, f"lin_{t}_sd": sd, f"lin_{t}_w": w}; del Z1
    tr = w0 & d.dayofweek.isin([1, 3])
    b = lgb.train(dict(objective="regression", learning_rate=.04, num_leaves=15, min_data_in_leaf=300, feature_fraction=.4, bagging_fraction=.6, bagging_freq=1, lambda_l2=10, max_bin=63, num_threads=2, verbose=-1), lgb.Dataset(L.loc[tr, feat], L.loc[tr, t].clip(-.08, .08)), 250)
    P["lgb" + t] = b.predict(last); n = [[] for _ in range(5)]; roots = []
    for tree in b.dump_model()["tree_info"]:
        roots.append(len(n[0])); todo = [(tree["tree_structure"], None, 0)]
        while todo:                                        # one flat list of nodes; a leaf points at itself
            x, up, side = todo.pop(); i = len(n[0])
            if up is not None: n[2 + side][up] = i
            leaf = "leaf_value" in x; assert leaf or x["decision_type"] == "<="
            for a, v in zip(n, (0 if leaf else x["split_feature"], np.inf if leaf else x["threshold"], i, i, x["leaf_value"] if leaf else 0.)): a.append(v)
            if not leaf: todo += [(x["left_child"], i, 0), (x["right_child"], i, 1)]
    save |= {f"lgb_{t}_{k}": np.array(v) for k, v in zip(("feature", "cut", "left", "right", "value"), n)} | {f"lgb_{t}_roots": np.array(roots)}
P["mix"] = P.sum(axis=1) / 4 * 1.2
np.savez_compressed(OUT / "us_discount_2027.npz", facts=np.array(feat), **save)
(OUT / "us_discount_funds.json").write_text(json.dumps(sorted(C.columns)), encoding="utf-8")
last.join(P).to_pickle(CHECK / "lab_facts.pkl"); pd.to_pickle({"ok": ok.loc["2025":], "sp": pd.DataFrame(SP, idx, C.columns).loc["2025":]}, CHECK / "lab_ok.pkl")
print("rows", int(w0.sum()), "last label day", d[w0].max().date(), "facts", len(feat), "file", (OUT / "us_discount_2027.npz").stat().st_size)
B = pd.read_pickle(yh.H / "cef_up.pkl"); h = B[B.index.year < 2027]; print("January pick for 2027:", (h.mean() / h.std()).idxmax())
