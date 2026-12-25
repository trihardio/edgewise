"""Round 22's six-book account with these switches: net, the crash-day loss of the coin side against round 22's figure; keep, the share of the crypto money that stands on the exchanges (the rest is safe from a crash and from a failing exchange);
nex, the number of exchanges; and changed coin books. A changed book moves its planned return by the full tested difference when that is a loss, and by round 22's cut for luck when it is a gain."""
import sys, inspect; from pathlib import Path
_h = Path(__file__).resolve().parent; sys.path.append(str(_h.parents[1] / "round22/portfolio")); import mix22 as m; from mix22 import *
_R, _R2, _T, _D = data(); KEEP, NET, NEX = [1.], [1.], [2]; _lost0 = m.lost; _src = inspect.getsource(m.forward); assert [_src.count(k) for k in (".5, 1.)", "(N, 2)", "for k in (0, 1)")] == [1, 2, 1]


SHF, WORK = [None], [0.]
def lost(w, mm, shut={}): return min(KEEP[0], (NET[0] if SHF[0] is None or not shut else SHF[0]) * _lost0(w, mm, shut))


_alloc0 = m.alloc
def alloc(*a, **k):          # WORK: share of the crypto money outside the exchanges that is lent to the IDX and US books
    w, mm = _alloc0(*a, **k); f = 1 + WORK[0] * (1 - KEEP[0]) * mm["cr"] / max(mm["id"] + mm["us"], 1e-9); w, mm = w.copy(), mm.copy(); w[PL[w.index] != "cr"] *= f; mm[["id", "us"]] *= f; return w, mm
_g = m.__dict__; _g.update(KEEP=KEEP, NEX=NEX, lost=lost, alloc=alloc); exec(_src.replace(".5, 1.)", "1 - KEEP[0] / NEX[0], 1.)").replace("(N, 2)", "(N, NEX[0])").replace("for k in (0, 1)", "for k in range(NEX[0])"), _g)          # a failing exchange takes 1/n of the money that stands on the exchanges
H6 = dict(flowc=.75, lean_two=.5)


def account(new=None, new2=None, net=1., keep=1., cash=0., nex=2, shut=None, work=0., fc=2., fu=1., N=8000, crash=None, seeds=(7, 8)):
    """new: {book: changed daily returns} at normal costs, new2 the same at double costs; cash: yearly interest on the crypto money that stands outside"""
    R, R2, T = _R.copy(), _R2.copy(), _T.copy(); kw = {} if crash is None else dict(crash=crash)
    for n, s in (new or {}).items():
        a = _R[n].dropna(); d = (s - a).reindex(a.index).fillna(0); R[n] = (a + d).reindex(R.index); R2[n] = ((new2 or {}).get(n, _R2[n].dropna() + d)).reindex(a.index).fillna(0).reindex(R2.index); k = float(d[:END].mean() * 365); yrs = len(a) / 365
        T.loc[n, "plan"] += k if k < 0 else k * H6[n] * yrs / (yrs + 2); T.loc[n, "mean"] += k; T.loc[n, "vol"] *= float((a + d)["2022":].rolling(5).sum().std() / a["2022":].rolling(5).sum().std()); T.loc[n, "x2"] = float((np.log1p(R[n].dropna()[:END]).mean() - np.log1p(R2[n].dropna()[:END]).mean()) * 365)
    D = _D
    if new:
        D = _D.copy()
        for n in new: D[n] = D[n] + (R[n] - _R[n]).reindex(D.index).fillna(0)
    KEEP[0], NET[0], NEX[0], SHF[0], WORK[0] = keep, net, nex, shut, work; w, mm = alloc(R, 2027, N6, C40, fc, fu); add = 100 * cash * (1 - keep) * (1 - work) * mm["cr"]
    x = chain(R, N6, C40, fc, fu); s = summ(x); x2 = summ(chain(R2, N6, C40, fc, fu))["yr"]; f = pd.DataFrame([m.forward(D, T, w, mm, fu, N=N, seed=k, **kw) for k in seeds]).mean(); h = m.forward(D, T, w, mm, fu, "half", N=N, **kw); z = m.forward(D, T, w, mm, fu, N=N, drag=T["x2"], **kw)
    o = dict(yr=s["yr"] + add, sr=s["sr"], dd=s["dd"], x2=x2 + add, plan=f.yr + add, bad=f.dd_bad, fall=f.dd, half=f.half, h_plan=h["yr"] + add, h_half=h["half"], plan2=z["yr"] + add, lost=100 * lost(w, mm), money="/".join(f"{100*v:.0f}" for v in mm), x=x, x2s=chain(R2, N6, C40, fc, fu), years=s["years"]); KEEP[0], NET[0], NEX[0], SHF[0], WORK[0] = 1., 1., 2, None, 0.; return o


def added(r, b, k="plan"): return ((r[k] - 4) / r["bad"] / ((b[k] - 4) / b["bad"]) - 1) * (b[k] - 4)
