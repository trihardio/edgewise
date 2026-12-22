"""Both learned books and the flow machine side by side, to November 2026; and how unusual December was for the picker."""
from base import *
rd = lambda f: (lambda x: x.set_axis(x.index if x.index.tz else x.index.tz_localize("UTC")))(pd.read_csv(f, index_col=0, parse_dates=True).ret)  # noqa: E731
b, p, a, m = rd(ME / "returns_ml_chooser_gross1.csv"), rd(ME / "returns_ml_picker_chooser_gross1.csv"), rd(ME / "returns_ml_picker_average_gross1.csv"), rd(ME.parent / "flowbook/returns_flow_machine.csv")
m = m.reindex(b.index).fillna(0)
for nm, x, d in (("yearly best 10", p, -.0695), ("average", a, -.0826)):
    r = (1 + x).rolling(21).apply(np.prod, raw=True).dropna() - 1; print(nm, "worst 21 days before December", round(r.min(), 3), "share of 21-day windows at or below December", round((r <= d).mean(), 3)); q = pd.concat([x, pd.Series([d], [pd.Timestamp("2026-12-21", tz="UTC")])]); print("  cagr with December", round(((1 + q).prod() ** (365 / (len(x) + 21)) - 1) * 100, 1))
print("corr", pd.concat([b, p, m], axis=1).corr().round(2).to_numpy().tolist())
log("together", "ML book + picker, half each (yearly choices)", (b + p) / 2); log("together", "ML book, picker, flow machine, a third each", (b + p + m) / 3)
