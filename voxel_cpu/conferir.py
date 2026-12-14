"""Confere o arquivo entregue com um segundo método de contagem."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import numpy as np
import imageio_ffmpeg as ff
from livre import parse, stamp

def check(script,video):
    root=video.parent
    shots=parse(script.read_text(encoding='utf-8-sig'))
    expected=4*len(shots)
    audit=json.loads((root/'audit.json').read_text())
    fps=audit['fps']
    with video.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==audit['sha256']
    assert shots==json.loads((root/'planos.json').read_text(encoding='utf8'))
    srt=(root/'pt-BR.srt').read_text(encoding='utf8').strip().split('\n\n')
    times=json.loads((root/'voz.json').read_text())
    assert len(shots)==len(times)==len(srt)
    for i,(shot,voice,block) in enumerate(zip(shots,times,srt)):
        assert block.splitlines()==[str(i+1),stamp(i*4000+132)+' --> '+stamp(i*4000+3812),shot['text']]
        assert i*4+.132<=voice['start']<voice['start']+voice['duration']<=i*4+3.812
    def read(*args):
        return subprocess.check_output([ff.get_ffmpeg_exe(),'-loglevel','error','-xerror','-i',str(video),*args,'-'])
    samples=np.frombuffer(read('-vn','-ac','1','-ar','22050','-f','s16le'),dtype='<i2')
    audio_seconds=len(samples)/22050
    # O último pacote AAC pode ter amostras de preenchimento.
    assert abs(audio_seconds-expected)<=1024/22050
    frames=read('-an','-vf','scale=90:160','-fps_mode','passthrough','-pix_fmt','gray','-f','framecrc')
    entries=[x.split(',') for x in frames.decode().splitlines() if not x.startswith('#')]
    assert len(entries)==fps*expected
    pts=[int(row[2]) for row in entries]
    assert pts==list(range(len(pts)))
    assert all(len({row[5] for row in entries[j:j+fps]})>1 for j in range(0,len(entries),fps))
    stats=dict(frames=len(entries),timestamps='OK',sentences=len(shots),captions='OK',
               decoded_audio_seconds=round(audio_seconds,5),duration_seconds=expected,
               audio_difference_ms=round(1000*(audio_seconds-expected),2))
    (root/'conferencia.json').write_text(json.dumps(stats,indent=2))
    print(stats)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('script',type=Path)
    parser.add_argument('video',type=Path)
    args=parser.parse_args()
    check(args.script,args.video)
