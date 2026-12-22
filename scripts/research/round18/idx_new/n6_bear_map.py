"""N6: what holds while IHSG is in its bear label (close and SMA50 under SMA200)? Design 2005-2019, absolute and excess forward returns of
the top and bottom fifth of each fact, bought one session late, odd and even quarters apart. Net = minus 1.4%."""
import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "round17/idx"))
from lib import *
OUT = pathlib.Path(__file__).resolve().parent / "out"
m = load(); f = feats(m); Cf, idx, X = m["Cf"], m["Cf"].index, m["X"]
s50, s200 = X.rolling(50).mean(), X.rolling(200).mean()
bear = (X < s200) & (s50 < s200); mixed = ~bear & ~m["bull"]
print("bear share", round(bear["2005":].mean(), 3), "bear quarters", bear["2005":].groupby(idx.to_period("Q")[idx >= "2005"]).mean().gt(.3).sum())
sm = json.load(open(ROOT / "data/cache/stock/sector-map.json")); sm = sm.get("map", sm)
facts = {k: v for k, v in f.items() if k not in ("price",)}
facts["dd60"] = Cf / Cf.rolling(60, min_periods=50).max() - 1
xr = X.pct_change(); down = xr < xr.rolling(250).quantile(.2)
facts["downday"] = m["ret"].where(down, axis=0).rolling(250, min_periods=30).mean()      # mean return on the index's worst fifth of days
facts["rs60"] = (Cf / Cf.shift(60)).div(X / X.shift(60), axis=0)
rows = []; days = np.where(idx >= "2005-01-01")[0][::5]
U = m["liq"] | m["mid"]
for tier, u in (("liq", m["liq"]), ("1bn+", U)):
    for h in (20, 60):
        fw = 100 * (Cf.shift(-1 - h) / Cf.shift(-1) - 1); y = fw.where(u).iloc[days]
        for reg, lab in (("bear", bear), ("mixed", mixed), ("bull", m["bull"])):
            yy = y[lab.iloc[days].to_numpy()]; yy = yy[yy.notna().sum(axis=1) >= 15]; o = odd(yy.index)
            base = yy.mean(axis=1); rows.append([tier, h, reg, "ALL", "", base[o].mean(), base[~o].mean(), 0, 0, 0, len(yy), 0])
            for n, F in facts.items():
                rk = F.reindex(yy.index).where(yy.notna()).rank(axis=1, pct=True)
                for side, pick in (("top", rk > .8), ("low", rk <= .2)):
                    a = yy.where(pick).mean(axis=1).dropna()
                    if len(a) < 40: continue
                    oo = odd(a.index); g = a.groupby(a.index.to_period("Q")).mean()
                    rows.append([tier, h, reg, n, side, a[oo].mean(), a[~oo].mean(), (a - base.reindex(a.index)).mean(), g.mean() / (g.std() / np.sqrt(len(g))), np.nanmedian(yy.where(pick)), len(a), (g > 1.4).mean()])
T = pd.DataFrame(rows, columns="tier h reg fact side abs_odd abs_even excess t_q median n q_pos".split()).round(2); T.to_csv(OUT / "n6_bear_map.csv", index=False)
pd.set_option("display.width", 200)
print(T[T.fact == "ALL"].to_string(index=False))
b = T[(T.reg == "bear") & (T.fact != "ALL")].assign(worst=lambda d: d[["abs_odd", "abs_even"]].min(axis=1)).sort_values("worst", ascending=False)
for t in ("liq", "1bn+"):
    for h in (20, 60): print(b[(b.tier == t) & (b.h == h)].head(6).to_string(index=False))
