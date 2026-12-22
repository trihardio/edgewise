"""The one read of 2020-01-01 to 2026-12-11. Refuses to run unless FREEZE.md holds this code's hash. `dry` runs the same code on design data."""
from rule import *
from v10 import v10_signals, run_v10
from a2_bench import ew
import hashlib, json, sys

CODE = hashlib.sha256(b"".join((HERE / n).read_bytes() for n in ("lib.py", "book.py", "rule.py", "v10.py", "a2_bench.py", "sealed.py"))).hexdigest()


def pf(T): p = T.pct * T.w; return p[p > 0].sum() / -p[p < 0].sum()


def report(m, S, E, nrand=100, bench=True, tag=""):
    f, P, U, sc, g, kw = setup(m); out = {}
    e, T = run(P, sc, g, S, E, **kw); out["rule"] = row(e, T) | {"pf": round(pf(T), 2), "trades": len(T)}
    out["_by_year"] = {int(y): round(float(v), 1) for y, v in (100 * ((1 + e.pct_change().fillna(0)).groupby(e.index.year).prod() - 1)).items()}
    if not bench: return out, e, T
    e2, T2 = run(P, sc, g, S, E, k=2, **kw); out["rule 2x cost"] = row(e2, T2) | {"pf": round(pf(T2), 2)}
    mid = pd.Timestamp("2023-01-01") if tag == "sealed" else pd.Timestamp("2012-07-01")
    out["first half"], out["second half"] = row(e, None, e.index < mid), row(e, None, e.index >= mid)
    r = e.pct_change().fillna(0); r[r.nlargest(10).index] = 0; out["without best 10 days"] = row((1 + r).cumprod(), None)
    for n, u in (("hold 5bn+ tier", m["liq"]), ("hold 1bn+ tier", U)): out[n] = row(ew(m, P, u, S, E), None)
    x = m["X"]; out["IHSG price index"] = row(x[(x.index >= S) & (x.index < E)], None)
    for un, u in (("5bn", m["liq"]), ("1bn", m["liq"] | m["mid"])):
        sg = v10_signals(m, P, u, m["bull"]); z = [row(*run_v10(P, sg, S, E, seed=s)) for s in range(15)]; out["v10 " + un] = {k: round(float(np.median([q[k] for q in z])), 2) for k in z[0]}
    rng = np.random.default_rng(17); uu = U.to_numpy(); z = []
    for _ in range(nrand):
        a, b = run(P, np.where(uu, rng.random(uu.shape), np.nan), g, S, E, **{**kw, "keep": 10**5, "maxhold": 35}); z.append((stats(a)["cagr"], stats(a)["sh"]))
    z = np.array(z); out["random books"] = {"cagr_med": round(np.median(z[:, 0]), 2), "cagr_p95": round(np.percentile(z[:, 0], 95), 2), "cagr_max": round(z[:, 0].max(), 2), "sh_p95": round(np.percentile(z[:, 1], 95), 2)}
    return out, e, T


def official(yahoo_only, X):
    """The exchange's own daily summaries (2021-11-23 on): every stock listed that day, delisted ones included. No dividends."""
    sys.path.insert(0, str(ROOT / "src"))
    from edgewise.brief.data import official_panel
    w = official_panel(); c = w["close"]; c.columns = [f"IDX:{x}" for x in c.columns]; live = pd.read_parquet(W1 / "cache/panel.parquet", columns=["sym"]).sym.unique()
    tr = (w["raw_volume"].to_numpy() > 0); keep = np.array([(not yahoo_only) or (s in set(live)) for s in c.columns]); m = {}
    for k, n in dict(C="close", O="open", H="high", L="low", V="raw_volume", R="raw_close").items(): m[k] = pd.DataFrame(np.where(tr, w[n].to_numpy(float), np.nan)[:, keep], c.index, c.columns[keep]).astype("float32")
    m["D"] = m["C"] * 0; m["X"] = X.reindex(c.index, method="ffill"); return m


if __name__ == "__main__":
    if sys.argv[1] == "hash": print(CODE); sys.exit()
    if sys.argv[1] == "dry": m = load(); out, e, T = report(m, "2005-01-01", "2020-01-01", 3)
    else:
        assert CODE in (HERE / "FREEZE.md").read_text(), "code changed after the freeze"; assert not (HERE / "out/sealed.json").exists(), "window already read"
        m = load(sealed=True); out, e, T = report(m, "2020-01-01", "2026-12-12", tag="sealed"); T["sym"] = m["C"].columns[T.j]
        e.to_frame("eq").to_parquet("out/sealed_eq.parquet"); T.to_parquet("out/sealed_trades.parquet")
        (HERE / "out/sealed.json").write_text(json.dumps(out, indent=1))
        if len(sys.argv) > 2:
            X = m["X"]; del m
            for n, y in (("official, all stocks", False), ("official, today's list only", True)): r, a, b = report(official(y, X), "2022-12-01", "2026-12-12", bench=False); out[n] = r["rule"]; out[n + " years"] = r["_by_year"]
            (HERE / "out/sealed.json").write_text(json.dumps(out, indent=1))
    for k, v in out.items(): print(k.ljust(24), v)
