"""Round 23 portfolio lab: round 22's account simulator (mix22.py, unchanged) with this round's books beside the old ones.

What is added, all of it off by default (check: with the additions off every number equals mix22.py):
  OVER     books that trade on spare day-time margin of the US account and take no money (nq_shares/port.py does the same). Size cut each day by the margin that the other US books use (us_use.parquet).
  KEEP     share of the coin money that stays on the exchanges; the rest earns the real 3-month bill rate (tested) or 3.6% (planned). An exchange that fails takes half of what is on the exchanges.
  SHOCK    corrected crash reading: Flow and Lean netted coin by coin, drawn from the live book's size on each day of 2024-26 (review_crash_guard/data/shock.csv). None: round 22's reading, both books' losses added up.
"""
import sys, inspect, warnings; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent; R23 = HERE.parent; sys.path.insert(0, str(R23.parent / "round22/portfolio"))
import mix22 as M
from mix22 import alloc as plain_alloc, C35, C40, END, CASH, FIN
ROOT = HERE.parents[3]; OVER, STATE = {}, dict(keep=1.)
b_ = pd.read_csv(ROOT / "data/cache/learn/fundamentals/fred-DTB3.csv"); BILL = pd.Series(pd.to_numeric(b_.iloc[:, 1], errors="coerce").values, pd.to_datetime(b_.iloc[:, 0])).dropna() / 36500
q_ = pd.read_csv(R23 / "review_crash_guard/data/shock.csv", parse_dates=["day"]); q_ = q_[(q_.book == "live") & (q_.day >= "2024-01-01")]; SHOCK, UP = q_.net.to_numpy(), .03 * q_.gross.to_numpy()


def alloc(R, year, menu, cap, fc=1., fu=1., how="E", days=364):
    w, m = plain_alloc(R, year, [n for n in menu if n not in OVER], cap, fc, fu, how, days)
    for n in menu:
        if n in OVER: w[n] = OVER[n] * m["us"]
    return w, m


plain_pots = M.pots
def pots(R, w, m, fu=1.):
    Z = plain_pots(R, w, m, fu)
    if STATE["keep"] < 1 and m["cr"] > 0: Z[:, 0] += (1 - STATE["keep"]) * BILL.reindex(R.index, method="ffill").fillna(0).to_numpy()
    return Z


s = inspect.getsource(M.forward)
def sub(a, b):
    global s
    assert s.count(a) == 1, a; s = s.replace(a, b)
sub("green=False, drag=None):", "green=False, drag=None, keep=1., bill=0., shock=None, up=None, paths=False):")
sub("deep = lost(w, m); loss = -lost(w, m, SHUT);", "deep = lost(w, m); loss = -lost(w, m, SHUT); HM = None\n    if shock is not None: k = np.random.default_rng(seed + 900).integers(0, len(shock), int(hit.sum())); z = np.where(shock[k] > keep - up[k], keep, shock[k]); HM = np.zeros((N, days), np.float32); HM[hit] = -z; deep, loss = float(np.mean(shock)), -float(np.mean(shock))\n   ")
sub("r = np.where(hit, loss, r)", "r = np.where(hit, loss if HM is None else HM, r + (1 - keep) * bill / 365)")
sub(">= out[:, k][:, None]), .5, 1.)", ">= out[:, k][:, None]), 1 - keep / 2, 1.)")
sub("    if green:", "    if paths: o['W'] = val\n    if green:")
exec(compile(s, "forward23", "exec"), M.__dict__); M.alloc = alloc; M.pots = pots
summ, gain, added, colours, boot, chain, forward = M.summ, M.gain, M.added, M.colours, M.boot, M.chain, M.forward


