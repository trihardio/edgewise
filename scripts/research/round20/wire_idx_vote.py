"""Build config/round20/idx_vote.json (who votes, and what each voter holds) from the reviewer's rebuild, and check the live module on it.

    python wire_idx_vote.py seed      config, test fixture, and every voter against core.c since 2009
    python wire_idx_vote.py live      the live data path against the reviewer's panel, September to December 2026
    python wire_idx_vote.py account   the paper account on the reviewer's targets, 2011 to 2026

Each January: rerun review_idx_improve/panel.py and scores.py on the new year, then `seed`."""
import copy, json, pathlib, sys, time
import numpy as np, pandas as pd
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path[:0] = [str(HERE / "review_idx_improve"), str(ROOT / "src")]
import run2
OUT = ROOT / "config/round20/idx_vote.json"
if not OUT.exists(): OUT.write_text('{"anchor": "", "seed": {"day": "", "books": {}}, "voters": {}}', encoding="utf-8")   # the module reads it on import
from lemma.forwardtest import idx_neural as nn, idx_panel, idx_vote as iv, stock_book as sb
t0 = time.time(); say = lambda *a: print(f"{time.time() - t0:5.0f}s", *a, flush=True)
R = run2.load(); days, T, N = R["days"], *R["C"].shape; names = [f"{n}.JK" for n in R["names"]]; at = lambda d: days.searchsorted(pd.Timestamp(d))
D = dict(O=R["O"], L=R["L"], C=R["C"], F=pd.DataFrame(R["C"]).ffill().to_numpy(), adj=R["adj"], value=R["v20"], atr14=R["a14"], atr22=R["a22"], ma100=R["ma100"], top22=R["hi22"], rank=R["smp"], rise5=R["r5"], lead=R["lead"],
         breadth=np.nan_to_num(R["br"]), gate=list(R["gate"]), names=names, days=days)
for k in ("O", "F", "adj", "value", "atr14", "atr22", "rank"): D[k] = D[k].astype("float64")   # core.c works in doubles
today = lambda t: {"tick": R["tk"][t], "nobuy": R["nobuy"][t], "nosell": R["nosell"][t]}
def key(v, kind): return kind + "|" + "|".join(f"{x:g}" for x in v)
def book():
    B = run2.Book(R, np.load(run2.ME / "data/net_lab.npy")); return B
def best(B, t): return [list(np.argsort(np.where(rk[t] > 0, rk[t], 9999), kind="stable")[:min(60, (rk[t] > 0).sum())]) for rk in B.RK] if t >= B.w0 and (t - B.w0) % 5 == 0 else None
def run(B, keys, stops):
    """My step() on the reviewer's arrays from the start; packed books at the sessions in `stops`, and daily returns."""
    books = {k: {"cash": 1.0, "held": {}} for k in keys}; ret = np.zeros((len(keys), T)); kept = {}
    for t in range(B.a, T):
        x, b = today(t), best(B, t - 1)
        for i, (k, v) in enumerate(books.items()):
            if k[0] == "N" and t < B.w0: continue
            iv.step(k, v, D, t, x, b); ret[i, t] = v["ret"]
        if t in stops: kept[t] = json.loads(json.dumps(iv.pack(books, D, t), default=float))
    return ret, kept
def dense(w): o = np.zeros(N); o[[names.index(k) for k in w]] = list(w.values()); return o

