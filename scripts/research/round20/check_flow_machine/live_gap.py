"""Live module, real 45-coin fixture: blank the five positioning inputs of one coin at a time. Does a gap push its weight one way?"""
import json, sys
sys.dont_write_bytecode = True
import numpy as np, pandas as pd
from lemma.forwardtest import bot, flow_machine as m
z = np.load(bot.ROOT / "tests/fixtures/round19/flow_machine.npz")
coins, end = list(z["coins"]), pd.Timestamp(str(z["last"]), tz="UTC")
frame = lambda x: pd.DataFrame(x, pd.date_range(end=end, periods=len(x), freq="D"), coins)
R = {k: frame(z[k].astype(float)) for k in z.files if k not in {"coins", "last", "signs", "want", "u", "rank"}}
R = {k: v.reindex(R["close"].index) for k, v in R.items()}
five = ("oi", "oiv", "ls", "tta", "ttp")
for year in ("2026", "2027"):
    signs = json.loads(m.PICKS.read_text(encoding="utf-8"))[year]["facts"]
    run = lambda X: m.book(m.facts(X), signs, frame(z["u"]), frame(z["rank"].astype(float)), R["close"]).iloc[-1]
    base, d = run(R), {}
    for c in coins:
        X = dict(R)
        for k in five: X[k] = R[k].copy(); X[k][c] = np.nan
        w = run(X); d[c] = w[c] - base[c]
        assert np.isfinite(w).all()
    d = pd.Series(d); none = run({**R, **{k: R[k] * np.nan for k in five}})
    print(year, "facts", len(signs), "| own weight after a gap: mean change %+.4f, mean size %.4f, t %.2f, up %d down %d same %d" % (
        d.mean(), d.abs().mean(), d.mean() / d.std() * len(d) ** .5, (d > 1e-9).sum(), (d < -1e-9).sum(), (d.abs() <= 1e-9).sum()),
        "| average weight %.4f | all five gone for every coin: corr of weights %.3f, gross %.2f against %.2f" % (base.abs().mean(), none.corr(base), none.abs().sum(), base.abs().sum()))
