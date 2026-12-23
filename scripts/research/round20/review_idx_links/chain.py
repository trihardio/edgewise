"""Own rolling chain: 30 versions, each January pick the best review-level t on earlier years. 2007-14 lists transcribed by hand from the PDFs
(their two columns are glued together before 2010, so a parser gets them wrong)."""
import re, sys
import rebuild as R
from rebuild import *
from msci_lists import lines
OLD = {"Nov07": "BNII* BLTA*", "Feb08": "KLBF*", "May08": "PNBN* ENRG* GGRM* RALS*", "Aug08": "PNBN", "Nov08": "INKP* TRUB* BNBR CMNP DEWA", "Feb09": "BNGA",
       "May09": "BBKP RMBA BHIT DOID FASW BMTR KIJA MPPA MNCN FREN RALS BKSL TRUB", "Aug09": "BYAN", "May10": "SMCB KLBF LPKR*", "Aug10": "TRAM", "Nov10": "CPRO JSMR MIRA", "May11": "DSSA INDY",
       "Nov11": "BSDE", "Feb12": "FASW", "May12": "BULL ELSA BMTR IDKM MNCN ANTM*", "Aug12": "BNBR BLTA LSIP", "Nov12": "INCO* ABMM BRPT DEWA INKP MASA", "May13": "UNSP BTEL ADMG", "Aug13": "TBIG",
       "Nov13": "BUMI* ISAT* AMFG ELTY DKFT CFIN DOID CNKO SMCB TSPC", "Feb14": "CMNP TBLA", "May14": "AKRA BISI BORN BRMS ECII GAMA HEXA MTLA KKGI", "Aug14": "SMSM", "Nov14": "TAXI PADI SRIL TRAM"}   # * = deleted from Standard


def old_events():
    D = RES / "round20/idx_links/data/msci_old"; out = []
    for k, v in OLD.items():
        T = " ".join(lines((D / f"{k}_SC.pdf").read_bytes())); e = pd.Timestamp(re.search(r"as of the close of (\w+ \d+, \d{4})", T)[1])
        out += [dict(review=k, effective=e, code=c.strip("*"), stdel="*" in c, sell=True) for c in v.split()]
    return pd.DataFrame(out)


def tstat(x): x = np.asarray(x); return x.mean() / x.std(ddof=1) * len(x) ** .5 if len(x) > 2 and x.std() > 0 else np.nan


def path(tr, px, sess, eq_w):
    """Daily marks for one version's trades, so a 10-session hold is not booked in one day. eq_w: dict (buy, code) -> weight."""


if __name__ == "__main__":
    S = sessions(); oe = old_events(); ne = events(); ne = ne[ne.sell]
    ne["code"] = ne.code.replace({"?BANK PEMBANGUNAN DAE": "BJTM", "?BANK PEMBANGUNAN DAERAH": "BJBR"}); ev = pd.concat([oe, ne[["review", "effective", "code", "stdel", "sell"]]], ignore_index=True)
    px = prices(sorted(set(ev.code))); B = {}; T = {}
    for std in (False, True):
        for fl in (1e9, 5e9, 20e9):
            for h in (1, 2, 3, 5, 10):
                t = trades(ev, px, hold=h, floor=fl, std=std, sess=S); k = (std, fl / 1e9, h); T[k] = t; B[k] = book(t)
    pd.to_pickle((T, B, S), ME / "grid.pkl"); have = T[(False, 1, 1)]; print("old names without prices", sorted(have[(have.why == "no price file")].code.unique()))
    print("full 2015-26 by version: cagr, t, n reviews; 2007-14 t, n")
    for k, b in B.items():
        a = b[b.buy >= "2015"]; o = b[b.buy < "2015"]; print(k, round(((1 + a.ret).prod() ** (1 / 12) - 1) * 100, 2), round(tstat(a.ret), 2), len(a), "|", round(tstat(o.ret), 2), round(o.ret.mean() * 100, 2), len(o))
    for name, start in (("from 2007", "2007"), ("from 2015 only", "2015")):
        rows = []; picks = {}
        for y in range(2015, 2028):
            sc = {k: tstat(b.ret[(b.buy >= start) & (b.sell < f"{y}")]) for k, b in B.items()}; sc = {k: v for k, v in sc.items() if v == v}
            if not sc: continue
            k = max(sc, key=sc.get); picks[y] = (k, round(sc[k], 2)); b = B[k]; rows.append(b[b.buy.dt.year == y])
        c = pd.concat(rows); print(name, picks); y = (1 + c.ret).groupby(c.buy.dt.year).prod() - 1; print((y * 100).round(1).to_dict(), "cagr", round(((1 + c.ret).prod() ** (1 / 12) - 1) * 100, 2), "t", round(tstat(c.ret), 2), len(c))