if sys.argv[1] == "seed":
    B = book(); go = days[max(t for t in range(T) if (t - B.w0) % 5 == 0)]; say("reviewer's voters; last fifth session", go.date()); year = lambda Y: [key(run2.LV[i], "L") for i in B.PL[Y]] + [key(run2.NV[i], "N") for i in B.PN[Y]]
    vote = {"2026": year(2026), "2027": year(2027)}; keys = sorted(set(vote["2026"]) | set(vote["2027"])); lo, hi = at("2026-01-12"), at("2026-02-14")
    ret, kept = run(B, keys, {lo, at("2026-08-31"), T - 1} | set(range(at("2026-01-01"), T))); say("my voters", len(keys), "both years", len(set(vote["2026"]) & set(vote["2027"])))
    gap = []
    for i, k in enumerate(keys):
        j = [key(v, k[0]) for v in (run2.LV if k[0] == "L" else run2.NV)].index(k); c = B.S.leaders(run2.LV[j], B.a, B.cand) if k[0] == "L" else B.S.neural(run2.NV[j], B.w0, B.RK, B.TP)
        gap.append((abs(ret[i, B.a:] - c[B.a:]).max(), k, np.prod(1 + ret[i, B.b0:]) ** (243 / (T - B.b0)) - 1, np.prod(1 + c[B.b0:]) ** (243 / (T - B.b0)) - 1))
    gap.sort(); say("largest daily gap with core.c: median", np.median([g[0] for g in gap]), "worst", gap[-3:], "| within 1e-5:", sum(g[0] < 1e-5 for g in gap), "of", len(gap))
    OUT.write_text(json.dumps({"anchor": str(go.date()), "seed": {"day": str(days[-1].date()), "books": {k: {"cash": round(b["cash"], 8), "held": {n: [round(h[0], 8), round(h[1], 6), h[2], h[3]] for n, h in b["held"].items()}} for k, b in kept[T - 1].items()}}, "voters": vote}, indent=0), encoding="utf-8")
    iv.FIXED = json.loads(OUT.read_text(encoding="utf-8")); W = np.load(run2.ME / "data/final_W.npz")["W"]; d = [abs(dense(iv.target(kept[t], 2026)) - W[t]).sum() for t in range(at("2026-01-01"), T)]
    say("target 2026, sum of gaps a day: median", np.median(d), "worst", max(d), "sessions", len(d)); say("22 December, 2026 voters", {k: round(v, 4) for k, v in iv.target(kept[T - 1], 2026).items()}); say("22 December, 2027 voters", {k: round(v, 4) for k, v in iv.target(kept[T - 1], 2027).items()}, "breadth", D["breadth"][-1])
    # fixture: 12 January to 13 February 2026, the worst fall, only the names a voter could touch
    f = {k: v for k, v in kept[lo].items() if k in vote["2026"]}; use = np.zeros(N, bool); W26 = W[lo:hi]
    use |= (D["lead"][lo:hi] & (D["rank"][lo:hi] >= .85)).any(0) | (W26 > 0).any(0); bs = {t: best(B, t) for t in range(lo, hi) if best(B, t)}
    for b in f.values(): use[[names.index(n) for n in b["held"]]] = True
    for b in bs.values():
        for x in b: use[x[:20]] = True
    c = np.flatnonzero(use); back = {j: i for i, j in enumerate(c)}
    arr = {k: np.asarray(D[k][lo:hi][:, c]).astype({"lead": bool, "rank": "float64"}.get(k, "float32")) for k in ("O", "L", "C", "F", "adj", "value", "atr14", "atr22", "ma100", "top22", "rank", "rise5", "lead")}
    for k in ("tk", "nobuy", "nosell"): arr[k] = R[k][lo:hi][:, c]
    # names outside the fixture keep their place in the ranking as -1
    order = np.full((hi - lo, 2, 60), -2, "int16")
    for t, b in bs.items():
        for q in (0, 1): order[t - lo, q, :len(b[q])] = [back.get(j, -1) for j in b[q]]
    p = ROOT / "tests/fixtures/round20/idx_vote.npz"; p.parent.mkdir(exist_ok=True)
    np.savez_compressed(p, **arr, order=order, breadth=D["breadth"][lo:hi], gate=np.stack([g[lo:hi] for g in D["gate"]]), names=np.array([names[j] for j in c]), days=days[lo:hi].values, want=W26[:, c], start=json.dumps(f), voters=json.dumps(vote["2026"]))
    say("fixture", p.stat().st_size // 1000, "KB", len(c), "names", hi - lo, "sessions"); pd.to_pickle(dict(kept={str(days[t].date()): b for t, b in kept.items()}, vote=vote), sys.argv[2])

if sys.argv[1] == "live":
    kept = pd.read_pickle(sys.argv[2]); W = np.load(run2.ME / "data/final_W.npz")["W"]; p = idx_panel.load(days[-1]); w = nn.exchange(p); m = iv.frames(p, w); say("loaded"); X = iv.signals(m); say("signals", X["C"].shape)
    a = len(days) - 120; i = X["days"].get_indexer(days[a:]); j = pd.Index(X["names"]).get_indexer(names); say("sessions missing", (i < 0).sum(), "names missing", (j < 0).sum(), "names only live", sorted(set(X["names"]) - set(names))[:10]); ok = np.flatnonzero(j >= 0); P = R["pool"][a:][:, ok]
    for k in ("rank", "value", "rise5"): x, y = X[k][i][:, j[ok]], D[k][a:][:, ok]; e = abs(x - y)[P] if k != "value" else abs(x / y - 1)[P]; print(k, "median gap", np.nanmedian(e), "99%", np.nanquantile(e, .99), "one side missing", (np.isnan(x) != np.isnan(y))[P].mean())
    for k in ("O", "atr14", "atr22", "ma100", "top22"): x, y = (X[k] / X["C"])[i][:, j[ok]], (D[k] / D["C"])[a:][:, ok]; e = abs(x - y)[P]; print(k, "median gap", np.nanmedian(e), "99%", np.nanquantile(e, .99), "over 0.5%", (e > .005).mean())
    x, y = X["lead"][i][:, j[ok]], D["lead"][a:][:, ok]; print("lead both", (x & y).sum(), "only live", (x & ~y).sum(), "only reviewer", (y & ~x).sum(), "| breadth gap", abs(X["breadth"][i] - D["breadth"][a:]).max())
    z = np.load(HERE.parent / "round19/ml_idx/out/nets_2026.npz"); nets = {k: z[k] for k in z.files}; nn.nets = lambda: nets
    w0 = at("2010-01-01"); iv.FIXED = dict(iv.FIXED, anchor=str(days[at("2026-08-31") - (at("2026-08-31") - w0) % 5].date()), voters={"2026": kept["vote"]["2026"]}); state, res = {"day": "2026-08-31", "books": {k: v for k, v in kept["kept"]["2026-08-31"].items() if k in kept["vote"]["2026"]}}, []
    for t in range(at("2026-08-31") + 1, T):
        q = X["days"].get_loc(days[t]) + 1; cut = {k: (v[:q] if k != "gate" else v) for k, v in X.items() if k != "names"} | {"names": X["names"]}; s0 = time.time()
        state = iv.play(state, {k: f.iloc[:q] for k, f in m.items()}, cut); g = dense(iv.target(state["books"], 2026)); res.append((days[t].date(), abs(g - W[t]).sum(), g.sum(), W[t].sum(), len(set(np.flatnonzero(g)) ^ set(np.flatnonzero(W[t]))), (W[t] > 0).sum(), np.corrcoef(g, W[t])[0, 1], time.time() - s0))
    z = pd.DataFrame(res, columns="day gap live reviewer names_off names corr sec".split()); print(z.iloc[::6].round(4).to_string()); print(z.drop(columns="day").describe().round(4).to_string()); say("done")

if sys.argv[1] == "account":
    W = np.load(run2.ME / "data/final_W.npz")["W"].astype("float64"); S = run2.Sim(R); a = at("2011-01-01"); adj, C, F = R["adj"], R["C"], D["F"]; cfg = sb._idx_cfg(); sb._idx_cfg = lambda: cfg; sb.impossible = lambda *x: False; now = {}
    sb._locked = lambda b, bar, side, day: bool(R["nobuy" if side == "buy" else "nosell"][now["t"], int(bar["j"])])
    adjf = pd.DataFrame(np.where(np.isfinite(C), adj, np.nan)).ffill().to_numpy(); Rf = pd.DataFrame(R["R"]).ffill().to_numpy(); no = 0 * run2.rates(days); L = copy.deepcopy(sb.BLANK) | {"cash": 1e8, "equity": 1e8, "peak": 1e8}; col = {n: j for j, n in enumerate(names)}; out = np.zeros(T)
    for t in range(a, T):
        now["t"] = t; L["orders"] = [o for o in L["orders"] if o.get("waits")]
        new = iv.orders({names[j]: W[t - 1, j] for j in np.flatnonzero(W[t - 1])}, dict(zip(names, R["v20"][t - 1])), L); L["orders"] = [o for o in L["orders"] if o["sym"] not in {n["sym"] for n in new}] + new; bars = {}
        for s in set(L["positions"]) | {o["sym"] for o in L["orders"]}:
            j = col[s]
            if not np.isfinite(C[t, j]): continue
            sp = adj[t, j] / adjf[t - 1, j]; q = adj[t, j]; bars[s] = pd.Series(dict(open=R["O"][t, j] / q, high=R["H"][t, j] / q, low=R["L"][t, j] / q, close=float(R["R"][t, j]), volume=1.0, prev=Rf[t - 1, j] / sp, split=sp if abs(sp - 1) > 2e-5 else 0.0, div=0.0, j=j))
        e = L["equity"]; sb.play(iv.BOOK, L, bars, str(days[t].date())); L["killed"] = None; out[t] = L["equity"] / e - 1; L["days"], L["trades"] = L["days"][-1:], L["trades"][-1:]
        if t % 500 == 0: say(days[t].date(), round(L["equity"] / 1e8, 2))
    for n, q in (("reviewer, interest, always Rp 100m", S.account(a, W, run2.rates(days))["ret"]), ("reviewer, no interest", S.account(a, W, no)["ret"]), ("reviewer, no interest, account grows", S.account(a, W, no, const=False)["ret"]), ("stock_book with my orders", out)): print(f"{n:40}", {k: (float(v) if k != "years" else v) for k, v in run2.stat(q, days).items()}, "corr with mine", np.corrcoef(q[a:], out[a:])[0, 1].round(4), flush=True)
