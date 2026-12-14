"""Mede o arquivo exportado e ajusta apenas o áudio quando necessário."""
import argparse
from pathlib import Path
import subprocess
import re
import json
import imageio_ffmpeg as ff

def command(*args):
    return subprocess.run([ff.get_ffmpeg_exe(),'-hide_banner','-nostats','-xerror',*map(str,args)],
                          check=True,text=True,capture_output=True).stderr

def volume(path):
    log=command('-i',path,'-vn','-af','ebur128=peak=true','-f','null','-')
    tail=log.split('Summary:')[-1]
    value=lambda name:float(re.search(name+r':\s*(-?[\d.]+)',tail)[1])
    return value('I'),value('Peak')

def finish(path):
    from livre import verify,PROFILES
    root=path.parent
    shots=json.loads((root/'planos.json').read_text(encoding='utf8'))
    w,fps=PROFILES[root.name]
    wave=root/'mix.wav'
    integrated,peak=volume(wave)
    gain=min(-14-integrated,-1.8-peak)
    tmp=root/'audio-final.part.mp4'
    for _ in range(3):
        command('-y','-i',path,'-i',wave,'-map','0:v:0','-map','1:a:0','-c:v','copy',
                '-af',f'volume={gain:.2f}dB','-c:a','aac','-b:a','160k','-movflags','+faststart',tmp)
        loud,true_peak=volume(tmp)
        if true_peak<=-1:break
        gain-=true_peak+1.6
    else:raise ValueError('Pico excessivo após codificação')
    stats=verify(tmp,shots,w,fps)
    qa=command('-i',tmp,'-vf','scale=270:480,blackdetect=d=0.4:pix_th=0.08,freezedetect=n=-56dB:d=1.5',
               '-an','-f','null','-')
    (root/'imagem.log').write_text(qa,encoding='utf8')
    alerts=[s for s in qa.splitlines() if 'black_start:' in s or 'freeze_start:' in s]
    if alerts:raise ValueError(alerts)
    previous=json.loads((root/'audit.json').read_text())
    stats.update(elapsed=previous['elapsed'],gain_db=round(gain,2),LUFS=loud,true_peak_db=true_peak,
                 black_or_freeze_events=len(alerts))
    tmp.replace(path)
    (root/'audit.json').write_text(json.dumps(stats,indent=2))
    print(stats)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('video',type=Path)
    finish(parser.parse_args().video)
