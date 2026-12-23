"""Borrow fee as a function of facts that exist in the panel, fitted on IBKR's fees of 2026-12-23. -> data/fee_model.pkl. Prints how well it ranks and averages out of sample."""
from base import *
import pickle
def facts(e): return pd.DataFrame({"mc": np.log(e.mc.clip(1e6)), "p": np.log(e.p.clip(.05)), "sd": e.sd60, "m126": e.m126, "m21": e.m21, "to": np.log((e.dv20 / e.mc).clip(1e-6, 10)), "hi": e.hi52, "age": e.age})
def design(e):
    x = facts(e).astype(float); x = x.fillna(pd.Series({"mc": 20., "p": 2.5, "sd": .04, "m126": 0., "m21": 0., "to": np.log(.005), "hi": -.2, "age": 1500.})); x["age"] = np.log(x.age.clip(5)); x["sd"] = x.sd.clip(.005, .25); x["m126"] = x.m126.clip(-2.5, 2.5); x["m21"] = x.m21.clip(-1.5, 1.5); x["hi"] = x.hi.clip(-3, 0); x["neg"] = x.m126.clip(upper=0)
    c = pd.Series({"mc": 20., "p": 2.5, "sd": .04, "to": -5.3, "age": 7.}); z = x - c.reindex(x.columns).fillna(0); n = list(z.columns); v = [np.ones(len(z))] + [z[a].values for a in n] + [z[a].values * z[b].values for i, a in enumerate(n) for b in n[i:]]; return np.column_stack(v)
def fit(X, y, lam=30.):
    s = X.std(0) + 1e-9; A = X / s; return np.linalg.solve(A.T @ A + lam * np.diag((s > 1e-6).astype(float)), A.T @ y) / s
def charge(e, model):
    """yearly fee (fraction) for each row: the average fee today of stocks this model ranks alike"""
    c, lv, mn = model; return mn[np.digitize(design(e) @ c, lv)] / 100
FIRST = None
def first_print():
    global FIRST
    if FIRST is None: FIRST = np.array([(np.flatnonzero(np.isfinite(np.array(P[:, j]))) if SRC[j] else [0])[:1] for j in range(N)], dtype=object); FIRST = np.array([int(x[0]) if len(x) else 0 for x in FIRST])
    return FIRST
if __name__ == "__main__":
    b = pd.read_csv(W / "borrow/usa_2026-12-23.txt", sep="|", skiprows=1, dtype=str); b.columns = [c.strip("#") for c in b.columns]; b = b[b.CUR == "USD"]; b["fee"] = pd.to_numeric(b.FEERATE, errors="coerce"); b["sym"] = b.SYM.str.replace(" ", "-"); fx = b.dropna(subset=["fee"]).drop_duplicates("sym").set_index("sym").fee
    j = np.flatnonzero((LAST >= T - 3) & (SRC == 1)); e = features(pd.DataFrame({"j": j, "k": T - 1}), hs=(1,)); e["age"] = np.minimum(e.k.values - first_print()[e.j.values], 1500); e["fee"] = pd.Series(YS[e.j.values]).map(fx).values; e = e[e.fee.notna() & e.mc.notna() & (e.mc > 3e7) & (e.p > 1)].reset_index(drop=True); X = design(e); y = np.log(e.fee.clip(.1, 150)).values; rng = np.random.default_rng(0); fo = rng.integers(0, 5, len(e))
    pr = np.zeros(len(e))
    for i in range(5): pr[fo == i] = X[fo == i] @ fit(X[fo != i], y[fo != i])
    e["pr"] = pr; e["b"] = pd.qcut(e.pr, 10); t = e.groupby("b", observed=True).agg(n=("fee", "size"), pred=("pr", "median"), mean=("fee", "mean"), med=("fee", "median"), q90=("fee", lambda x: x.quantile(.9))); print(t.round(2).to_string()); print("rank corr", round(e.pr.corr(e.fee, method="spearman"), 2))
    q = e[(e.p >= 3) & (e.mc >= 1e8)]; print("p>=3 mc>=100m", len(q), "mean", q.fee.mean().round(2)); lv = np.quantile(e.pr, np.linspace(0, 1, 11)[1:-1]); top = np.quantile(e.pr, [.95, .98]); lv = np.r_[lv, top]; mn = e.groupby(np.digitize(e.pr, lv)).fee.apply(lambda x: x.clip(upper=300).mean()).values; mn = np.maximum.accumulate(mn); print("levels", lv.round(2), "charge", mn.round(2))
    pickle.dump((fit(X, y), lv, mn), open(W / "fee_model.pkl", "wb"))
