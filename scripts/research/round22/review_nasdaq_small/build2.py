"""Event table that keeps the companies that died. kind real: Yahoo names, exact closes. sec: names priced from SEC prints, jump between the prints around the day. mask: Yahoo names seen through a print pattern borrowed from a random SEC name. -> data/ev_b.parquet, data/paths_b.npz"""
import duckdb, numpy as np, pandas as pd, warnings; from pathlib import Path
warnings.simplefilter("ignore"); H = Path(__file__).resolve().parent; RS = H.parents[1]; F = RS / "round19/us_factory/data"; K8 = RS / "round20/us_text/data/k8"; W = H / "data"
z = np.load(F / "meta.npz"); days, ciks, LAST, SRC, END = (z[k] for k in ("days", "ciks", "LAST", "SRC", "END")); T, N = len(days), len(ciks); s1 = LAST[(SRC == 1)]; print("first Yahoo series that ends:", days[np.sort(s1)[:3]], flush=True)
c = duckdb.connect(); c.execute("set memory_limit='500MB'; set threads=2"); c.register("p", pd.DataFrame({"cik": ciks, "j": np.arange(N)}))
q = c.execute(f"select p.j, f.accepted_at_et et from '{K8}/filings_part-*.parquet' f join p on lpad(f.cik,10,'0')=p.cik where f.items_raw like '%2.02%' and not f.is_amendment").df(); et = pd.to_datetime(q.et); m = (et.dt.hour * 60 + et.dt.minute).values; d = et.values.astype("datetime64[D]")
q["k"] = np.where(m >= 570, np.searchsorted(days, d, side="right"), np.searchsorted(days, d)); q = q[(q.k > 300) & (q.k < T - 2)].drop_duplicates(["j", "k"]).sort_values(["j", "k"]); q = q[q.k.values <= LAST[q.j.values]]
R, P, MC, DV = (np.load(F / f"{k}.npy", mmap_mode="r") for k in ("R", "P", "MC", "DV")); M = 80; rng = np.random.default_rng(1); rows, path, pr, masks = [], [], [], []
def one(j, k, kind, p, L, has, mc, dv):
    a = np.flatnonzero(has[k - (3 if kind == "real" else 5):k]); w = np.flatnonzero(has[k:k + (1 if kind == "real" else 3)])
    if not len(a) or not len(w): return
    b = k - (3 if kind == "real" else 5) + a[-1]; x = k + w[0]; cap = mc[k - 1]
    if not (4e7 <= cap < 3e8) or not p[b] >= 2: return
    f = lambda h: L[b + 1] - L[b - h + 1]; r = np.diff(L[b - 59:b + 2]); e = np.flatnonzero(has[x + 1:x + 6]); dq = np.nanmean(dv[k - 20:k]) if np.isfinite(dv[k - 20:k]).any() else np.nan
    rows.append((j, x, k, kind, b, cap, p[b], L[x + 1] - L[b + 1], np.sqrt((r ** 2).mean()), f(5), f(21), f(63), f(126), f(252), L[x + 1] - L[x - 251:x + 2].max(), dq, dv[x], x + 1 + e[0] if len(e) else -1, SRC[j], END[j], LAST[j]))
    v = np.full(M, np.nan, "f4"); h = np.zeros(M, bool); t = min(T, x + M); v[:t - x] = L[x + 1:t + 1] - L[x + 1]; h[:t - x] = has[x:t]; path.append(v); pr.append(h)
for src in (0, 1):
    for j, g in q[SRC[q.j.values] == src].groupby("j"):
        mc = np.array(MC[:, j]); kk = [k for k in g.k.values if np.isfinite(mc[k - 1]) and 4e7 <= mc[k - 1] < 3e8]
        if not kk: continue
        p = np.array(P[:, j], "f8"); r = np.nan_to_num(np.array(R[:, j], "f8")); r[LAST[j] + 1:] = 0; L = np.r_[0, np.cumsum(np.log1p(np.clip(r, -.995, None)))]; has = np.isfinite(p); dv = np.array(DV[:, j], "f8")
        for k in kk:
            one(j, k, "real" if src else "sec", p, L, has, mc, dv)
            if not src and k + 90 < T: masks.append(np.packbits(has[k - 260:k + 90]))
            if src and k + 90 < T:
                s = np.unpackbits(masks[rng.integers(len(masks))])[:350].astype(bool); h2 = has.copy(); h2[k - 260:k + 90] &= s; h2[k - 261] = True; ix = np.maximum.accumulate(np.where(h2, np.arange(T), 0)); L2 = np.r_[0, L[ix + 1]]; one(j, k, "mask", p, L2, h2, mc, dv)
e = pd.DataFrame(rows, columns="j k k0 kind b cap p0 jump sd60 r5 r21 r63 r126 r252 hi52 dv20 dvk e1 src end last".split()); e["day"] = days[e.k]; o = pd.read_parquet(W / "ev.parquet", columns=["j", "k", "hs"]).drop_duplicates(["j", "k"]); e = e.merge(o, on=["j", "k"], how="left"); e.loc[e.kind == "sec", "hs"] = np.nan
u = pd.read_parquet(W / "ev2.parquet", columns=["j", "unex"]).drop_duplicates("j").set_index("j").unex; e["unex"] = e.j.map(u).fillna(e.end == 2).astype(bool); e.to_parquet(W / "ev_b.parquet"); np.savez(W / "paths_b.npz", L=np.array(path), has=np.array(pr))
e["y"] = pd.to_datetime(e.day).dt.year; print(e.groupby(["y", "kind"]).size().unstack().T.to_string())
