"""Index exit auction: buy what MSCI deletes at the closing auction of the effective date (known about two weeks ahead), sell h sessions later at the close.
One account, 1x, whole lots at Rp 100m, at most 5% of a stock's 20-day value, 0.15% / 0.25% fees and one tick a side times k, no sale on a lower-limit lock."""
from ln import *
NEW = ME.parents[3] / "data/results/research/idx_round13/w3_events/msci_events.csv"; OLD = D / "msci_old_events.csv"


def events():
    e = pd.concat([pd.read_csv(OLD), pd.read_csv(NEW)] if OLD.exists() else [pd.read_csv(NEW)]); e["announce"], e["effective"] = pd.to_datetime(e.announce), pd.to_datetime(e.effective)
    return e.dropna(subset=["effective"]).drop_duplicates(["review", "code", "flow"]).sort_values(["effective", "code"])


def book(p, e, vmin=1e9, which="all", h=1, wcap=.25, k=1., entry="close", cap=1e8, picks=None, retb=False):
    """picks: {session: [columns]} replaces the deletions (controls). Returns daily returns and the trades."""
    idx, C, O, tk, ns, tr, v20, R = (p[x] for x in ("idx", "Cf", "O", "tick", "nosell", "tr", "v20", "R")); T = len(idx); r = np.zeros(T); out = []
    if picks is None:
        picks = {}
        for q in e[e.flow == "SELL"].itertuples():
            if which == "std" and "st_del" not in q.lists: continue
            f = idx.searchsorted(q.effective, "right") - 1; j = p["pos"].get(q.code)
            if j is None or f < 25 or f + 1 >= T or not tr[f, j] or not v20[f - 1, j] >= vmin: continue
            picks.setdefault(f, []).append(j)
    for f, js in picks.items():
        w = min(wcap, 1 / len(js)); b = f if entry == "close" else f + 1
        for j in js:
            px = C[f, j] if entry == "close" else O[f + 1, j] if entry == "open" else C[f + 1, j]
            if not np.isfinite(px) or px <= 0 or (entry != "close" and (p["ara"][f + 1, j] or not tr[f + 1, j])): continue
            if entry == "close" and C[f, j] >= p["H"][f, j] * .9999 and C[f, j] / C[f - 1, j] > 1.095: continue      # closed at the day's high, up over 9.5%: locked at the upper limit or close to it, nobody sells to us
            rp = min(w * cap, .05 * v20[f - 1, j]); lot = 100 * R[f, j]; rp = np.floor(rp / lot) * lot if lot > 0 else 0
            if rp <= 0: continue
            ww = rp / cap; buy = px * (1 + k * tk[b, j]) * (1 + k * .0015); x = b + h if entry != "open" else f + h
            while x < T - 1 and (ns[x, j] or not tr[x, j]): x += 1
            x = min(x, T - 1); val = 1.
            for t in range(b if entry == "open" else b + 1, x + 1): nv = C[t, j] / buy if t < x else C[t, j] * (1 - k * tk[t, j]) * (1 - k * .0025) / buy; r[t] += ww * (nv - val); val = nv
            out.append((f, x, j, ww, val - 1))
    r = pd.Series(r, idx); t = pd.DataFrame(out, columns=["f", "x", "j", "w", "ret"]); return (r, t)


def stats(r): e = (1 + r).cumprod(); n = len(r) / 243; return dict(cagr=100 * (e.iloc[-1] ** (1 / n) - 1), sharpe=r.mean() / r.std() * 243 ** .5 if r.std() > 0 else 0, dd=100 * (1 - e / e.cummax()).max())


if __name__ == "__main__":                                       # self-check: a stock locked at its upper limit on the effective close must not be "bought", its neighbour must be
    p = load("2025-06-01"); r, t = book(p, events(), 2e10, "all", 1, wcap=.34); d = p["idx"][t.f] == "2026-05-29"; got = set(p["cols"][t.j[d]]); assert not got & {"BREN", "CUAN"} and "AMMN" in got, got; print("ok", sorted(got))
