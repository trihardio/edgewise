"""Reviewer's shared code: attention measures from raw page views, stats, yearly choice. Written before opening the lab's code."""
import pathlib, numpy as np, pandas as pd
ME = pathlib.Path(__file__).parent; AT = ME.parent / "attention/data"; ROOT = ME.parents[3]; RS = ROOT / "scripts/research"


def views(files, ids=None):
    """calendar day x id; NaN before the article's first view, 0 on days without views after it"""
    x = pd.concat([pd.read_parquet(f, columns=["d", "h", "id"]) for f in files]); x["d"] = pd.to_datetime(x.d); x["id"] = x.id.astype(str)
    v = x.pivot_table(index="d", columns="id", values="h", aggfunc="sum"); v = v.reindex(pd.date_range(v.index[0], v.index[-1])); on = v.notna().cumsum() > 0
    return v.fillna(0).where(on).astype("float32")


def measures(v, c=1.0):
    """logs: a3, a28, yoy28; the base must hold some views. Row d uses hours up to 19:59 UTC of day d."""
    s3, s28 = v.rolling(3).sum(), v.rolling(28).sum(); b3 = sum(s3.shift(7 * k) for k in range(1, 9)) / 8; b84 = v.rolling(84).sum().shift(28) / 3; y = s28.shift(364); y = y.where(y > 0)
    f = lambda a, b: np.log((a + c) / (b + c)).where(b > 0)
    return {"a3": f(s3, b3), "a28": f(s28, b84), "yoy28": f(s28, y)}


def ranked(M, u):
    """percent ranks inside the day's list u; mix = mean of the three, ranked again"""
    R = {k: x.where(u).rank(axis=1, pct=True) for k, x in M.items()}; R["mix"] = (sum(R.values()) / 3).rank(axis=1, pct=True)
    return R


def st(x, ann=252):
    x = x.dropna(); e = (1 + x).cumprod(); s = x.std()
    return dict(cagr=(e.iloc[-1] ** (ann / len(x)) - 1) * 100, sr=x.mean() / s * ann ** .5 if s > 0 else 0, dd=(1 - e / np.maximum(e.cummax(), 1)).max() * 100, vol=s * ann ** .5 * 100)


def yrs(x): return " ".join(f"{y % 100}:{v * 100:+.0f}" for y, v in ((1 + x.dropna()).groupby(x.dropna().index.year).prod() - 1).items())


def line(n, x, ann=252):
    s = st(x, ann); print(f"{n:34} cagr{s['cagr']:6.1f} sr{s['sr']:5.2f} dd{s['dd']:5.1f} vol{s['vol']:5.1f} | {yrs(x)}", flush=True); return s


def chain(D, first, n=5, pre=None, by="sr"):
    """each January the n versions with the best Sharpe on all earlier days, equal money, whole year"""
    out, pk = [], {}
    for y in range(first, D.index[-1].year + 1):
        p = D[D.index.year < y]
        if pre is not None: p = pd.concat([pre, p])
        s = (p.mean() / p.std()).fillna(-9); b = s.nlargest(n).index; pk[y] = list(b); out.append(D.loc[D.index.year == y, b].mean(axis=1))
    return pd.concat(out), pk
