"""Build config/round22/idx_vote_early.json (who votes, what each voter holds) from the reviewer's rebuild, and check the live module on it.
The band is fixed at 1% on the reviewer's advice (closeout, 2026-12-25). The claim chose it each January: do not bring that back.

    python wire_idx_vote_early.py seed <file>      config, test fixture, and my voters' plans against the reviewer's targets; <file> keeps arrays for the two below
    python wire_idx_vote_early.py account <file>   the paper account (stock_book) on the reviewer's targets, 2011 to 2026
    python wire_idx_vote_early.py whole <file>     the live voters' own targets for every year, in the reviewer's account
    python wire_idx_vote_early.py live <file>      the live data path against the table, 2 November to 21 December 2026

Each January: rebuild the table and the nets (round22/idx_dead, review_idx_books_2/nets.py), then `seed`."""
import copy, json, pathlib, sys, time
import numpy as np, pandas as pd
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path[:0] = [str(HERE / "review_idx_books_2"), str(ROOT / "src")]
OUT = ROOT / "config/round22/idx_vote_early.json"; OUT.parent.mkdir(exist_ok=True)
if not OUT.exists(): OUT.write_text('{"anchor": "", "seed": {"day": "", "books": {}}, "band": {}, "voters": {}}', encoding="utf-8")   # the module reads it on import
import vb
from lemma.forwardtest import idx_neural as nn, idx_panel, idx_vote as iv, idx_vote_early as ie, stock_book as sb
t0 = time.time(); say = lambda *a: print(f"{time.time() - t0:5.0f}s", *a, flush=True)
BAND = .01; mode, keep = sys.argv[1], pathlib.Path(sys.argv[2]); SNAP = "2026-10-30"
key = lambda v, kind, o=None: kind + "|" + "|".join(f"{x:g}" for x in v) + ("" if o is None else f"@{o}")

def arrays(t):
    a = t.a; D = dict(O=a["O"], L=a["L"], C=a["C"], F=a["F"], adj=a["adj"], value=a["v20"], atr14=a["a14"], atr22=a["a22"], ma100=a["ma100"], top22=a["hi22"], rank=a["smp"], rise5=a["r5"], lead=t.D["lead"][:t.T],
                      breadth=a["br"], gate=list(t.gate), names=[f"{n}.JK" for n in t.names], days=t.days)
    for k in ("O", "F", "adj", "value", "atr14", "atr22", "rank"): D[k] = D[k].astype("float64")   # vb.c works in doubles
    return D
def best(t, s): return [list(np.argsort(np.where(rk[s] > 0, rk[s], 9999), kind="stable")[:min(60, (rk[s] > 0).sum())]) for rk in t.rk]
def play(t, D, keys, stops, since_day="2025-12-30"):
    """The live voters on the table from the reviewer's start; packed books at the sessions in `stops`, and every plan from `since_day` on."""
    books = {k: {"cash": 1.0, "held": {}} for k in keys}; kept, plans = {}, {}; a, y = t.at("2009-06-01"), t.at(since_day)
    for s in range(a, t.T):   # s = a close: first the open of s on the orders of s - 1, then the plan
        since = s - t.w0
        if s > a:
            x = {"tick": t.a["tk"][s], "nobuy": t.a["nobuy"][s], "nosell": t.a["nosell"][s]}
            for k, b in books.items():
                if "@" in k and since - 1 < int(k.split("@")[1]): continue
                iv.step(ie.rule(k), b, D, s, x, was if since > 0 and ie.looks(k, since - 1) else None)
        was = best(t, s) if since >= 0 else None
        if s in stops: kept[s] = json.loads(json.dumps(iv.pack(books, D, s), default=float))
        if s >= y: plans[s] = {k: {D["names"][j]: float(v) for j, v in ie.planned(k, b, D, s, was if ie.looks(k, since) else None).items()} for k, b in books.items()}
    return kept, plans
def dense(w, names): o = np.zeros(len(names)); i = {n: j for j, n in enumerate(names)}; o[[i[k] for k in w]] = list(w.values()); return o
def of(key_): v = [float(x) for x in ie.rule(key_).split("|")[1:]]; return tuple(v) if key_[0] == "L" else tuple(int(x) for x in v)

