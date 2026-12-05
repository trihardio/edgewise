"""Scout round 8: what do Wikipedia pages give for IDX index membership (current or historical)? Plain GET + pandas.read_html."""
from __future__ import annotations

import io
import sys

import pandas as pd
import requests

UA = "Mozilla/5.0 (compatible; edgewise-research/0.1)"
PAGES = sys.argv[1:] or ["https://en.wikipedia.org/wiki/LQ45", "https://id.wikipedia.org/wiki/Indeks_LQ45"]


def main() -> None:
    for u in PAGES:
        html = requests.get(u, headers={"User-Agent": UA}, timeout=30).text
        tabs = pd.read_html(io.StringIO(html))
        print("==", u, len(tabs), "tables")
        for i, t in enumerate(tabs):
            print(i, t.shape, [str(c)[:25] for c in t.columns][:8])


if __name__ == "__main__":
    main()
