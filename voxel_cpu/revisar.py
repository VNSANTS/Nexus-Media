"""Prancha de revisão feita apenas com quadros decodificados."""
import argparse
import json
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg as ff

def grab(path,second,w):
    h=w*16//9
    data=subprocess.check_output([ff.get_ffmpeg_exe(),'-v','error','-ss',str(second),'-i',str(path),
          '-frames:v','1','-vf',f'scale={w}:{h}:flags=lanczos','-pix_fmt','rgb24','-f','rawvideo','-'])
    return Image.frombytes('RGB',(w,h),data)

def review(path,previous):
    root=path.parent
    sheets=json.loads((root/'audit.json').read_text())
    count=sheets['seconds']
    subprocess.run([ff.get_ffmpeg_exe(),'-y','-v','error','-i',str(path),'-vf',
                    f'fps=1,scale=135:240,tile=8x{(count+7)//8}','-frames:v','1',str(root/'segundos.png')],check=True)
    if previous:
        sheet=Image.new('RGB',(1112,1080),'#0d1523')
        draw=ImageDraw.Draw(sheet)
        for i,(source,name,beats) in enumerate([(previous,'02     O SINAL',[1.8,9.5,22.7,29.5]),
                                               (path,'03     A DÉCIMA SEGUNDA LANTERNA',[1.6,13.5,26.6,46.6])]):
            draw.text((10,540*i+9),name,fill='#ffda8d',font=ImageFont.truetype('arialbd.ttf',24))
            for j,t in enumerate(beats):sheet.paste(grab(source,t,270),(8+276*j,i*540+49))
        sheet.save(root/'comparacao.png')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('video',type=Path)
    parser.add_argument('--ep02',type=Path)
    options=parser.parse_args()
    review(options.video,options.ep02)
