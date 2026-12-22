"""1x beside each account, 2x costs (flat daily charge down to each reviewer's 2x figure), self-checks."""
from base import *
import base
X2 = dict(flow2=27.9, listing2=25.0, leaders=25.0, pyramid=25.6, state=14.5, nrank=19.7, nthree=30.0, engineA=20.6, cef=15.7)
R = panel(); C = R.copy()
for n, v in X2.items():
    s = pd.read_csv(R19 / F[n])["ret"]; days = R[n].first_valid_index(), R[n].last_valid_index(); T = ((days[1] - days[0]).days + 1) / 365; C[n] = R[n] - max(0, np.log1p(s).sum() / T - np.log1p(v / 100)) / 365
for o in ("flow1", "listing1"): r2 = pd.read_parquet(R18 / f"{o[:-1]}.parquet")["ret2"]; r2.index = pd.DatetimeIndex(r2.index).tz_localize(None).normalize(); C[o] = r2.reindex(R.index).where(R[o].notna()).fillna(0).where(R[o].notna())
for a, (menu, f, cap) in ACC.items(): print(a, "2x costs", st(run(C, menu, f, cap)[0]), "| crypto at 1x", st(run(R, menu, 1., cap)[0]))
Z = R.copy(); Z.loc["2024-01-01":] = 9.                                          # later data must not move earlier weights
for menu, f, cap in ACC.values(): a, b = alloc(R, 2024, menu, f, cap), alloc(Z, 2024, menu, f, cap); assert np.allclose(a[1], b[1]) and np.allclose(a[0], b[0])
x, _ = run(R, ["leaders"], 1., dict(id=1.)); assert np.allclose(x, R["2022":END].leaders); print("checks pass")
for a, (m, f, cap) in ACC.items(): print(a, "leave one out (yr, fall)", {o: tuple(st(run(R, [n for n in m if n != o], f, cap)[0])[k] for k in ("yr", "dd")) for o in ("flow2", "listing2")})
