"""Sharia index (ISSI) changes, a list no earlier round read: 14 half-yearly member lists from idx.id, December 2019 to June 2026. Stocks let in and thrown out against the average liquid stock from the next open; membership and
changes as flags in the sooner Vote Book against the same flags dealt to other stocks. issi.py <table>"""
import re
from eng import *
from extras import refill
w = sys.argv[1]; s = D(w); T, N = s.T, s.N; pos = {n[:4]: j for j, n in enumerate(s.names)}; TX = ME / "data/issi/txt"; pool = np.array(s.g("pool")); O = np.asarray(s.a["O"], "float64"); O = pd.DataFrame(np.where(s.a["tr"] & (O > 0), O, np.nan)).ffill().to_numpy(); traded = np.asarray(s.a["tr"], bool)
WHEN = {"2020-01-06": "2019-11-29", "2020-06-03": "2020-06-03", "2020-11-26": "2020-11-26", "2021-06-14": "2021-06-14", "2021-11-30": "2021-11-30", "2022-06-28": "2022-06-28", "2022-11-28": "2022-11-28", "2023-05-30": "2023-05-30", "2023-11-30": "2023-11-30", "2024-05-31": "2024-05-31", "2024-11-29": "2024-11-29", "2025-06-02": "2025-06-02", "2025-11-28": "2025-11-28", "2026-05-26": "2026-05-26"}
MEM = {}
for up, day in WHEN.items():
    best = set()
    for f in TX.glob(up + "__*.txt"):
        if not re.search("issi|ISSI", f.name) and up != "2021-06-14": continue
        t = f.read_text(encoding="utf-8"); t = re.split(r"(?i)konstituen yang keluar", t)[0] if f.name.count("Lamp") else t; c = set(re.findall(r"^\d+\t([A-Z]{4})\t", t, re.M)) or set(re.findall(r"\b[A-Z]{4}\b", t)); c = {x for x in c if x in pos}
        if len(c) > len(best): best = c
    MEM[pd.Timestamp(day)] = best
E = sorted(MEM); print("members known here", {str(k.date()): len(v) for k, v in MEM.items()}); lifted = s.at("2019-11-29"); first = np.where(traded.any(0), traded.argmax(0), T)
R = []; member = np.zeros((T, N), "int8"); add, out = np.full((T, N), 9999, "int32"), np.full((T, N), 9999, "int32")
for k, e in enumerate(E):
    d0 = int(s.days.searchsorted(e)); d0 = min(d0, T - 1); d1 = int(s.days.searchsorted(E[k + 1])) if k + 1 < len(E) else T
    for c in MEM[e]: member[d0:d1, pos[c]] = 1
    member[d0:d1][:, [j for c, j in pos.items() if c not in MEM[e]]] = -1
    if k:
        p = E[k - 1]; pd0 = int(s.days.searchsorted(p))
        for kind, codes in (("in", MEM[e] - MEM[p]), ("out", MEM[p] - MEM[e])):
            for c in codes:
                j = pos[c]
                if first[j] > pd0 - 20 or not traded[max(0, d0 - 10):d0 + 1, j].any(): continue
                A = add if kind == "in" else out; n = np.arange(T - d0); A[d0:, j] = np.minimum(A[d0:, j], n); R.append((e, kind, c, d0, j, bool(pool[d0, j])))
R = pd.DataFrame(R, columns=["day", "kind", "code", "d", "j", "liquid"]); print(R.groupby(["day", "kind"]).agg(n=("d", "size"), liquid=("liquid", "sum")).unstack().to_string())
def fwd(d_, j, h):
    a, b = d_ + 1, d_ + 1 + h
    if h < 0: a, b = d_ + h, d_
    return np.nan if b >= T or a < 1 else O[b, j] / O[a, j] - 1
print("return over the average liquid stock (rows all: over the average traded stock), next open to the open h sessions later (negative h: the h sessions before the notice), mean by evaluation, t over evaluations")
for liq in (True, False):
    for kind in ("in", "out"):
        q = R[(R.kind == kind) & (R.liquid | (not liq))]; o = []
        for h in (-60, -20, 5, 20, 60, 120):
            m = {}
            for e, g in q.groupby("d"): base = np.nanmean([np.clip(fwd(e, j, h), -.9, 1.5) for j in np.flatnonzero(pool[e] if liq else traded[max(0, e - 10):e + 1].any(0))]); m[e] = np.nanmean([np.clip(fwd(e, j, h), -.9, 1.5) - base for j in g.j])
            v = pd.Series(m).dropna(); o.append(f"{h}: {100 * v.mean():+.1f}% (t {v.mean() / v.std() * len(v) ** .5:+.1f}, up {int((v > 0).sum())}/{len(v)})")
        print(f"  {'liquid' if liq else 'all'} {kind} n {len(q)}: " + " | ".join(o))
r = np.zeros_like(O); r[:-2] = np.clip(O[2:] / O[1:-1] - 1, -.5, .6); r = np.nan_to_num(r); W = np.load(s.path / "W5i.npy").astype("float64"); y0 = "2019-12-02"; rng = np.random.default_rng(8)
def gap(M, U):
    f, c = U & M, U & ~M; a, b = f.sum(1), c.sum(1); x = pd.Series(np.where((a > 0) & (b > 0), np.where(f, r, 0).sum(1) / np.maximum(a, 1) - np.where(c, r, 0).sum(1) / np.maximum(b, 1), np.nan), s.days)[y0:"2026-12-14"]; return f"{24300 * x.mean():+.0f}% a year t {x.mean() / x.std() * x.count() ** .5:+.1f} by year " + str((x.groupby(x.index.year).mean() * 24300).round(0).fillna(0).astype(int).to_dict())
F = {"not a member": member == -1, "thrown out within 60": out < 60, "thrown out within 120": out < 120, "let in within 60": add < 60, "let in within 120": add < 120}
acc = lambda X: s.account(X, band=.03)["ret"]; base = acc(W); line("sooner Vote Book, band 3%", base, None, y0)
for k, M in F.items():
    print(k, "| all liquid stocks:", gap(M, pool), "| wanted by the book:", gap(M, W > 0)); has = np.flatnonzero((M & pool).any(0)); every = np.flatnonzero(pool[s.at(y0):].any(0))
    for nm, x in (("out", 0.), ("half more", 1.5)):
        f = lambda m: st(acc(refill(np.where(m, x * W, W), W)), base, y0)["dsh"]; q = f(M); z = []
        for _ in range(8): p = np.arange(N); p[every] = rng.permutation(every); z.append(f(M[:, p]))
        print(f"   {nm}: Sharpe {q:+.2f}; same flags dealt to other stocks {np.mean(z):+.2f}, best {max(z):+.2f}", flush=True)
trials(f"issi {w}", 22, "sharia index membership and changes as events and flags")
