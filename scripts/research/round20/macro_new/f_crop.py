"""Weekly crop condition by state (NASS through IEM autoplot 127)."""
import net, io, pandas as pd
o = []
for s in "IA IL NE MN IN SD OH KS MO ND OK TX CO MT WA WI".split():
    for c in ("CORN", "SOYBEANS", "WHEAT"):
        pass
t = net.get("https://mesonet.agron.iastate.edu/plotting/auto/?q=127", "iem127.html").decode()
import re
for m in re.findall(r'<select name="([^"]+)".*?</select>', t, flags=re.S): print(m)
i = t.find('name="st1"'); print(re.sub(r"<[^>]+>", " ", t[i - 300:i + 700])[:600])