def ser(x): return M.day(pd.DataFrame(dict(d=x.dropna().index.astype(str), r=x.dropna().to_numpy())))
def world(low=0, extra=()):
    """R, R2, T, D with this round's books. low=1: memecoins at 0.15% a side. extra: (name, place, series 1x, series 2x, h, expected, currency)"""
    R, R2 = (pd.read_parquet(M.P / f"data/{k}.parquet") for k in ("R", "R2")); ix = R.index; f = M.fx().pct_change(); C = pd.read_parquet(HERE / "data/coin.parquet"); I = pd.read_parquet(HERE / "data/idx.parquet"); U = pd.read_parquet(HERE / "data/us.parquet"); B = []
    for old, a, b, e in (("old", "flow_old", "lean_old", None), ("gap", "flow_gap", "lean_gap", None), ("net", "flow_gap", "lean_gap", "net"), ("bgap", "flow_gap", "both_gap", None), ("bnet", "flow_gap", "both_gap", "netboth")):
        x = []
        for m in (1, 2):
            p, q = ser(C[f"{a}_{low}{m}"]), ser(C[f"{b}_{low}{m}"])
            if e: d = (ser(C[f"{e}_{low}{m}"]) - .56 * p - .44 * q).reindex(p.index).fillna(0); p, q = p + d, q + d.reindex(q.index)          # the netted account, split over the two books: 0.56 and 0.44 of them give it back exactly
            x.append((p, q))
        B += [(f"f_{old}", "cr", x[0][0], x[1][0], .75, None, "USD"), (f"l_{old}", "cr", x[0][1], x[1][1], .5, .275, "USD")]
    B += [(n, "id", ser(I[a + "_1"]), ser(I[a + "_2"]), .5, c, "IDR") for n, a, c in (("v_old", "vote_old1", .233), ("v_new", "vote_new1", .233), ("t_old", "three_old", .278), ("t_new", "three_new", .278))]
    B += [(n, "us", ser(U[n + "_1"]), ser(U[n + "_2"]), .5, None, "USD") for n in ("fd_old", "fd_new", "desk", "desk_new", "desk_nosess")] + list(extra)
    for n, pl, x, y, h, c, cur in B:
        if n not in M.NAMES: M.NAMES.append(n)
        M.ALL[n] = (None, pl, 0, h, None, 0, c, cur, "now"); M.PL[n] = pl; M.G[n] = dict(f=1.5, l=.9).get(n[0], 1.) if pl == "cr" else 0.; M.WHEN[n] = "now"
        for Z, v in ((R, x), (R2, y)): Z[n] = ((1 + v) * (1 + f.reindex(v.index).fillna(0)) - 1 if cur == "IDR" else v).reindex(ix)
        if pl == "cr": M.CRASH[n] = .27 if n[0] == "f" else .28; M.PROXY[n] = "flow1" if n[0] == "f" else "lean_hist"
    use = list(dict.fromkeys(M.N6 + ["lean_hist"] + [b[0] for b in B])); T = M.plan(R, use); T["x2"] = (np.log1p(R.loc[:END, T.index]).mean() - np.log1p(R2.loc[:END, T.index]).mean()) * 365; D = M.dense(R, use); return R, R2, T, D


USE = pd.read_parquet(HERE / "data/us_use.parquet")
def used(w, m, desk, small=.5, moc=False):
    """margin in use inside the day, as a share of the US money: 3x funds 90%, small companies `small`, hedge 30%, Report Day and held Session Reports 50%. moc: also what Session Reports will buy at that day's close"""
    p = "" if desk.startswith("desk") else "fd_"; q = USE; x = small * q[p + "lots"] + .3 * q[p + "hedge"] + .5 * q[p + "report"] + .5 * q[p + "session"] + (.5 * q[p + "bought"] if moc else 0); return w.get("engineA", 0.) / m["us"] * .9 + w[desk] / m["us"] * x


