"""Which versions the rolling choice ran each year, by names a vote."""
from book import *
r, p = picked()
for y, v in p.items(): print(y, [x.rsplit("|", 1)[0] for x in v])
