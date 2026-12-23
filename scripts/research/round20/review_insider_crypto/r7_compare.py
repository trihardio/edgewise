"""The lab's own event list (its parser, read only) in the reviewer's account, then the same parser once the '#' of '#Bitget' no longer hides an exchange name."""
import re, sys
sys.path.insert(1, __import__("os").path.abspath(__file__ + "/../../insider_crypto"))
import ev, parse, zh
from r6_team import *


def lab_events(fix):
    raw = ev.posts
    if fix:
        clean = lambda ch: raw(ch).assign(x=lambda d: d.x.str.replace(r"#(?=[A-Za-z一-鿿])", "", regex=True))
        parse.posts = zh.posts = clean
    else:
        parse.posts = zh.posts = raw
    E = pd.concat([zh.events_zh("theblockbeats"), parse.events("lookonchainchannel"), parse.events("OnchainLens"), zh.events_zh("ai_9684xtpa")])
    E = E[(E.side < 0) & ~E.perp & (E.t >= "2022-12-01")].sort_values("t").reset_index(drop=True)
    return E[["ch", "id", "t", "edited", "coin", "usd", "team"]]


if __name__ == "__main__":
    A, B = lab_events(False), lab_events(True)
    A.to_parquet(H / "data/lab_events.parquet"), B.to_parquet(H / "data/lab_events_hash_fixed.parquet")
    key = lambda e: set(zip(e.ch, e.id, e.coin))
    print("lab events", len(A), "team", int(A.team.sum()), "| after the # fix", len(B), "team", int(B.team.sum()), "| new", len(key(B) - key(A)), "gone", len(key(A) - key(B)))
    PA, PB = prep(A), prep(B)
    PM = prep(pd.read_parquet(H / "data/my_events.parquet"))
    ta, tb, tm = (key(x[x.team]) for x in (PA, PB, PM))
    print("tradable team events: lab", len(ta), "fixed", len(tb), "mine", len(tm), "lab and mine", len(ta & tm), "fixed and mine", len(tb & tm))
    t2 = pd.read_csv(H.parent / "insider_crypto/data/team_trades.csv", parse_dates=["t"])
    h, t = run(PA[PA.team])
    m = t.merge(t2, on=["t", "coin"], suffixes=("", "_lab"), how="outer", indicator=True)
    k = m[m._merge == "both"]
    print("trades mine on the lab list", len(t), "lab file", len(t2), "shared", len(k), "corr", round(k.r.corr(k.r_lab), 4), "mean", round(100 * k.r.mean(), 2), round(100 * k.r_lab.mean(), 2))
    for n, x in (("lab list", PA), ("lab list, # fixed", PB), ("my list", PM), ("lab list + RAVE", None), ("lab list, # fixed, no RAVE", PB[PB.coin != "RAVE"]), ("my list, no RAVE", PM[PM.coin != "RAVE"])):
        if x is None:
            continue
        T = x[x.team]
        print("==", n, "team events", len(T))
        for hold in ((42,), (42, 84)):
            h, t = run(T, hold)
            print("  ", hold, stat(daily(h, "2022-12-01")), "low point of the account %.2f" % h.min())
            if hold == (42,):
                print("     ", tr_stat(t), "worst", t.nsmallest(4, "r")[["coin", "r"]].round(2).values.tolist())
