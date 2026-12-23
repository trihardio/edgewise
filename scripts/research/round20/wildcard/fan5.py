"""Kick-off short sized by the expected fall. Each January a small linear model learns, from all earlier matches, how far a token falls after kick-off; only trades whose expected fall beats the cost are taken."""
import sys
sys.argv = ["fan4.py"]; from fan4 import *   # Z (all events with modelled net), S (shortable events with real prints), helpers
Z = Z.sort_values("h0").reset_index(drop=True); KN = ["ucl", "ucl_ko", "uel", "big", "cup", "league", "f1"]
Z["mem"] = Z.groupby("tok").r6.transform(lambda x: x.shift(1).rolling(12, min_periods=4).mean()).fillna(-.01); allm = Z.groupby("h0").r6.mean().shift(1).rolling(60, min_periods=20).mean(); Z["mem_all"] = Z.h0.map(allm).fillna(-.01)
X = np.column_stack([(Z.kind == k).astype(float) for k in KN] + [Z.ru24.clip(-.3, .3), Z.ru72.clip(-.4, .4), Z.ru72.clip(0, .4) * Z.kind.str.startswith("ucl"), Z.vr.clip(-2, 3), Z.dv, (Z.get("ha") == "home").astype(float), Z.mem.clip(-.05, .05), Z.mem_all.clip(-.05, .05)])
y = Z.h0.dt.year.values; Z["cost"] = [side[t].values[i] + side[t].values[i + 6] + BOR / 4 for t, i in zip(Z.tok, Z.i)]; TR = ~Z.kind.eq("friendly").values
for b in (6, 24):
    Z[f"pred{b}"] = np.nan; t = (-Z[f"u{b}"]).clip(-.15, .2).values
    for k in range(2022, 2027):
        tr = (y < k) & TR; mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-6; A_ = (X - mu) / sd; w = np.linalg.solve(A_[tr].T @ A_[tr] + 100 * np.eye(X.shape[1]), A_[tr].T @ (t[tr] - t[tr].mean())); Z.loc[y == k, f"pred{b}"] = (t[tr].mean() + A_ @ w)[y == k]
key = ["tok", "h0"]; T_ = S.merge(Z[key + ["pred6", "pred24", "cost", "mem"]], on=key, how="left"); print("events", len(T_), "with prints", T_.t6.notna().sum())
for b in (6, 24):
    o_ = Z[Z[f"pred{b}"].notna()]; e = o_[f"pred{b}"] - o_.cost; print(f"{b} h, out of sample, all clubs, by expected net:", {str(k): (round(100 * v[0], 2), int(v[1])) for k, v in o_.groupby(pd.cut(e, [-1, -.01, 0, .005, .01, .02, .04, 1]), observed=True)[f"n{b}"].agg(["mean", "size"]).iterrows()} if False else o_.groupby(pd.cut(e, [-1, -.01, 0, .005, .01, .02, .04, 1]), observed=True)[f"n{b}"].agg(["mean", "size"]).round(4).to_dict("index"))
def edge_book(X_, b, thr, col, w=.25, prop=False):
    e = X_[f"pred{b}"] - X_.cost; q = X_[(e > thr) & X_[col].notna()].copy(); q["w"] = np.clip((e[q.index] + 0) / .02, .3, 2) * w if prop else w; d = q.h0.dt.tz_localize(None).dt.floor("D"); g = q.groupby(d).w.transform("sum"); cap = .5 if b == 24 else 1.
    return (q[col] * q.w * np.minimum(1, cap / g)).groupby(d).sum().reindex(du.tz_localize(None)).fillna(0), q
opts = [(b, thr, p) for b in (6, 24) for thr in (-.002, 0, .003, .006, .01, .02) for p in (False, True)]; paper = {c: edge_book(Z, c[0], c[1], f"n{c[0]}", prop=c[2])[0] for c in opts}; real = {c: edge_book(T_, c[0], c[1], f"t{c[0]}", prop=c[2])[0] for c in opts}
for c in opts[::2] + opts[1::2]: print(c, "paper 22-23", st(paper[c]["2022":"2023"]), "| real prints 24-26", st(real[c]["2024-01-19":]), yrs(real[c]["2024-01-19":]), "n", len(edge_book(T_, c[0], c[1], f"t{c[0]}", prop=c[2])[1]))
def chain5(src, how):
    out = []
    for k in (2024, 2025, 2026):
        s = {c: (lambda r: r.mean() / (r.std() + 1e-9))(paper[c]["2022":str(k - 1)]) for c in opts}; top = sorted(s, key=s.get)[::-1][:how]; r = sum(src[c] for c in top) / how; out.append(r[r.index.year == k])
        if how == 1: print(k, "chosen", top)
    return pd.concat(out)["2024-01-19":]
for K_ in (1, 4): r = chain5(real, K_); print(f"ROLLING model, top {K_}:", st(r), yrs(r))
r = chain5(real, 4); pd.DataFrame(dict(date=r.index.strftime("%Y-%m-%d"), ret=r.values)).to_csv(Path(__file__).parent / "returns_kickoff_short_model.csv", index=False)
T_.to_parquet(D / "fan_T.parquet"); Z.to_parquet(D / "fan_Z.parquet")
