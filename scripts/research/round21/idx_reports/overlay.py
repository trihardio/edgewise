"""Do report facts improve two books already on paper (Neural Rank Book, 52-week Leaders)? Veto: do not buy a stock whose latest report ranks low. Exit: also sell
it when a bad report arrives. Tilt: add the report rank to the book's own rank. Judged against the same change with the reports dealt to the wrong companies."""
import sys
import numpy as np, pandas as pd
import book as B
L = B.L; S0 = "2020-06-01"


def change(sl, S, kind, q):
    s = np.array(sl["score"], "float32"); ex = np.array(sl["ex"], "uint8")
    with np.errstate(invalid="ignore"):
        low = S < q
        if kind == "veto": s[low] = np.nan
        if kind == "veto+exit": s[low] = np.nan; ex |= low.astype("uint8")
        if kind == "tilt": s = np.where(np.isfinite(s), np.nan_to_num(pd.DataFrame(s).rank(axis=1, pct=True).to_numpy("float32")) + q * np.nan_to_num(S, nan=.5), np.nan).astype("float32")
    return {**sl, "score": s, "ex": ex}


if __name__ == "__main__":
    e = pd.read_parquet(B.D / "scored_2026.parquet"); m = pd.read_parquet(B.D / "model.parquet"); e = e.merge(m[["code", "year", "per", "r_s_ridge_f"]], how="left")
    bases = {"neural": L.neural(), "leaders": L.leaders()}; rng = np.random.default_rng(3); rows = []
    for bn, sl in bases.items():
        r0 = L.run([sl], start=S0); print(B.line(bn, r0), flush=True)
        for f in ("growth", "broad", "cheap", "quality", "ridge_f"):
            S = B.state(e, e["r_s_" + f].to_numpy()); has = np.where(np.isfinite(S).any(0))[0]
            for kind, q in (("veto", .2), ("veto", .4), ("veto+exit", .2), ("veto+exit", .4), ("tilt", .5)):
                r = L.run([change(sl, S, kind, q)], start=S0); a, z = L.st(r0), L.st(r); lu = []
                for _ in range(12): P = np.full_like(S, np.nan); P[:, has] = S[:, rng.permutation(has)]; lu.append(L.st(L.run([change(sl, P, kind, q)], start=S0))["sh"])
                rows.append((bn, f, kind, q, z["cagr"] - a["cagr"], z["sh"] - a["sh"], z["dd"] - a["dd"], np.mean(lu) - a["sh"], np.mean(np.array(lu) < z["sh"]))); print(B.line(f"  {f} {kind} {q}", r), "beats wrong-company", round(rows[-1][-1], 2), flush=True)
    pd.DataFrame(rows, columns="book fact kind q d_cagr d_sharpe d_dd luck_d_sharpe share_beaten".split()).to_csv(B.D / "overlay.csv", index=False)
