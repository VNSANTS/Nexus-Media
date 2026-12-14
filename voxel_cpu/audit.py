"""Auditoria independente do MP4 fechado e dos arquivos auxiliares."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import wave

import imageio_ffmpeg
import numpy as np
from PIL import Image

root = Path(sys.argv[1] if len(sys.argv)>1 else 'out/0/master')
path = root/'O-Sinal.mp4'
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
width, fps = {'master':(1080,30),'preview':(540,24),'draft':(270,12)}[root.name]
result = subprocess.run([
    ffmpeg,'-hide_banner','-xerror','-i',str(path),'-map','0:v:0','-map','0:a:0',
    '-progress','pipe:1','-nostats','-f','null','-'
],check=True,text=True,capture_output=True)
for token in ('Duration: 00:00:32.00','Video: h264','Audio: aac',f'{width}x{width*16//9}',f'{fps} fps','stereo'):
    assert token in result.stderr, token
for token in ('progress=end','drop_frames=0','dup_frames=0',f'frame={fps*32}'):
    assert token in result.stdout.splitlines(),token
with wave.open(str(root/'mix.wav'),'rb') as wav:
    assert wav.getnframes()==32*wav.getframerate()
    peak=np.abs(np.frombuffer(wav.readframes(wav.getnframes()),'<i2').astype(float)).max()/32768
    assert .1<peak<1
shots,voice=[json.loads((root/name).read_text(encoding='utf8')) for name in ('story.json','voice.json')]
srt=(root/'pt-BR.srt').read_text(encoding='utf8').strip().split('\n\n')
assert len(shots)==len(voice)==len(srt)==8
for j,(scene,line,block) in enumerate(zip(shots,voice,srt)):
    assert scene['start']==4*j and scene['text'] in block
    assert line['start']==4*j+.25 and 0<line['duration']<=3.55
    assert 'Ã' not in scene['text']
subprocess.run([ffmpeg,'-v','error','-y','-i',str(path),'-vf',
    'fps=1/4,scale=270:480,tile=4x2','-frames:v','1',str(root/'frames.png')],check=True)
with Image.open(root/'frames.png') as im:
    assert im.size==(1080,960)
    assert len({im.crop((x,y,x+270,y+480)).tobytes() for x in range(0,1080,270) for y in [0,480]})==8
report=dict(file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
            bytes=path.stat().st_size,width=width,height=width*16//9,fps=fps,
            frames=32*fps,seconds=32,pcm_peak=round(peak,4),voice_seconds=[a['duration'] for a in voice],
            ffmpeg=imageio_ffmpeg.get_ffmpeg_version(),decode='OK')
data=json.dumps(report,indent=2)
(root/'audit.json').write_text(data,encoding='utf8')
print(data)
