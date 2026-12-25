import sys; sys.path.insert(0,"src")
from lemma.data import lse
c=lse.client(); print(c.usage()); print([x for x in dir(c) if x[0]!="_"])
