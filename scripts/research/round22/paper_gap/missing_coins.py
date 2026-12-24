"""Flow Book, 23 Dec: which coins left the book for a day because their funding had not been read."""
import json, pathlib, collections
import pandas as pd
import env
L = env.ledger("flow_book")
print({k: (len(v) if hasattr(v, "__len__") else v) for k, v in L.items()})
for key in ("trades", "history", "fills", "log", "events"):
    v = L.get(key)
    if isinstance(v, list) and v: print(key, len(v), v[-1])
