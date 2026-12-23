"""The app's view() on prices cut at past dates against the study's stored rows, and the study's own walk on cut prices.

    python live.py view | cut
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(R / "src"), str(R / "scripts/research/horizons")]
import common as c
import markets as m
from lemma.brief import horizons as hz

px, fit = m.load(), hz.fitted("markets")["families"]
rng = np.random.default_rng(5)
fam_of = {k: f for f, ks in m.FAM.items() for k in ks}
SHOWN = list(dict.fromkeys(sum(hz.GROUPS.values(), [])))


def pin(y, q):
    e = y - q
    return np.maximum(c.LV * e, (c.LV - 1) * e).mean()


def view_():
    print("span n  mean|dq|/width  worst  | with family z as of the date: mean worst | pinball live/asof/stored | held live/stored | dp_up max")
    for sp in hz.SPANS:
        out = []
        for k in SHOWN:
            f = fam_of[k]
            o = pd.read_parquet(m.OUT / f"markets_test_{f}_{sp}.parquet").query("key == @k")
            if o.empty or fit[f]["spans"][sp].get("plain"):
                continue
            kind, h = "bp" if f == "rates" else "pct", fit[f]["spans"][sp]["h"]
            full = m.family(px, f, h, 1 if h == 1 else 5)  # the fit script's rows
            zf = full.y / hz.sigma(full, h, tuple(fit[f]["spans"][sp]["mix"]))
            for r in o.sample(min(20, len(o)), random_state=int(rng.integers(1e6))).itertuples():
                close = px[k][px.index <= r.date]
                if f == "rates":
                    close = close[close.index >= "1962"]
                old = zf[(full.end <= r.date) & zf.notna()]
                asof = fit[f]["spans"][sp] | {"z": np.quantile(old, c.LV).tolist(), "up": float((full.y[old.index] > 0).mean())}
                row = []
                for spec in (fit[f]["spans"][sp], asof):
                    v = hz.view("X", k, close, {"spans": {sp: spec}}, crypto=f == "crypto", kind=kind, key=k)["rows"][0]
                    b, last = np.array([v[a] for a in ("lo80", "lo50", "mid", "hi50", "hi80")]), close.dropna().iloc[-1]
                    row.append((b - last if kind == "bp" else np.log(b / last), v["base_up"]))
                q = np.array([r.q0, r.q1, r.q2, r.q3, r.q4])
                w = q[4] - q[0]
                out.append((k, *(np.abs(a - q).max() / w for a, _ in row), pin(r.y, row[0][0]) / w, pin(r.y, row[1][0]) / w, pin(r.y, q) / w,
                            row[0][0][0] <= r.y <= row[0][0][4], q[0] <= r.y <= q[4], abs(row[0][1] - r.base)))
        t = pd.DataFrame(out, columns="k live dated pl pa ps hl hs dp".split())
        w = t.loc[t.live.idxmax()]
        print(sp, len(t), f"{t.live.mean():.3f} {t.live.max():.3f}({w.k}) | {t.dated.mean():.3f} {t.dated.max():.3f} | "
              f"{t.pl.mean():.4f} {t.pa.mean():.4f} {t.ps.mean():.4f} | {100 * t.hl.mean():.1f} {100 * t.hs.mean():.1f} | {t.dp.max():.3f}", flush=True)


def cut():
    """Nothing after the forecast date may change a forecast: rebuild it with the study's code on prices that stop that day."""
    picks = json.loads((m.OUT / "markets_choice.json").read_text())
    worst, n = 0, 0
    for f in m.FAM:
        for sp, h in hz.spans(f == "crypto").items():
            o = pd.read_parquet(m.OUT / f"markets_test_{f}_{sp}.parquet")
            step, p = 1 if h == 1 else 5 if h <= 30 else 10, picks[f"{f}:{sp}"]
            for day in rng.choice(o.date.unique(), 2, replace=False):
                d = m.family(px[px.index <= day], f, h, step)
                d["s"] = hz.sigma(d, h, tuple(p["mix"]))
                yr = pd.Timestamp(day).year
                q = c.walk(d, h, step, "s", p["k"], [yr])
                b, mod = c.chance(d, m.SIG, h, step, [yr])
                j = d.assign(b=b, m2=mod, **{f"p{i}": q[:, i] for i in range(5)}).query("date == @day").merge(o, on=["key", "date"])
                e = max([np.abs(j[f"p{i}"] - j[f"q{i}"]).max() for i in range(5)] + [np.abs(j.b - j.base).max(), np.abs(j.m2 - j["mod"]).max()])
                worst, n = max(worst, e), n + len(j)
    print("cut prices: rows", n, "largest change in any quantile or chance", worst)


view_() if sys.argv[1] == "view" else cut()
