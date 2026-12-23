"""Fresh years for the seller: July 2019 to December 2020, the state measured on spot pairs (fr1), DVOL proxy from traded options. Nothing chosen here."""
import io, contextlib
from op6 import *
import op6
with contextlib.redirect_stdout(io.StringIO()):
    sys.modules["lib"] = cl; import fr1
r, u = fr1.r, fr1.u80; x = r.where(u); m = x.mean(axis=1); zz = (r / r.rolling(30, min_periods=20).std()).where(u); z2 = zz.mean(axis=1) ** 2
Fs = pd.DataFrame({"corr30": m.rolling(30).var() / x.rolling(30, min_periods=20).var().mean(axis=1), "corrz": z2.rolling(20).mean(), "corr90": z2.rolling(90, min_periods=60).mean()}); op4.F = Fs; SP = op4.state(["corr30", "corrz", "corr90"]); op4.F = F1; PE = op4.state(["corr30", "corrz", "corr90"])
a = pd.concat([Fs, F1], axis=1, keys=["spot", "perp"]).dropna()["2020-04":]; print("spot and perp facts agree, corr:", {k: round(a["spot"][k].corr(a["perp"][k]), 2) for k in Fs}, len(a))
SG_ = pd.concat([SP[:"2020-08-30"], PE["2020-08-31":].where(PE["2020-08-31":].notna())]); SG_ = SG_.ffill(limit=5); print("state known from", SG_.first_valid_index().date(), "mean by quarter", SG_["2019-07":"2021-03"].resample("QE").mean().round(2).to_list())
def sell2(sig, st=SELL, dv=True, a=.25, b=.75, cm=1., span=("2019-07", "2020-12")):
    o = 0
    for c in ("BTC", "ETH"):
        fr, ix, d = W[c]; w = np.nan_to_num(ramp(d[fr], a, b)) if dv else np.ones(len(fr))
        if sig is not None: w = np.minimum(w, np.nan_to_num(ramp(sig.reindex(ix).to_numpy()[fr], a, b)))
        for k in st: o = o + pd.Series(w @ W[(cm, c, *k)] / 2 / len(st), ix)
    return o[span[0]:span[1]]
if __name__ == "__main__":
    for nm, s in (("DVOL only", sell2(None)), ("both keys", sell2(SG_)), ("both keys .6", sell2(SG_, a=.6, b=.6001)), ("both keys 2x costs", sell2(SG_, cm=2.)), ("DVOL high, state LOW", sell2(1 - SG_)), ("state only", sell2(SG_, dv=False)), ("always", sell2(None, dv=False)), ("both keys IB 7", sell2(SG_, [("IB50/10", 7)])), ("DVOL only IB 7", sell2(None, [("IB50/10", 7)]))): log("seller_fresh", nm + " 2019-07 to 2020", s)
    for t in (.4, .5, .6):
        for c in ("BTC", "ETH"):
            fr, ix, d = W[c]; h = (d[fr] >= t) & (SG_.reindex(ix).to_numpy()[fr] >= t); y = ix[fr]; p = W[(1., c, "IB50/10", 7)].sum(1); print(f"{c} both >= {t}: Fridays by year", pd.Series(h).groupby(y.year).sum().to_dict(), "iron fly 7d % a trade by year", (100 * pd.Series(p[h]).groupby(y.year[h]).mean()).round(2).to_dict(), "win", round((p[h] > 0).mean(), 2), "| other Fridays", round(100 * p[~h].mean(), 2))
