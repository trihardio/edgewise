"""The American books' orders for 24 December played now on Yahoo's bars of that session: what their ledgers should say tonight."""
import env, copy, gc
import pandas as pd
from lemma.forwardtest import stock_book as sb, us_engine, us_discount, us_shield, lockup_fade, insider_score, crowd_clock, auction_clock
env.patch()
books = {b.file: b for b in gc.get_objects() if isinstance(b, sb.Book) and b.venue == "us"}
print(len(books), sorted(books)); day = pd.Timestamp("2026-12-24"); K = {}
for f, b in sorted(books.items()):
    try: L = env.ledger(f[:-5])
    except FileNotFoundError: continue
    names = sorted(set(L["positions"]) | {o["sym"].split("|")[0] for o in L["orders"]}); print("\n", f, "last", L["last"], "orders", len(L["orders"]), "equity", round(L["equity"] or 0), "ready", b.ready, end=" ")
    if not L["orders"] and not L["positions"]: continue
    if L["last"] == "2026-12-24": continue
    fr = (b.bars or sb.yahoo)(sorted(set(L["positions"]) | {o["sym"] for o in L["orders"]}), day - pd.Timedelta(days=4)); bars = {s: x.loc[day] for s, x in fr.items() if day in x.index}
    N = copy.deepcopy(L)
    try: sb.play(b, N, bars, "2026-12-24")
    except Exception as e: print("failed", type(e).__name__, str(e)[-120:]); continue
    print("-> equity", round(N["equity"]), f"{100*(N['equity']/L['equity']-1):+.2f}%", "held", len(N["positions"]), "orders left", len(N["orders"]), "no bar for", [o["sym"] for o in L["orders"] if o["sym"] not in bars][:5], "invested", N["days"][-1]["invested"])
    K[f] = round(N["equity"], 2)
pd.Series(K).to_json(env.HERE / "data" / "stocks24.json")
