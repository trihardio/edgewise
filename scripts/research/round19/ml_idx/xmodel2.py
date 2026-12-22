"""Full member set with the exchange facts added (they are blank before 2020). Years before 2021 keep the price-only scores. Saved as pred_F<name>.npy."""
from model import *
p = px(); L = pd.read_parquet(D / "long.parquet"); X = pd.read_parquet(D / "xlong.parquet").drop(columns=["q_queue1", "q_queue20"]); base = [c for c in L if c not in "ij"]; nom = [c for c in base if not c.startswith("m_")]; rk = [c for c in nom if L[c].max() <= 1.0001]
q = [c for c in X if c.startswith("q_")]; L = pd.concat([L, X], axis=1); cutp = p["idx"].searchsorted(pd.Timestamp("2021-01-01")); y60 = labels(p, L, "r60")[0]
for kind, spec in [("lgb", s) for s in ("tr", "r60", "x60", "r20", "x20", "r120", "x120", "t60")] + [("ridge", s) for s in ("tr", "r60", "x60")]:
    t0 = time.time(); cols = (rk if kind == "ridge" else base if spec == "tr" else nom) + q; s, y, imp = roll(p, L, cols, spec, kind, y0=2021); o = np.load(D / f"pred_{kind}_{spec}.npy"); old = L.i.to_numpy() < cutp
    a, b = judge(p, L, s, y60), judge(p, L, np.where(old, np.nan, o), y60); print(kind, spec, "with", a["ic"].round(3), a["top"], a["yr_top"], "| without", b["ic"].round(3), b["top"], b["yr_top"], f"{time.time() - t0:.0f}s", flush=True); s[old] = o[old]; np.save(D / f"pred_F{kind}_{spec}.npy", s)
