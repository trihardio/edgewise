import inspect, json
from lemma.data import lse
c = lse.client()
for m in ("reference_export", "reference_estimate", "economic_calendar", "download"): print(m, inspect.signature(getattr(c, m))); 
print((inspect.getdoc(c.reference_export) or "")[:900])
print(json.dumps(c.usage(), default=str)[:500])
print(getattr(c, "symbols"))
