"""Shares of listed football clubs around their matches: last close before kick-off, next open, next close, and the week after. Against the home index, clustered by day."""
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
D = Path(__file__).parent / "data/foot"; X = {"DE": ("Europe/Berlin", 17.5, "^GDAXI"), "MI": ("Europe/Rome", 17.5, "FTSEMIB.MI"), "AS": ("Europe/Amsterdam", 17.5, "^AEX"), "LS": ("Europe/Lisbon", 16.5, "^STOXX"), "L": ("Europe/London", 16.5, "^FTAS"), "IS": ("Europe/Istanbul", 17.5, "XU100.IS"), "PA": ("Europe/Paris", 17.5, "^FCHI"), "CO": ("Europe/Copenhagen", 17., "^OMXC25"), "US": ("America/New_York", 16., "^GSPC")}
def px(s): d = pd.read_csv(D / "p" / f"{s}.tsv", sep="\t", header=None, names=["d", "o", "h", "l", "c", "a", "v"], parse_dates=["d"]).drop_duplicates("d").set_index("d").dropna(subset=["c"]); k = d.a / d.c; d["o"] *= k; d["c0"] = d.c; d["c"] = d.a; return d
def kind(lg, sea):
    s = f"{lg} {sea}"
    if "Friend" in s: return "friendly"
    if "Champions League" in s and "Qual" not in s: return "ucl"
    if any(k in s for k in ("Europa", "Conference", "UEFA Cup", "Cup Winners")): return "uel"
    if any(k in s for k in ("Cup", "Pokal", "Coppa", "Ta", "Coupe", "Shield", "Super", "Trophy", "Qual", "KNVB")): return "cup"
    return "league"
def load():
    out = []
    for f in sorted({p.name.rsplit("_", 1)[0] for p in (D / "m").glob("*.tsv")}):
        ex = f.split(".")[-1] if "." in f else "US"; tz, cl, ix = X[ex]; p = px(f); g = px(ix); lg = np.log(g.c.reindex(p.index, method="ffill")); m = [pd.read_csv(q, sep="\t", header=None, names=["id", "ko", "sea", "lg", "ha", "gf", "ga", "opp", "st"], quoting=3) for q in (D / "m").glob(f"{f}_*.tsv") if q.stat().st_size > 5]
        m = pd.concat(m).drop_duplicates("id"); m = m[m.st.isin(["STATUS_FULL_TIME", "STATUS_FINAL_AET", "STATUS_FINAL_PEN"])]; m["ko"] = pd.to_datetime(m.ko, utc=True, format="mixed"); m["kind"] = [kind(a, b) for a, b in zip(m.lg, m.sea)]
        ct = pd.DatetimeIndex([(t + pd.Timedelta(hours=cl)).tz_localize(ZoneInfo(tz)) for t in p.index]).tz_convert("UTC").tz_localize(None).values; c, o, L = np.log(p.c.values), np.log(p.o.where(p.o > 0).values), lg.values; go = np.log((g.o * 1).reindex(p.index, method="ffill").values)
        dv = (p.v * p.c0).rolling(60, min_periods=20).median().shift(1).values
        kt = m.ko.dt.tz_localize(None); a = np.searchsorted(ct, kt.values, side="right") - 1; b = np.searchsorted(ct, (kt + pd.Timedelta(minutes=110)).values, side="left"); ok = (a > 25) & (b < len(c) - 11); m, a, b = m[ok].copy(), a[ok], b[ok]
        m["s"] = f; m["a"] = a; m["b"] = b; m["day"] = p.index[a]; m["gap"] = (p.index[b] - p.index[a]).days; m["on"] = o[b] - c[a] - (go[b] - L[a]); m["cc"] = c[b] - c[a] - (L[b] - L[a]); m["w1"] = c[b + 5] - c[b] - (L[b + 5] - L[b]); m["w2"] = c[b + 10] - c[b] - (L[b + 10] - L[b]); m["pre5"] = c[a] - c[a - 5] - (L[a] - L[a - 5]); m["pre20"] = c[a] - c[a - 20] - (L[a] - L[a - 20]); m["raw"] = np.exp(c[b] - c[a]) - 1; m["dv"] = dv[a]; m["flat"] = (p.v.values[b] == 0) | (p.v.values[a] == 0); m["res"] = np.sign(m.gf - m.ga)
        base = np.ones(len(c), bool); [base.__setitem__(slice(i, j + 6), False) for i, j in zip(a, b)]; q = np.flatnonzero(base[1:]) + 1; q = q[(q > 25)]; fr = q[(p.index[q].dayofweek == 0)]; bl = c[fr] - c[fr - 1] - (L[fr] - L[fr - 1]); m.attrs["base"] = np.nanmean(bl) if len(bl) else np.nan; m["bmon"] = np.nanmean(bl); out.append(m)
    return pd.concat(out, ignore_index=True)
def ln(g, n):
    a = g.groupby("day")[["pre5", "on", "cc", "w1", "w2"]].mean(); print(f"{n:24s} n {len(g):5d} d {len(a):4d} " + " ".join(f"{k} {100*a[k].mean():+.2f}({a[k].mean()/a[k].std()*len(a)**.5:+.1f})" for k in a) + f" med {100*g.cc.median():+.2f}")
if __name__ == "__main__":
    m = load(); m.to_parquet(D / "foot.parquet"); m = m[(m.kind != "friendly") & ~m.flat & (m.gap <= 6)]; print(len(m), "matches", m.day.min(), m.day.max()); one = m.drop_duplicates(["s", "a", "b"]); ln(one, "all")
    for s, g in one.groupby("s"): ln(g, s)
    for k, g in one.groupby("kind"): ln(g, k)
    for r, g in m.groupby("res"): ln(g, f"result {r:+.0f}")
    for q, n in (((one.kind == "ucl"), "ucl"), ((one.kind == "ucl") & one.ko.dt.month.between(2, 6), "ucl knock-out"), (one.pre5 > .05, "run-up week > 5%"), (one.pre20 > .15, "run-up month > 15%"), (one.pre5 < -.05, "fell > 5%")): ln(one[q], n)
    ru = (one.kind.isin(["ucl", "uel"])) & one.ko.dt.month.between(2, 6); ln(one[ru & (one.pre5 > .03)], "Europe KO after run-up"); nt = ~one.s.str.endswith(".IS"); ln(one[nt], "not Turkish"); ln(one[~nt], "Turkish"); ln(one[ru & nt], "Europe KO not Turkish"); ln(one[nt & (one.pre5 > .05)], "run-up > 5% not Turkish")
    for y, g in one.groupby(one.day.dt.year // 3 * 3): ln(g, f"{y}-{y+2}")
    print("quiet Mondays (no match), %", (100 * m.groupby("s").bmon.first()).round(2).to_dict())
