from studio import story, frame
assert len(story(0)) == 8 and story(1)!=story(0)
for i in range(8):
    a=frame(i*4+2,270,story(0))
    assert a.size==(270,480) and a.tobytes()==frame(i*4+2,270,story(0)).tobytes()
print("8 planos determinísticos OK")
assert "três" in story(0)[3] and "até" in story(0)[2]
for k in range(8):
    for offset in [0, 1/30, 4-1/30]:
        frame(k*4+offset,270,story(0))
print("Transições e acentos OK")

from pathlib import Path
from tempfile import TemporaryDirectory
from studio import produce
with TemporaryDirectory() as directory:
    script=Path(directory)/'empty.json'
    script.write_text('[]')
    try:
        produce('draft',0,script)
    except ValueError as err:
        assert 'oito falas' in str(err)
    else:
        raise AssertionError('Roteiro vazio aceito')
print('Entrada inválida rejeitada')
