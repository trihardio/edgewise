"""Weekend Snapback: monthly rolling choice, stress, placebo on weekdays, luck, hedge."""
from wkd2 import *
import wkd2
ix, P = load(); V = {(m, x, e): sim(P, ix, x, m, e) for m, x, e in itertools.product(("dev", "rel"), (.015, .02, .03, .04, .06), (46, 56, 61))}
def roll(V, a=7):
    X = pd.DataFrame({k: v[0] for k, v in V.items()}); out = []; pk = []
    for mo in range(a, 13):
        tr = X[X.index.month < mo]; tr = tr[tr.index.year == 2026]; s = tr.mean()/tr.std().clip(lower=1e-4); k = s.idxmax(); pk.append(k); out.append(X.loc[(X.index.month == mo) & (X.index.year == 2026), [k]].iloc[:, 0])
    return pd.concat(out), pk
d, pk = roll(V); x = d.to_numpy(); mo = d.groupby(d.index.month).sum()*100; wk = pd.Series(x, d.index).resample("W-WED").sum(); wk = wk[wk != 0]; print("rolling by month, July to 22 December 2026:", f"sum {x.sum()*100:.1f}% SR {st(x)[1]:.2f} dd {st(x)[2]:.1f} weekends {len(wk)} t {wk.mean()/wk.std()*len(wk)**.5:.1f} without best 3 weekends {(wk.sum()-wk.nlargest(3).sum())*100:.1f}%", mo.round(1).to_dict(), pk)
print("all 30 versions, whole 2026: share positive", np.mean([v[0].sum() > 0 for v in V.values()]), "median sum", round(np.median([v[0].sum() for v in V.values()])*100, 1), "%")
for kw in (dict(cost=.003), dict(delay=1), dict(minliq=5e6), dict(minliq=2e7), dict(hedge=True), dict(side=1), dict(side=-1), dict(slots=5), dict(slots=20), dict(tgt=.5), dict(tgt=1.0), dict(types={"EQUITY"}), dict(types={"COMMODITY"}), dict(types={"HK_EQUITY", "KR_EQUITY", "TW_EQUITY", "CN_EQUITY"}), dict(h1=12), dict(h0=12), dict(h0=24)): line(f"dev x3 mon09 {kw}", *sim(P, ix, .03, "dev", 56, **kw))
base, r = V[("dev", .03, 56)]; q = P["qv"].to_numpy(); S_ = list(P["o"]); vol = [q[ix.get_loc(a.w)+a.h, S_.index(a.s)] for a in r.itertuples()]; print("traded in the entry hour, dollars: quartiles", np.nanquantile(vol, [.25, .5, .75]).round(-3))
# placebo: the same clock on Tuesday-Wednesday, when the market is open in between
class I2: pass
for sh, nm in ((3, "Tuesday"), (2, "Wednesday")):
    ix2 = ix+pd.Timedelta(days=sh); D2, R2 = sim(P, ix2, .03, "dev", 56); line(f"placebo: clock moved so the 'weekend' starts {nm}", D2, R2)
