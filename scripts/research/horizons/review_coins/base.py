"""The +2.6% comes from the coin's own past share of beating Bitcoin. Rebuild that share from my panel and vary what should not matter."""
import numpy as np
import pandas as pd

O = "scripts/research/horizons/review_coins/"
th = pd.read_parquet("data/results/research/horizons/coins_test_beat_1m.parquet")
th["t"] = th.date.dt.tz_localize("UTC")
th["sym"] = [k + "~0" if "#" not in k else k.split("#")[0] + "~" + str(int(k.split("#")[1]) - 1) for k in th.key]
p = pd.read_parquet(O + "panel.parquet", columns=["t", "sym", "n", "listed", "y1m", "b_1m"])
p = p[p.y1m.notna() & (p.sym != "BTCUSDT~0")].reset_index(drop=True)
p["end"], p["u"], p["ret"] = p.t + pd.Timedelta(days=30), (p.b_1m > 0).astype(float), np.expm1(p.y1m.astype(float))
p["ok"] = p.listed & (p.n >= 120)
p = p.merge(th[["t", "sym", "base", "mod"]], on=["t", "sym"], how="left")
code = pd.factorize(p.sym)[0]
T0 = pd.Timestamp("2022-07-01", tz="UTC")


def share(cuts, rows, peek=False, k=10):
    """Own share blended with everyone's at each refresh date in `cuts`; `peek` uses the forecast date in place of the outcome date."""
    out = np.full(len(p), np.nan)
    for a, b in zip(cuts, [*cuts[1:], pd.Timestamp("2027-06-01", tz="UTC")], strict=True):
        now = ((p.t >= a) & (p.t < b)).to_numpy()
        past = ((p.t if peek else p.end) < a).to_numpy() & rows
        mine = past & (p.t >= a - pd.Timedelta(days=1210)).to_numpy()
        n = np.bincount(code[mine], minlength=code.max() + 1) / 6
        u = np.bincount(code[mine], p.u[mine], minlength=code.max() + 1) / 6
        out[now] = ((u + k * p.u[past].mean()) / (n + k))[code[now]]
    return out


def spread(v, sel, tie="first"):
    e = p[sel & np.isfinite(v)].assign(v=v[sel & np.isfinite(v)])
    r = e.groupby("t").v.rank(pct=True, method=tie)
    s = 100 * (e.ret[r > .8].groupby(e.t).mean() - e.ret[r <= .2].groupby(e.t).mean())
    m = s.groupby(s.index.strftime("%Y")).mean().round(1).to_dict()
    return f"{s.mean():+.2f} {m}"


ok, test = p.ok.to_numpy(), (p.ok & (p.t >= T0)).to_numpy()
yr = [pd.Timestamp(f"{y}-01-01", tz="UTC") for y in range(2019, 2027)]
b = share(yr, ok)
i = test & p.base.notna().to_numpy()
print("my January share against theirs: largest gap", round(float(np.abs(b[i] - p.base[i]).max()), 5))
print("January, listed rows", spread(b, test), "| average ties", spread(b, test, "average"))
print("tied at everyone's share: part of rows", round(float(np.mean([(g.round(6) == g.round(6).mode()[0]).mean() for _, g in pd.Series(b[test]).groupby(p.t[test].to_numpy())])), 2))
for mo in (2, 4, 7, 10):
    print("refreshed each month", mo, spread(share([pd.Timestamp(f"{y}-{mo:02d}-01", tz="UTC") for y in range(2018, 2027)], ok), test))
mon = list(pd.date_range("2019-01-01", "2026-11-01", freq="MS", tz="UTC"))
print("refreshed every month", spread(share(mon, ok), test))
print("January, every row not only listed", spread(share(yr, np.ones(len(p), bool)), test))
print("January, peek (outcome not finished)", spread(share(yr, ok, True), test), "| monthly, peek", spread(share(mon, ok, True), test))
mod = p["mod"].to_numpy()
fit = 2 * mod - p.base.to_numpy()
print("theirs as is", spread(mod, test), "\n their fitted part + monthly share", spread(fit + share(mon, ok), test), "\n their fitted part alone", spread(fit, test))
old = np.isfinite(b) & (np.bincount(code[ok], minlength=code.max() + 1)[code] > 0)
has = np.zeros(len(p), bool)
for y in range(2022, 2027):
    a = pd.Timestamp(f"{y}-01-01", tz="UTC")
    known = np.unique(code[ok & (p.end < a).to_numpy()])
    has |= (p.t.dt.year == y).to_numpy() & np.isin(code, known)
print("only coins with a share of their own", spread(b, test & has), "| coins listed since January: mean 30-day", round(100 * p.ret[test & ~has].mean(), 2), "others", round(100 * p.ret[test & has].mean(), 2), "part", round((~has)[test].mean(), 2))
