"""The West mix held with funds alone, 2012 on: 17 funds, 0.05% a side in New York, 0.15% in London, shorts pay borrow (1% a year, gas and oil 3%), total size at most 1x. Beside it: buys only, for an account that cannot sell short."""
from final import *
from west3 import FUND, funds
if __name__ == "__main__":
    w, B, r, cost = pd.read_pickle(D / "west3.pkl"); f, _ = funds(); c = [x for x in FUND]; ix = w["2012":].index; R = pd.DataFrame({x: f[FUND[x]].reindex(ix) for x in c}); W = w.loc[ix, c].where(R.rolling(60, min_periods=1).count() > 40, 0)
    fee = pd.Series({x: .0015 if FUND[x].endswith(".L") else .0005 for x in c}); bor = pd.Series({x: .03 if x in ("GAS_US", "CRUDE_W", "GASOILINE") else .01 for x in c})
    def go(W, k=1.): h = W.shift(2).fillna(0); return (h * R.fillna(0) - k * h.diff().abs().fillna(0) * fee - k * h.clip(upper=0).abs() * bor / 252).sum(axis=1)
    show("futures, same days", live(run(w, r, cost, 1))["2012":]); show("17 funds", go(W)); show("  at 2x costs", go(W, 2.)); print("  ", yearly(live(go(W)))); show("17 funds, buys only", go(W.clip(lower=0))); print("  ", yearly(live(go(W.clip(lower=0)))))
    h = (R.notna() / vol(R)).fillna(0); h = h.div(h.sum(axis=1), axis=0).fillna(0) * W.clip(lower=0).sum(axis=1).mean(); show("holding all funds, same average size", go(h)); y = live(go(W)); y.rename("ret").rename_axis("date").to_csv(Path(__file__).parent / "returns_west_mix_funds.csv"); log("west3 mix", "funds only 2012 on", y, go(W, 2.)[y.index[0]:])