def put_day(R, R2, T, D, menu, cap, fc, fu, size=1., small=.5, moc=False, qm=.30, name="dayh"):
    """The Nasdaq day half on spare margin: size each day = min(size, (1 - margin used)/30%), with the weights of that year."""
    V = R23 / "review_nq_shares/data"; d = [M.day(pd.read_csv(V / f)) for f in ("day_mine.csv", "day_mine_x2.csv")]; desk = next(n for n in menu if n.startswith(("desk", "fd_")) or n == M.FN); OVER.pop(name, None); room = pd.Series(1., d[0].index); cut = []
    for y in range(2020, 2027):
        w, m = plain_alloc(R, max(y, 2022), [n for n in menu if n not in OVER and n != name], cap, fc, fu); u = used(w, m, desk, small, moc); r = ((1 - u) / qm / size).clip(0, 1).reindex(room.index).ffill().fillna(1.); k = room.index.year == y; room[k] = r[k]
    R, R2 = R.copy(), R2.copy(); T, D = T.copy(), D.copy(); M.PL[name] = "us"; M.G[name] = 0.; M.WHEN[name] = "now"; M.ALL[name] = (None, "us", 0, .6, None, 0, None, "USD", "now")
    if name not in M.NAMES: M.NAMES.append(name)
    for Z, x in ((R, d[0]), (R2, d[1])): z = (x * room).reindex(R.index); i = (R.index >= x.index[0]) & (R.index <= END); z[i] = z[i].fillna(0); Z[name] = z
    t = M.plan(R, [name]).loc[name].copy(); r = R.loc[:END, name].dropna(); y = r["2022":]; mu = min(r.mean(), y.mean()) * 365; se = t.vol / t.years ** .5
    t["mean"], t["a"], t["b"] = mu, mu * t.years / (t.years + 2) * .6, r.mean() * 365 - 1.75 * se; t["plan"] = min(t.a, t.b); t["x2"] = (np.log1p(R.loc[:END, name]).mean() - np.log1p(R2.loc[:END, name]).mean()) * 365
    T.loc[name] = t.reindex(T.columns); D[name] = M.dense(R, [name])[name]; OVER[name] = size; STATE["cut"] = round(100 * float((room["2022":] < .999).mean()), 1); STATE["room"] = room; return R, R2, T, D


SEEDS = (7, 8, 9, 10, 11)
def row(W, name, menu, cap=C40, fc=1., fu=1., read="old", keep=1., seeds=SEEDS, N=4000, green=False, tested=True, two=True, **kw):
    """One account. read: old = round 22's crash reading, net = both coin books netted. keep below 1: the rest of the coin money in bills."""
    R, R2, T, D = W; STATE["keep"] = keep; w, m = M.alloc(R, 2027, menu, cap, fc, fu); a = dict(keep=keep, bill=.036, **(dict(shock=SHOCK * fc, up=UP * fc) if read == "net" else {})) | kw
    o = dict(name=name); f = [M.forward(D, T, w, m, fu, N=N, seed=k, green=green, **a) for k in seeds]; g = pd.DataFrame(f).mean(); o |= dict(plan=round(g.yr, 2), lo=round(g.lo, 1), hi=round(g.hi, 1), fall=round(g.dd, 1), bad=round(g.dd_bad, 2), wm=round(g.wm, 1), wmbad=round(g.wm_bad, 1), half=round(g.half, 2), down=round(g.down, 1))
    if two: q = pd.DataFrame([M.forward(D, T, w, m, fu, N=N, seed=k, drag=T.x2, green=green, **a) for k in seeds]).mean(); o |= dict(plan2=round(q.yr, 2), bad2=round(q.dd_bad, 2), half2=round(q.half, 2)) | ({"x2_" + k: round(float(q[k]), 1) for k in q.index if k.startswith(("g_", "run_", "wd"))} if green else {})
    if tested: x = chain(R, menu, cap, fc, fu); x2 = chain(R2, menu, cap, fc, fu); s = summ(x); o |= {"t_" + k: s[k] for k in ("yr", "sr", "dd", "wm", "exbest", "years")} | dict(t_x2=summ(x2)["yr"]); o["x"], o["x2"] = x, x2
    if green: o |= {k: round(float(g[k]), 1) for k in g.index if k.startswith(("g_", "run_", "wd", "ww"))}
    o["f"] = [(z["yr"], z["dd_bad"]) for z in f]; o["q"] = [(q_.yr, q_.dd_bad) for q_ in ()]; o["w"], o["m"] = w, m; STATE["keep"] = 1.; return o


def add(r, b, two=False):
    """planned points a year at the bad-case fall of b, by seed: mean, least, most"""
    if two: return round(((r["plan2"] - 4) / r["bad2"] / ((b["plan2"] - 4) / b["bad2"]) - 1) * (b["plan2"] - 4), 1)
    z = [((p - 4) / d / ((q - 4) / e) - 1) * (q - 4) for (p, d), (q, e) in zip(r["f"], b["f"])]; return round(float(np.mean(z)), 1), round(min(z), 1), round(max(z), 1)


ACC = dict(steady=(C35, 1., 1.), aggressive=(C40, 2., 1.), moonshot=(C40, 2.25, 1.25)); KEEP = dict(steady=.5, aggressive=.6, moonshot=.7)
