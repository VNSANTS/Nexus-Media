from livre import parse,frame
a=parse("Lia correu pela floresta. Ela ergueu a lanterna. Na caverna, a porta se abriu.")
assert len(a)==3 and a[0]["run"] and a[1]["place"]=="mata" and a[1]["lift"] and a[2]["open"]
assert parse("Lia saltou no deserto!")[0]["jump"]
for s in a: assert frame(s,.5,270).size==(270,480)
import numpy as np
from pathlib import Path
episode=parse(Path('EP03.txt').read_text(encoding='utf8'))
for s in episode:
    s['levels']=np.ones(120)
    for u in (0,.36,.96):frame(s,u,180)
print('12 planos com voz OK')
