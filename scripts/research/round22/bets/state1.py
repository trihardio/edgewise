"""State petrol changes, values only up to 30 November: how predictable is tomorrow's bucket? state1.py"""
from lib import *
L = pd.read_parquet(D / "data/wide/list_state.parquet"); L["st"] = L.s.str[-2:]; L["d"] = pd.to_datetime(L.e.str.split("-").str[1], format="%y%b%d"); L["x"] = pd.to_numeric(L.x, errors="coerce"); L["b"] = L.t.str.split("-").str[-1]
C = L.groupby(["d", "st"]).x.first().unstack(); C = C[C.index <= "2026-11-30"]; print("days", len(C), C.index[0].date(), "states", C.shape[1], "missing", int(C.isna().sum().sum()), "largest", C.abs().max().max())
cut = lambda x: pd.cut(x, [-99, -1.5 + 1e-9, -.5 + 1e-9, .5 - 1e-9, 1.5 - 1e-9, 99], labels=["LD", "SD", "MC", "SI", "LI"]); S = C.stack(); print("bucket share", cut(S).value_counts(normalize=True).round(3).to_dict())
y = L[(L.r == "yes") & (L.d <= "2026-11-30")]; z = y.assign(m=cut(y.x).astype(str)); print("bucket by value equals the settled one:", round((z.m == z.b).mean(), 4), z[z.m != z.b][["t", "x", "m"]].head(5).values.tolist())
m = C.mean(axis=1); print("national mean change by day", m.round(2).tolist())
for k in (1, 2, 3, 7): a = C.shift(k).stack(); j = pd.concat([S, a], axis=1).dropna(); w = pd.concat([(C.sub(m, axis=0)).stack(), (C.sub(m, axis=0)).shift(k).stack()], axis=1).dropna(); print(f"lag {k}: corr {j.corr().iloc[0, 1]:+.2f}, without the national part {w.corr().iloc[0, 1]:+.2f}", end=" | ")
print("\nnational lag 1", round(m.autocorr(1), 2)); big = C.shift(1) > 3; print("day after a rise above 3c: mean", C[big].stack().mean().round(2), "n", int(big.sum().sum()), "| states by sd", C.std().sort_values(ascending=False).round(1).head(14).to_dict())
