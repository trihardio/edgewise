"""Can January see which version will do well? For every book and year: rank correlation over the versions between past Sharpe and next year's Sharpe, and where the pick landed. Argument: book. -> data/skill.csv"""
import sys
from common import *
import os
b = sys.argv[1]; LAB = str(H) + "/"; os.chdir(ROOT); sys.path.insert(0, LAB); head = lambda f, cut: open(LAB + f, encoding="utf-8").read().split(cut)[0]; y0 = None
if b == "carry":
    D0 = "scripts/research/round20/"; V = pd.read_pickle(D0 + "review_carry/data/grid_feas.pkl"); t = pd.read_parquet(D0 + "carry/data/tbill.parquet").tbill; t.index = pd.DatetimeIndex(t.index).tz_localize("UTC") if pd.DatetimeIndex(t.index).tz is None else t.index; V = V.sub(t.reindex(V.index, method="ffill") / 36500, axis=0); y0 = 2021
elif b == "calm": V = pd.read_parquet(RES / "round21/review_calm_coins/data/V_all.parquet"); y0 = 2022
elif b == "calm_bull": V = pd.read_parquet(RES / "round21/review_calm_coins/data/V_all.parquet"); V = V[[c for c in V if c.endswith("/bull")]]; y0 = 2022
elif b == "unlock": exec(head("unlock.py", "hr = {k"), globals()); V = R["2020-10-01":]; y0 = 2023
elif b == "miner": exec(head("miner.py", "v = SET[3]"), globals()); V = VV; y0 = 2023
elif b == "auction": exec(head("auction.py", "acc = lambda"), globals()); V = pd.DataFrame(globals()["V"], idx).sub(rf, axis=0); y0 = 2008
elif b == "crowd": exec(head("crowd.py", "acc = lambda"), globals()); V = pd.DataFrame(globals()["V"], ix)["2008":"2026-12-18"]; y0 = 2011
elif b == "quarter": V = pd.concat([pd.read_parquet(RES / f"round20/review_idx_ownership/data/b24_{w}.parquet")[c] for w, c in (("yahoo", slice(None, "2020-12-31")), ("exch", slice("2021", None)))]); y0 = 2013
elif b == "quarter_part1": V = pd.concat([pd.read_parquet(RES / f"round20/review_idx_ownership/data/b24_{w}.parquet")[c] for w, c in (("yahoo", slice(None, "2020-12-31")), ("exch", slice("2021", None)))]); V = V[[c for c in V if "|0|" in c]]; y0 = 2013
elif b in ("taiwan_main", "taiwan_tpex"):
    exec(head("taiwan.py", "def multi("), globals()); bo, y0 = {"taiwan_main": ("sii", 2007), "taiwan_tpex": ("otc", 2015)}[b]; A = core.panel(bo, extra_rev=fm()); _, Sc = core.scores(A, core.facts(A)); Rr = core.returns(A); V = pd.DataFrame({v: core.book(A, Sc[v[0]], Rr, v[1], v[2])[0] for v in core.VERS}, pd.DatetimeIndex(A["ent"])); V = V[str({"taiwan_main": 2004, "taiwan_tpex": 2012}[b]):].dropna()
elif b == "publication": exec(head("publication.py", "print(\"versions\""), globals()); V = pd.DataFrame({v: LS.book(d, o[v[0]], v[1], v[2]) for v in VS}, pd.DatetimeIndex(d.days))["2013":].dropna(); y0 = 2015
elif b == "flow": exec(head("flow2.py", "P2 = {").replace('open("scripts/research/round23/all_versions/flow.py", encoding="utf-8")', 'open(LAB + "flow.py", encoding="utf-8")'), globals()); V = pd.DataFrame({k: pnl(P, fn(L("blind_t2"))) for k, fn in LAY.items()})["2020-09":]; PAST = pd.DataFrame(HH)["2020-09":]; y0 = 2022
V = V.copy(); V.columns = range(V.shape[1]); PAST = globals().get("PAST", V); PAST.columns = range(PAST.shape[1]); rows = []
for y in range(y0, 2027):
    p, n = PAST[PAST.index.year < y], V[V.index.year == y]; s = (p.mean() if b == "carry" else p.mean() / p.std()).fillna(-9); q = (n.mean() / n.std()).fillna(0); g = (1 + n).prod() - 1; k = s.idxmax()
    rows.append(dict(book=b, year=y, versions=V.shape[1], ic=s.rank().corr(q.rank()), pick_pct=float((q <= q[k]).mean()), pick=100 * g[k], middle=100 * g.median(), mean=100 * g.mean()))
z = pd.DataFrame(rows); f = common_f = LAB + "data/skill.csv"; old = pd.read_csv(f) if os.path.exists(f) else z.iloc[:0]; pd.concat([old[old.book != b], z]).to_csv(f, index=False, float_format="%.3f")
print(f"{b:14s} versions {V.shape[1]:4d} years {len(z):2d} rank correlation past to next year {z.ic.mean():+.2f} (t {z.ic.mean() / z.ic.std() * len(z) ** .5:.1f}, up in {int((z.ic > 0).sum())}) | pick beats {100 * z.pick_pct.mean():.0f}% of the versions | pick {z['pick'].mean():.1f}, middle {z.middle.mean():.1f}, mean {z['mean'].mean():.1f}, pick - mean t {(z['pick'] - z['mean']).mean() / (z['pick'] - z['mean']).std() * len(z) ** .5:.1f}", flush=True)
sys.stdout.flush(); os._exit(0)
