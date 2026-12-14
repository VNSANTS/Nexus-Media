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
neg=parse("O pai correu pela rua. Ele abriu a porta. A menina não correu. Lia viu um marcador.")
assert neg[0]['father'] and neg[0]['run'] and neg[1]['father']
assert not neg[2]['run'] and neg[3]['place']=='vila'
assert parse("Lia deu um salto na floresta. Ela correu para a caverna.")[1]['place']=='gruta'
assert parse("Lia saiu da floresta e foi até o lago.")[0]['place']=='lago'
assert parse("[Close] Lia correu na neve.")[0]['run']
assert parse("Lia caminhou na mata. Um foguete espacial.")[1]['fallback']
for bad in ("", "[sem fim", "[sem texto]"):
    try:parse(bad)
    except ValueError:pass
    else:raise AssertionError(bad)
print('Texto livre OK')
# As duas íris verdes precisam aparecer mesmo com luz quente sobre a pele.
image=np.asarray(frame(episode[6],.64,540)).astype(int)
for x in [180,265]:
    iris=image[352:380,x-15:x+15]
    assert ((iris[:,:,1]-iris[:,:,0]>25)&(iris[:,:,1]>65)).sum()>40
print('Íris e oclusão OK')
