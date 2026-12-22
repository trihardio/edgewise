"""Fresh market: the unchanged regime book on SOL_USDC options (2024-2026, REAL trades), no choice made on SOL."""
from final import *
if __name__ == "__main__":
    SG["SOL"] = signals("SOL"); D = SG["SOL"]; v = D.vi.dropna(); print("SOL vol index from", v.index[0].date(), "median", round(v.median(), 1)); a = D.p180.first_valid_index(); print("signal from", a.date(), "share of Fridays with p<.5", round(float((P(D)[D.index.dayofweek == 4].dropna() < .5).mean()), 2))
    d = {}
    for (s, k, t) in [("lo", *x) for x in LO] + [("hi", *x) for x in CAP_ + [("-P25", 14)]]:
        r = bk(LOR if s == "lo" else HIR, t, k, coins=("SOL",))[str(a.date()):]; d[s, k, t] = r; w = bk(HIR if s == "lo" else LOR, t, k, coins=("SOL",))[str(a.date()):]; show(f"SOL {s} {k} {t}d", r); print("      same structure, opposite regime:", st(w)["cagr"], st(w)["sh"])
    L = [k for k in d if k[0] == "lo"]; Hh = [k for k in d if k[0] == "hi" and k[1] != "-P25"]; e = sum(d[k] for k in L) / len(L) + sum(d[k] for k in Hh) / len(Hh); show("SOL whole book, equal mix", e); print(st(sum(bk(lambda D: 0 * P(D) + .5, k[2], k[1], coins=("SOL",))[str(a.date()):] for k in L) / len(L)))
    e2 = sum(bk(LOR if k[0] == "lo" else HIR, k[2], k[1], coins=("SOL",), cm=2)[str(a.date()):] / (len(L) if k[0] == "lo" else len(Hh)) for k in L + Hh); show("SOL whole book x2 costs", e2); pd.DataFrame({"date": e.index.date, "ret": e.round(8)}).to_csv(H / "data/sol_book.csv", index=False)
