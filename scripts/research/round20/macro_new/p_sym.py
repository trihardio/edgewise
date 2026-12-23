from lemma.data import lse
import inspect
c = lse.client()
for m in ("pairs", "catalog", "markets"):
    try: print(m, inspect.signature(getattr(c, m)))
    except Exception as e: print(m, repr(e)[:80])
try:
    x = c.pairs("futures"); print(len(x)); print(sorted({(i.get("symbol") or i.get("name")) if isinstance(i, dict) else i for i in x}))
except Exception as e: print(repr(e)[:200])
try:
    x = c.pairs("commodities"); print(len(x)); print(sorted({(i.get("symbol") or i.get("name")) if isinstance(i, dict) else i for i in x})[:60])
except Exception as e: print(repr(e)[:200])
