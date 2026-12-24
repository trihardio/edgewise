"""Funds against futures: cleaned daily returns over cash, and a check by year that both tell the same story."""
from lib import *
MAP = {"COPA.L": "COPPER", "COCO.L": "COCOA", "COFF.L": "COFFEE", "CORN.L": "CORN", "COTN.L": "COTTON2", "SUGA.L": "SUGAR11", "WEAT.L": "WHEAT", "CRUD.L": "CRUDE_W", "NGAS.L": "GAS_US", "UGAS.L": "GASOILINE", "CATL.L": "LIVECOW", "HOGS.L": "LEANHOG", "BULL.L": "GOLD", "SLVR.L": "SILVER",
       "USO": "CRUDE_W", "UNG": "GAS_US", "UGA": "GASOILINE", "CORN": "CORN", "SOYB": "SOYBEAN", "WEAT": "WHEAT", "CANE": "SUGAR11", "CPER": "COPPER", "GLD": "GOLD", "SLV": "SILVER", "PPLT": "PLAT", "PALL": "PALLAD"}
def funds():
    x = pd.read_parquet(D / "funds.parquet"); c = x[[a for a in x if a.endswith("|Close")]]; c.columns = [a.split("|")[0] for a in c]; r = c.apply(lambda q: q.dropna().pct_change()); bad = {a: int((r[a].abs() > .45).sum()) for a in r if (r[a].abs() > .45).any()}
    bill = c["BIL"].pct_change(fill_method=None).fillna(0); r = r.where(r.abs() <= .45, 0.); return r.sub(bill, axis=0).where(r.notna()), bad
if __name__ == "__main__":
    m, px, r, k, s = panel(); f, bad = funds(); print("jumps set to zero", bad); wk = lambda y: (1 + y.fillna(0)).resample("W-WED").prod() - 1; R, G = wk(r["2008":]), wk(f["2008":])
    print("weekly correlation fund and future, and gap in return a year (fund less future, %)")
    for a, b in MAP.items():
        o = []
        for u, v in (("2008", "2015"), ("2016", "2024-03"), ("2024-04", "2024-12"), ("2025", "2025"), ("2026", "2026")):
            y = pd.concat([G[a], R[b]], axis=1)[u:v].dropna(); y = y[(y != 0).all(axis=1)]; o.append(f"{y.corr().iloc[0, 1]:.2f}/{52 * 100 * (y.iloc[:, 0] - y.iloc[:, 1]).mean():.0f}" if len(y) > 15 else "-")
        print(f"{a:7s} {b:10s}", *o)
