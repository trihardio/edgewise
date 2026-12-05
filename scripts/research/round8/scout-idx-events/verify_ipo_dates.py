"""Scout round 8: check 5 known IPO listing dates against Wikipedia text (plain GET) before trusting Yahoo's first bar as a listing date."""
import re, requests
UA = {"User-Agent": "Mozilla/5.0 (compatible; edgewise-research/0.1)"}
PAGES = {"GOTO": ("https://en.wikipedia.org/wiki/GoTo_(company)", "11 April 2022"), "BUKA": ("https://en.wikipedia.org/wiki/Bukalapak", "6 August 2021"),
         "AMMN": ("https://en.wikipedia.org/wiki/Amman_Mineral", "7 July 2023"), "BREN": ("https://en.wikipedia.org/wiki/Barito_Renewables_Energy", "9 October 2023"),
         "CUAN": ("https://en.wikipedia.org/wiki/Petrindo_Jaya_Kreasi", "8 March 2023")}
for t, (u, d) in PAGES.items():
    try:
        r = requests.get(u, headers=UA, timeout=30)
        txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.text))
        hit = d in txt or d.replace(" ", " ") in txt
        m = re.search(r"(?i)[^.]{0,80}(?:IPO|initial public offering|listed)[^.]{0,80}" + re.escape(d.split()[-1]) + r"[^.]{0,40}", txt)
        print(t, r.status_code, "| date string present:", hit, "|", (m.group(0)[:170] if m else "no sentence match"))
    except Exception as e:
        print(t, "ERR", repr(e)[:60])
