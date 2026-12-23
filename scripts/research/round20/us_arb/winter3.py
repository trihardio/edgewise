"""Winter Shield: luck checks with no fund skill, rough-month spreads, capped moves; and whether skipping funds after their own tender or during a rights sale helps. Fixed January 2027 setting, window 15 December to 31 January at 2x."""
from stress import *; import stress, rebal; stress.book = rebal.bookq     # equal slots every quarter
def wn(z, c=.0025): z = z["2003":]; md = z.index.month * 100 + z.index.day; k = pd.Series(((md >= 1215) | (md <= 131)).astype(float), z.index); return (z + k * (z - BIL.reindex(z.index).fillna(0) - .015 / 252) - k.diff().abs().fillna(0) * c)["2006":]
e = np.where(elig, ens, np.nan); y, raw = one(e); show("fixed setting, Shield", y); show("fixed setting, Winter", wn(y)); C = p["C"].astype("f8")
cr = 1 + 2 * G["vol20"].to_numpy()[:, None]; show("spreads x3 in rough months", wn(one(e, C=C * cr)[0])); show("daily moves capped at 5%", wn(one(e, Rx=np.clip(R, -.05, .05))[0]))
y2 = sized(avg, None, [], None, None, .20, 40, 1.0)[0]; show("average fund, Winter", wn(y2)); sp = sized(E.SPY.fillna(0), None, [], None, None, .20, 40, 1.0, fund_cost=.0005)[0]; show("SPY sized 20%, Winter", wn(sp))
g = np.random.default_rng(8); o = []
for i in range(20): nz = np.repeat(g.normal(0, .01, (T // 63 + 1, R.shape[1])), 63, 0)[:T]; o.append(st(wn(one(np.where(elig, nz, np.nan))[0])))
o = pd.DataFrame(o); print("random funds with the same Winter: median %.1f%% best %.1f%% | Sharpe median %.2f best %.2f | fall median %.0f%%" % (o.cagr.median(), o.cagr.max(), o.sr.median(), o.sr.max(), o.dd.median()), flush=True)
def mask(z, f, a, b):
    z = z.copy(); ev = pd.read_parquet(D / f)
    for i, j in zip(ev.i, ev.j): z[i + a:i + b, j] = np.nan
    return z
z = mask(e, "ceft_ev.parquet", 18, 42); show("no funds after own tender", wn(one(z)[0]))
if (D / "rights_ev.parquet").exists(): show("no funds in a rights sale", wn(one(mask(e, "rights_ev.parquet", 0, 25))[0])); show("neither", wn(one(mask(z, "rights_ev.parquet", 0, 25))[0]))
