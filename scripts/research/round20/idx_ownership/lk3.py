"""Three years of ownership filings, both layouts in one table: who, how much money, why. Event returns net of costs, against the market of the same days, split at the change of layout (2025-11-28)."""
import sys, numpy as np, pandas as pd, panel, lk_ev; sys.path.insert(0, str(panel.R19)); import ix, lib
def table():
    a = pd.read_parquet(panel.D / "lk/parsed_old.parquet"); a = a[a.lines > 0].copy(); a["ins"] = a.cat.fillna("").str.contains("Direksi|Komisaris"); a["era"] = "A"
    b = lk_ev.table(); b = b[b.v1.notna()].copy(); L = b.L; f = lambda k, g: [sum(g(l) for l in x if l["kind"] == k and not l["repo"]) for x in L]
    b["buy"] = f("Pembelian", lambda l: l["qty"]); b["sell"] = f("Penjualan", lambda l: l["qty"]); b["vb"] = f("Pembelian", lambda l: l["qty"] * l["px"]); b["vs"] = f("Penjualan", lambda l: l["qty"] * l["px"]); b["why"] = [" ".join(l["why"] for l in x) for x in L]; b["era"] = "B"
    x = pd.concat([a[["t", "code", "val", "ins", "broker", "buy", "sell", "vb", "vs", "why", "era"]], b[["t", "code", "val", "ins", "broker", "buy", "sell", "vb", "vs", "why", "era"]]]).sort_values("t"); w = x.why.fillna("").str.lower().str.replace("\n", " ")
    x["repo"] = w.str.contains("repo|gadai|jaminan"); x["pay"] = w.str.contains("pojk|mesop|msop|esop|remunerasi|tantiem|bonus|insentif|program|otoritas jasa"); x["inv"] = w.str.contains("invest") & ~w.str.contains("divest"); x["px"] = x.vb / x.buy.replace(0, np.nan); return x
if __name__ == "__main__":
    x = table(); m = panel.load(ix_keys := ["O", "C", "close", "adj", "traded", "lock_up", "lock_dn", "value", "val20"]); c = m["close"].ffill(); i = c.index.searchsorted(x.t.dt.normalize()) - 1; x["cl"] = [c.iat[k, c.columns.get_loc(a)] if a in c.columns and k >= 0 else np.nan for k, a in zip(i, x.code)]
    x["net"] = x.vb.fillna(0) - x.vs.fillna(0); x["rel"] = x.net / x.val; ok = ~x.broker & ~x.repo & ~x.pay; near = (x.px / x.cl).between(.93, 1.07); d20 = pd.Series([m["C"][a].iloc[k] / m["C"][a].iloc[max(0, k - 20)] - 1 if a in m["C"] else np.nan for k, a in zip(i, x.code)], x.index)
    print(len(x), x.groupby(["era"]).size().to_dict(), "pay plans", x.pay.sum()); A = {"director buys": x.ins & ok & (x.net > 0) & near, "director buys > 500m": x.ins & ok & (x.net > 5e8) & near, "director buys > 10% of a day": x.ins & ok & (x.rel > .1) & near, "director sells": x.ins & ok & (x.net < 0), "director paid in shares": x.ins & x.pay & (x.buy > 0),
      "holder buys": ~x.ins & ok & (x.net > 0) & near, "holder buys > 1 day": ~x.ins & ok & (x.rel > 1) & near, "holder sells": ~x.ins & ok & (x.net < 0), "director buys after a fall": x.ins & ok & (x.net > 0) & near & (d20 < -.1), "director buys after a rise": x.ins & ok & (x.net > 0) & near & (d20 > .1), "repo": x.repo}
    R = []
    for k, q in A.items():
        for e in ("A", "B"):
            z = x[q & (x.era == e)]; z = z[~(z.groupby("code").t.diff() < pd.Timedelta(days=20))]
            if len(z) < 8: continue
            s = ix.study(m, z[["code", "t"]], ks=(5, 20, 60), minval=1e9); s = s[s.fill]; row = [k, e, len(s), s.d.nunique()]
            for h in (5, 20, 60):
                y = (s[f"r{h}"] - s[f"m{h}"]).dropna() if f"m{h}" in s else s[f"x{h}"].dropna(); g = y.groupby(s.d.loc[y.index].dt.to_period("M")).mean(); row += [y.mean() * 100, y.median() * 100, g.mean() / g.std() * len(g) ** .5]
            R.append(row); lib.log("event", f"lk3 {e} {k}", "first in 20 days, 5/20/60 sessions net of cost less market", f"{row[4]:.1f}/{row[7]:.1f}/{row[10]:.1f}")
    print(pd.DataFrame(R, columns=["what", "era", "n", "days", "x5", "md5", "t5", "x20", "md20", "t20", "x60", "md60", "t60"]).round(1).to_string(index=False))