if mode == "seed":
    t = vb.Table("new", ["new_refit"]); D = arrays(t); say("table to", t.days[-1].date()); B = vb.Book(t); say("reviewer's voters")
    last = lambda X, top, lo: np.argsort(-(X[:, lo:].mean(1) / (X[:, lo:].std(1) + 1e-12)), kind="stable")[:top]   # the January 2027 choice: vb.pick's formula on every day so far
    PL, PN = B.PLk | {2027: last(B.RL, 40, t.a0)}, B.PNk | {2027: last(B.RN, 20, t.w0)}; W = B.target(True); vb.show("the reviewer's 1% form, rebuilt here", t.account(W, BAND), t)
    voters = {str(Y): [key(vb.LV[i], "L") for i in PL[Y]] + [key(vb.NV[i], "N", o) for i in PN[Y] for o in range(5)] for Y in (2026, 2027)}; keys = sorted(set(voters["2026"]) | set(voters["2027"]))
    old = iv.FIXED["voters"]; say("voters both years", len(keys), "| same as the old book's: Leaders", *(len({k for k in voters[y] if k[0] == "L"} & set(old[y])) for y in voters), "neural", *(len({ie.rule(k) for k in voters[y] if k[0] == "N"} & set(old[y])) for y in voters))
    lo, hi = t.at("2026-01-12"), t.at("2026-02-14"); T = t.T; kept, plans = play(t, D, keys, {lo, t.at(SNAP), T - 1}); say("my voters played")
    anchor = max(s for s in range(T) if (s - t.w0) % 5 == 0)
    cfg = {"anchor": str(t.days[anchor].date()), "band": {str(Y): BAND for Y in (2026, 2027)}, "seed": {"day": str(t.days[-1].date()), "books": {k: {"cash": round(q["cash"], 8), "held": {n: [round(h[0], 8), round(h[1], 6), h[2], h[3]] for n, h in q["held"].items()}} for k, q in kept[T - 1].items()}}, "voters": voters}
    OUT.write_text(json.dumps(cfg, indent=0), encoding="utf-8"); ie.FIXED = cfg; names = D["names"]
    mine = {s: dense(ie.target(plans[s], ie.next_year(t.days[s])), names) for s in plans}; gap = {s: abs(mine[s] - W[s]).sum() for s in mine if s < T - 1}; w = max(gap, key=gap.get)
    say("sum of gaps to the reviewer's targets a day, 30 December 2025 on: median", round(np.median(list(gap.values())), 5), "worst", round(gap[w], 4), t.days[w].date(), "days over 0.01:", sum(g > .01 for g in gap.values()), "of", len(gap), "correlation", round(np.corrcoef(np.concatenate([mine[s] for s in gap]), np.concatenate([W[s] for s in gap]))[0, 1], 5))
    say("the last close, voters of 2026", {k: round(v, 3) for k, v in ie.target(plans[T - 1], 2026).items()}); say("voters of 2027", {k: round(v, 3) for k, v in ie.target(plans[T - 1], 2027).items()})
    # fixture: 12 January to 13 February 2026, only the names a voter could touch
    f = {k: v for k, v in kept[lo].items() if k in voters["2026"]}; use = (D["lead"][lo:hi] & (D["rank"][lo:hi] >= .85)).any(0) | (W[lo:hi] > 0).any(0); bs = {s: best(t, s) for s in range(lo, hi)}
    for q in f.values(): use[[names.index(n) for n in q["held"]]] = True
    for q in bs.values():
        for x in q: use[x[:15]] = True
    c = np.flatnonzero(use); back = {j: i for i, j in enumerate(c)}; arr = {k: np.asarray(D[k][lo:hi][:, c]).astype({"lead": bool}.get(k, "float32")) for k in ("O", "L", "C", "F", "adj", "value", "atr14", "atr22", "ma100", "top22", "rank", "rise5", "lead")}
    for k in ("tk", "nobuy", "nosell"): arr[k] = t.a[k][lo:hi][:, c]
    order = np.full((hi - lo, 2, 60), -2, "int16")
    for s, q in bs.items():
        for i in (0, 1): order[s - lo, i, :len(q[i])] = [back.get(j, -1) for j in q[i]]
    p = ROOT / "tests/fixtures/round22/idx_vote_early.npz"; p.parent.mkdir(exist_ok=True)
    np.savez_compressed(p, **arr, order=order, breadth=D["breadth"][lo:hi], gate=np.stack([g[lo:hi] for g in D["gate"]]), names=np.array([names[j] for j in c]), days=t.days[lo:hi].values, since=lo - t.w0, want=W[lo:hi][:, c].astype("float32"), start=json.dumps(f), voters=json.dumps(voters["2026"]))
    say("fixture", p.stat().st_size // 1000, "KB", len(c), "names", hi - lo, "sessions"); pd.to_pickle(dict(W=W.astype("float32"), snap=kept[t.at(SNAP)], days=t.days, anchor=anchor, PL=PL, PN=PN), keep)

if mode == "whole":
    q = pd.read_pickle(keep); t = vb.Table("new", ["new_refit"]); D = arrays(t); names = D["names"]; col = {n: j for j, n in enumerate(names)}
    voters = {str(Y): [key(vb.LV[i], "L") for i in q["PL"][Y]] + [key(vb.NV[i], "N", o) for i in q["PN"][Y] for o in range(5)] for Y in q["PN"] if Y in q["PL"]}; keys = sorted(set().union(*voters.values())); say("voters of all years", len(keys))
    ie.FIXED = {"voters": voters}; W = np.zeros((t.T, t.N)); books = {k: {"cash": 1.0, "held": {}} for k in keys}; a = t.at("2009-06-01"); y0 = t.at("2010-12-20"); was = None
    for s in range(a, t.T):
        since = s - t.w0
        if s > a:
            x = {"tick": t.a["tk"][s], "nobuy": t.a["nobuy"][s], "nosell": t.a["nosell"][s]}
            for k, b in books.items():
                if "@" in k and since - 1 < int(k.split("@")[1]): continue
                iv.step(ie.rule(k), b, D, s, x, was if since > 0 and ie.looks(k, since - 1) else None)
        was = best(t, s) if since >= 0 else None
        if s >= y0:
            Y = ie.next_year(t.days[s]); plans = {k: {names[j]: v for j, v in ie.planned(k, books[k], D, s, was if ie.looks(k, since) else None).items()} for k in ie.of_year(voters, Y)}
            for n, v in ie.target(plans, Y).items(): W[s, col[n]] = v
        if s % 800 == 0: say(t.days[s].date())
    his = t.account(q["W"].astype("float64"), BAND); vb.show("the reviewer's targets", his, t); r = t.account(W, BAND); vb.show("the live code's targets, same account", r, t); vb.show("  no interest, as in the app", t.account(W, BAND, rate=0 * t.rate), t); vb.show("  double costs", t.account(W, BAND, cx=2.), t)
    a = t.b0; print("daily correlation with the reviewer's series", round(np.corrcoef(r["ret"][a:], his["ret"][a:])[0, 1], 4))

if mode == "account":
    q = pd.read_pickle(keep); t = vb.Table("new", ["new_refit"]); D = arrays(t); W = q["W"].astype("float64"); a = t.b0; T = t.T; C, adj, O = D["C"], D["adj"], D["O"]; R_, H_, L_ = (t.D[k][:T] for k in ("R", "H", "L")); names = D["names"]; col = {n: j for j, n in enumerate(names)}
    pr = np.load(vb.TAB["new"] / "data/panel.npz")["prev"][:T]; adjf = pd.DataFrame(np.where(np.isfinite(C), adj, np.nan)).ffill().to_numpy(); Rf = pd.DataFrame(R_).ffill().to_numpy(); cfg = sb._idx_cfg(); sb._idx_cfg = lambda: cfg; sb.impossible = lambda *x: False; now = {}
    sb._locked = lambda b, bar, side, day: bool(t.a["nobuy" if side == "buy" else "nosell"][now["t"], int(bar["j"])])
    L = copy.deepcopy(sb.BLANK) | {"cash": 1e8, "equity": 1e8, "peak": 1e8}; out = np.zeros(T); sent = 0
    for s in range(a, T):
        now["t"] = s; L["orders"] = [o for o in L["orders"] if o.get("waits")]; new = ie.orders({names[j]: W[s - 1, j] for j in np.flatnonzero(W[s - 1])}, dict(zip(names, D["value"][s - 1])), L, BAND); L["orders"] = [o for o in L["orders"] if o["sym"] not in {n["sym"] for n in new}] + new; bars = {}; sent += len(new)
        for k in set(L["positions"]) | {o["sym"] for o in L["orders"]}:
            j = col[k]
            if not np.isfinite(C[s, j]): continue
            sp = adj[s, j] / adjf[s - 1, j]; g = adj[s, j]; bars[k] = pd.Series(dict(open=O[s, j] / g, high=H_[s, j] / g, low=L_[s, j] / g, close=float(R_[s, j]), volume=1.0, prev=Rf[s - 1, j] / sp, split=sp if abs(sp - 1) > 2e-5 else 0.0, div=0.0, j=j))
        e = L["equity"]; sb.play(ie.BOOK, L, bars, str(t.days[s].date())); L["killed"] = None; out[s] = L["equity"] / e - 1; L["days"], L["trades"] = L["days"][-1:], L["trades"][-1:]
        if s % 500 == 0: say(t.days[s].date(), round(L["equity"] / 1e8, 2))
    no = 0 * t.rate; say("orders sent", sent)
    for n, r in (("reviewer, interest, always Rp 100m", t.account(W, BAND)["ret"]), ("reviewer, no interest", t.account(W, BAND, rate=no)["ret"]), ("reviewer, no interest, account grows", t.account(W, BAND, rate=no, cst=0)["ret"]), ("stock_book with my orders", out)): vb.show(n, r, t); print("      daily correlation with stock_book", round(np.corrcoef(r[a:], out[a:])[0, 1], 4))

if mode == "live":
    q = pd.read_pickle(keep); t = vb.Table("new", ["lab"]); names = [f"{n}.JK" for n in t.names]; FIX = json.loads(OUT.read_text(encoding="utf-8")); ks = [k for k in FIX["voters"]["2026"]]; on = np.ones(t.T, "uint8"); P = {}
    for kind, n in (("L", 40), ("N", 100)):
        x = np.zeros((t.T, t.N))
        for k in ks:
            if k[0] == kind: t.voter(int(kind == "N"), (lambda v: (v[0], int(v[1]), int(v[2]), int(v[3]), v[4], v[5]) if kind == "L" else v)(of(k)), off=int(k.split("@")[1]) if kind == "N" else 0, W=x, on=on, w=1 / n, start=None if kind == "N" else t.at("2009-06-01"))
        P[kind] = x
    days = t.days; say("table voters on the app's own net family"); pan = idx_panel.load(days[-1]); m = iv.frames(pan, nn.exchange(pan)); X = iv.signals(m); say("live panel", X["C"].shape)
    z = np.load(HERE.parent / "round19/ml_idx/out/nets_2026.npz"); nets = {k: z[k] for k in z.files}; nn.nets = lambda: nets; s0 = t.at(SNAP)
    D = arrays(t); D["days"] = days; seed, _ = play(t, D, ks, {s0}); state = {"day": SNAP, "books": seed[s0]}; w0 = t.w0; ie.FIXED = dict(FIX, anchor=str(days[s0 - (s0 - w0) % 5].date())); res = []
    for s in range(s0 + 1, t.T):
        i = X["days"].get_loc(days[s]) + 1; cut = {k: (v[:i] if k not in ("gate", "names") else [g[:i] for g in v] if k == "gate" else v) for k, v in X.items()}; c0 = time.time()
        state, plans = ie.play(state, {k: f.iloc[:i] for k, f in m.items()}, cut); one = {}
        for kind, n in (("L", 40), ("N", 100)):
            g = {}
            for k in ks:
                if k[0] == kind:
                    for nm, v in plans[k].items(): g[nm] = g.get(nm, 0) + v / n
            one[kind] = dense({k: v for k, v in g.items() if k in set(names)}, names)
        tab = .5 * P["L"][s] + .5 * P["N"][s]; tab = np.where(tab < iv.FLOOR, 0, tab); tab = tab * min(iv.STRETCH, 1 / max(tab.sum(), .01)); live = dense(ie.target(plans, 2026), names)
        res.append((days[s].date(), abs(one["L"] - P["L"][s]).sum(), abs(one["N"] - P["N"][s]).sum(), np.corrcoef(live, tab)[0, 1], live.sum(), tab.sum(), len(set(np.flatnonzero(live)) ^ set(np.flatnonzero(tab))), (tab > 0).sum(), time.time() - c0))
    r = pd.DataFrame(res, columns="day leaders_gap neural_gap corr live table names_off names sec".split()); print(r.iloc[::4].round(3).to_string()); print(r.drop(columns="day").describe().round(3).to_string()); say("done")
