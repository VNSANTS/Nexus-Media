import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np
import random, math, json, subprocess, argparse, time
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageColor
import imageio_ffmpeg as ff
import lia

def story(seed):
    rng=random.Random(seed)
    years=["dez","cem","vinte"][seed%3]
    kin=["pai","irmão","avô"][seed//3%3]
    if seed%2:
        return [
            "O sino só tocava quando alguém sumia.",
            f"A última vez foi há {years} anos.",
            "Lia seguiu o som até o cais.",
            "Três sinais cortaram a noite.",
            f"O {kin} dela tinha avisado.",
            "Nunca responda à terceira luz.",
            "Tarde demais. Quem tinha sumido?",
            "Lia olhou pra outra margem. Era ela."]
    return [
        rng.choice(["Um sino tocou debaixo da água.","O sino tocou no fundo do lago."]),
        f"Fazia {years} anos que a vila afundou.",
        "Lia correu até o fim do cais.",
        "O farol piscou três vezes.",
        f"Era o sinal do {kin} dela.",
        "Lia ergueu a lanterna e respondeu.",
        rng.choice(["Então, do outro lado da água...","Mas na margem oposta..."]) if seed else "Então, do outro lado da água...",
        ["Quem segurava a outra lanterna era Lia.","Lia viu a si mesma. De novo.","A outra Lia pediu silêncio."][seed//9%3]]

rgb=lru_cache(None)(ImageColor.getrgb)
corners=np.array([[x,y,z] for x in [-.5,.5] for y in [-.5,.5] for z in [-.5,.5]])
faces=np.array([[0,1,3,2],[4,5,7,6],[0,1,5,4],[2,3,7,6],[0,2,6,4],[1,3,7,5]])
normals=np.array([[-1,0,0],[1,0,0],[0,-1,0],[0,1,0],[0,0,-1],[0,0,1]])
def pack(items):
    pos,scale,color,rot=map(np.array,zip(*items))
    return (corners*scale[:,None,:])@rot.transpose(0,2,1)+pos[:,None,:],normals@rot.transpose(0,2,1),color
def boxes():
    items=[]
    def box(x,y,z,a,b,c,col,rotation=None):
        items.append(((x,y,z),(a,b,c),rgb(col),np.eye(3) if rotation is None else rotation))
    return items,box

@lru_cache(None)
def landscape():
    items,b=boxes()
    r=random.Random(131)
    for i in range(100):
        x=r.uniform(-48,48)
        z=r.uniform(-55,-27)
        h=r.uniform(3,14)+abs(x)*.38
        b(x,h/2,z,5,h,5,r.choice(['#253d61','#204367','#394569']))
        if h>14:b(x,h,z,5,.55,5,'#79a0ac')
    for i in range(115):
        x=r.uniform(-29,29)
        z=r.uniform(-26,-19) if abs(x)<9 else r.uniform(-22,2)
        h=r.uniform(.2,2)
        b(x,h/2,z,3,h,3,'#193447')
        b(x,h,z,3,.18,3,'#306661')
        s=r.uniform(.5,1.7)
        b(x,h+s,z,.32,2*s,.32,'#352839')
        for j in range(4):
            a=(1.85-.41*j)*s
            b(x,h+(1.4+j*.72)*s,z,a,s,a,r.choice(['#0d3745','#12505a','#20645f']))
    for x,z in [(-4,-11),(6,-10),(-1,-18),(-7,-6),(8,-3)]:
        b(x,.35,z,3,.7,2.8,'#573f55')
        for j in range(5):
            b(x,.77+.25*j,z,3.7-.67*j,.27,3.4,'#9a4855' if j%2 else '#753d53')
        b(x+.94,1.8,z,.5,1.8,.5,'#433149')
        b(x,.42,z+1.41,.48,.46,.04,'#ffac59')
    for j in range(17):
        a=3.1-j*.071
        b(2,.24+.48*j,-15,a,.49,a,('#bf4142' if j//4%2 else '#eedaca'))
        if j%4==2:b(2,.24+.48*j,-15+a/2,.34,.39,.06,'#26314a')
    for y,a in [(8.25,3.6),(8.55,3),(10.5,3.4),(10.8,2.6),(11.1,1.7),(11.4,.85),(11.7,.25)]:
        b(2,y,-15,a,.31,a,'#442c49' if y<10 else '#ae3944')
    for x in [-1.22,1.22]:
        for z in [-1.22,1.22]:b(2+x,9.5,-15+z,.18,2,.18,'#2a263d')
    for j in range(20):
        z=j*.54-.65
        b(0,.54,z,3.1+r.random()*.12,.21,.52,r.choice(['#815058','#95635c','#704457']))
        for x in [-1.27,1.27]:b(x,.65,z,.07,.013,.07,'#392d40')
        if j%4==0:
            for x in [-1.65,1.65]:
                b(x,.59,z,.32,1.25,.35,'#492b39')
                b(x,1.21,z,.36,.08,.39,'#ac7760')
                b(x,.97,z,.35,.14,.38,'#c89162')
    b(0,.34,-8,3,.55,2,'#344451')
    b(0,.59,-8,3,.09,2,'#457769')
    for i in range(100):
        x=r.choice([-1,1])*r.uniform(1.85,5)
        z=r.choice([r.uniform(-1,9),r.uniform(-9,-7)])
        h=r.uniform(.28,1.4)
        b(x,h/2,z,.075,h,.075,r.choice(['#299181','#245755','#549d72']))
        if i%3==0:b(x,h,z,.12,.32,.12,'#ee9559')
    for j in range(120):
        z=r.uniform(-.82,9.6)
        b(r.uniform(-1.35,1.35),.648,z,r.uniform(.09,.44),.004,.028,r.choice(['#ab7667','#5d3c4c']))
    for j in range(90):
        x=r.uniform(-10,10)
        z=r.uniform(-17,-4)
        if abs(x)<2:continue
        b(x,.016,z,.37,.035,.32,'#247569')
        if j%5==0:b(x,.1,z,.14,.12,.14,'#ff9489')
    for j in range(36):
        x=r.choice([-1,1])*r.uniform(1.3,1.65)
        b(x,.27,-8+r.uniform(-.94,.94),.46,r.uniform(.4,1.23),.41,'#355865')
    return pack(items)

def smooth(x):
    x=min(1,max(0,x))
    return x*x*(3-2*x)

@lru_cache(12)
def halo(size,col):
    if size>128:return halo(128,col).resize((size,size),Image.Resampling.BILINEAR)
    a=np.linspace(-1,1,size,dtype='f')
    return Image.fromarray((np.exp(-5*(a*a+(a*a)[:,None]))[:,:,None]*np.array(col,dtype='f')).astype('uint8'))
def light(im,x,y,r,col):
    r=max(2,min(int(r),im.width))
    x,y=int(x)-r,int(y)-r
    if x>=im.width or x+2*r<=0 or y>=im.height or y+2*r<=0:return
    bounds=(x,y,x+2*r,y+2*r)
    im.paste(ImageChops.add(im.crop(bounds),halo(r*2,col)),(x,y))

def raster(im,mesh,cam,m,f):
    verts,n,c=mesh
    w,h=im.size
    p=(verts-cam)@m
    z=p[:,:,2]
    xy=p[:,:,:2]*f/np.maximum(.04,z[:,:,None])+[w/2,h/2]
    keep=(z.max(1)>.08)&(xy[:,:,0].max(1)>0)&(xy[:,:,0].min(1)<w)&(xy[:,:,1].max(1)>0)&(xy[:,:,1].min(1)<h)
    verts,n,c,z,xy=verts[keep],n[keep],c[keep],z[keep],xy[keep]
    i,j=np.where(((cam-verts[:,faces[:,0]])*n).sum(2)>0)
    ids=faces[j]
    d=z[i[:,None],ids]
    good=d.min(1)>.05
    dep=d.mean(1)
    # Ordenar os detalhes coplanares da cabeça na direção do próprio rosto.
    if len(mesh[0])<200:
        head=np.flatnonzero((c==rgb('#f4ab74')).all(1) & (np.linalg.norm(verts[:,1]-verts[:,0],axis=1)>.8))
        if len(head):
            j0=head[0]
            center=verts[j0].mean(0)
            axis=n[j0,5]
            rel=verts[i[:,None],ids].mean(1)-center
            depth=rel@axis
            mask=(depth>.38)&(depth<.52)&(abs(rel@n[j0,3])<.43)&(abs(rel@n[j0,1])<.57)&(axis@(cam-center)>0)
            dep[mask]=((center-cam)@m[:,2])-depth[mask]

    pts=xy[i[:,None],ids]
    k=(.79+n[i,j]@[-.31,.34,.08])[:,None]
    fog=np.clip((dep[:,None]-7)/46,0,.93)
    cols=np.clip(c[i]*k*(1-fog)+fog*[87,137,166],0,255).astype('uint8').tolist()
    draw=ImageDraw.Draw(im)
    polygons=pts.reshape(-1,8).tolist()
    for idx in dep.argsort()[::-1]:
        if good[idx]:draw.polygon(polygons[idx],tuple(cols[idx]))
@lru_cache(None)
def font(w):
    return ImageFont.truetype("arialbd.ttf",round(w*.056))

def frame(t,w,lines):
    h=w*16//9
    i=int(t//4)
    u=t/4-i
    v=smooth(u)
    z=5.1*(1-smooth((t-8)/3.9)) if i==2 else 0
    shots=[
        ((-3+3*v,1.0+.7*v,-1.35),(0,3,-13),1.23),
        ((-6+2*v,4-2*v,-3),(-3,2.65,-12),1.31),
        ((1.1-.6*v,1.6+.45*v,z-3.7),(0,1.86,z),1.22),
        ((-2+3*v,3+3*v,-6),(2,7,-15),1.26),
        ((-1.3+.8*v,2.46,-2.7+.48*v),(0,2.37,0),1.41),
        ((2.1-1.6*v,1.44,-3.45),(0,2,0),1.42),
        ((-1.26-.26*v,2.56+v,2.8-v*1.3),(0,2,-8),1.23),
        ((.65-.55*v,2.42,-4.25-1.17*v),(.13,2.19,-8),1.33)]
    pos,target,zoom=shots[i]
    cam=np.array(pos,float)
    forward=np.array(target)-cam
    forward/=np.linalg.norm(forward)
    right=np.cross(forward,[0,1,0])
    right/=np.linalg.norm(right)
    m=np.stack([right,np.cross(forward,right),forward],1)
    f=w*zoom
    def proj(x,y,z):
        a,b,d=(np.array([x,y,z])-cam)@m
        return (w/2+f*a/d,h/2+f*b/d,f/d) if d>.08 else (-10000,-10000,0)
    horizon=int(h/2+f*m[2,1]/m[2,2])
    bands=[]
    for channel,colors in enumerate([(8,44,240,31,6),(14,75,141,100,19),(53,128,122,131,44)]):
        a=np.interp(np.arange(h),[0,horizon*.6,horizon,horizon+1,h],[*colors])
        bands.append(a)
    im=Image.fromarray(np.stack(bands,1).astype('uint8')[:,None,:]).resize((w,h))
    d=ImageDraw.Draw(im)
    r=random.Random(76)
    for _ in range(125):
        x=r.random()*w
        y=r.random()*horizon*.77
        s=r.random()*w*.003
        d.rectangle((x,y,x+s,y+s),'#9ebdd5')
    x,y=w*(.29+.04*v),horizon*.346
    s=w*.107
    light(im,x,y,s*3,(65,58,41))
    d.ellipse((x-s,y-s,x+s,y+s),'#fff1cd')
    for j in range(24):
        x=(r.random()+t*.005)%1*w
        y=r.uniform(.43,.87)*horizon
        a=r.uniform(.05,.25)*w
        d.rectangle((x,y,x+a,y+.004*h),'#77668c' if y>.66*horizon else '#374976')
    for _ in range(300):
        y=r.uniform(horizon,h)
        x=r.random()*w+math.sin(t*2+y/h*80)*w*.022
        a=r.random()*w*.095
        d.rectangle((x,y,x+a,y+w*.002),r.choice(['#326885','#245475','#38758b','#234763']))
    items,b=boxes()
    lights=[]
    def glow(*args):lights.append(args)
    pulse=sum(math.exp(-((t-k)/.21)**2) for k in [12.45,13.59,14.73])
    b(2,9.55,-15,1.86,1.65,1.86,'#fff8b0' if pulse>.23 else '#cd7851')
    glow(2,9.55,-15,'#ffab50',2+4*pulse)
    if i in (2,4,5,6,7):
        twin=i==7
        zz=-8 if twin else z
        lift=smooth((t-20.2)/1.85)

        lia.draw(b,glow,t,0,.66,zz,0 if twin else math.pi,max(0,1-smooth((t-10.8)/1.1)) if i==2 else 0,lift)
    # Faixa de reflexos quebrados sobre o lago.
    for j in range(37):
        a=j/37
        x,y,k=proj(2+.19*math.sin(11*j+t*3),0,-14+11*a)
        if k:
            length=k*(.16+r.random()*.82)
            d.rectangle((x-length,y,x+length,y+.006*w),'#e39766' if j%4==0 else '#82657a')
    raster(im,landscape(),cam,m,f)
    actors=pack(items)
    if i in (2,4,5,6,7):
        # Projeção paralela da silhueta sobre o piso do cais.
        shadow=actors[0][1:].copy()
        height=shadow[:,:,1]-.65
        shadow[:,:,0]=np.clip(shadow[:,:,0]+.44*height,-1.48,1.48)
        shadow[:,:,2]=np.clip(shadow[:,:,2]+.31*height,-8.95 if twin else -.89,-7.04 if twin else 9.83)
        shadow[:,:,1]=.65
        q=(shadow-cam)@m
        points=q[:,:,:2]*f/np.maximum(.05,q[:,:,2:])+[w/2,h/2]
        for poly in points[:,faces[[1,3,5]]].reshape(-1,8).tolist():
            d.polygon(poly,'#37283f' if not twin else '#213847')
    raster(im,actors,cam,m,f)
    response=sum(math.exp(-((t-k)/.17)**2) for k in (20.52,21.66,22.8))
    if i==6:
        # O brilho precede o corte para a segunda Lia.
        reveal=smooth((t-25.45)/2.45)
        x,y,k=proj(.76,1.96,-7.43)
        if reveal:
            size=k*.125*reveal
            d.rectangle((x-size,y-size,x+size,y+size),'#fff4c1')
            light(im,x,y,k*reveal*2.25,(221,132,45))
    for x,y,z,c,a in lights:
        if y<8:a*=1+response*.93
        xx,yy,k=proj(x,y,z)
        if k:light(im,xx,yy,k*a,tuple(int(q*(.38+.58*pulse if y>8 else .56+.41*response)) for q in rgb(c)))
    if i==0:
        # Ondas concêntricas do sino.
        for j in range(4):
            a=(t*.41+j*.25)%1
            x,y,k=proj(-.12,0,-4.6)
            radius=a*1.8*k
            d.arc((x-radius,y-radius*.16,x+radius,y+radius*.16),10,163,fill='#6abaca',width=max(1,w//500))
    for j in range(52):
        x=(r.random()+t*.013)%1*w
        y=(r.random()-t*.028)%1*h
        s=w*r.uniform(.001,.004)
        d.rectangle((x,y,x+s,y+s),'#ffd990' if j%3 else '#84f4ec')
    if .18<u*4<3.68:
        words=lines[i].split()
        label=min((' '.join(words[:n])+'\n'+' '.join(words[n:]) for n in range(1,len(words))),key=lambda a:max(map(len,a.splitlines())))
        d.multiline_text((w*.5,h*.803),label,font=font(w),anchor='mm',align='center',spacing=int(w*.012),fill='#fff8e7',stroke_width=max(1,int(w*.005)),stroke_fill='#10132a')
    return im

def board(lines,w=270):
    im=Image.new('RGB',(4*w,w*32//9))
    for i in range(8):im.paste(frame(i*4+2,w,lines),(i%4*w,i//4*w*16//9))
    return im

PROFILES={'draft':(270,12),'preview':(540,24),'master':(1080,30)}
def produce(profile,seed,script=None):
    import audio
    start=time.perf_counter()
    w,fps=PROFILES[profile]
    lines=story(seed)
    key=str(seed)
    if script:
        import hashlib
        data=script.read_bytes()
        lines=json.loads(data.decode('utf-8-sig'))
        if not isinstance(lines,list) or len(lines)!=8 or not all(isinstance(x,str) and len(x.split())>=2 and len(x)<=48 for x in lines):
            raise ValueError('Forneça uma lista JSON de oito falas de 2 ou mais palavras e até 48 caracteres.')
        key='custom-'+hashlib.sha256(data).hexdigest()[:12]
    folder=Path('out')/key/profile
    folder.mkdir(parents=True,exist_ok=True)
    shots=['Lago e sino','Vila inundada','Travelling no cais','Farol em contra-plongée','Reconhecimento','Resposta','Sobre o ombro','A outra Lia']
    (folder/'story.json').write_text(json.dumps([dict(start=i*4,shot=a,text=b) for i,(a,b) in enumerate(zip(shots,lines))],ensure_ascii=False,indent=2),encoding='utf8')
    board(lines).save(folder/'storyboard.png')
    subs=''.join(f'{i+1}\n00:00:{4*i:02},180 --> 00:00:{4*i+3:02},680\n{line}\n\n' for i,line in enumerate(lines))
    (folder/'pt-BR.srt').write_text(subs,encoding='utf8')
    audio.make(lines,folder)
    exe=ff.get_ffmpeg_exe()
    tmp=folder/'render.part.mp4'
    cmd=[exe,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{w*16//9}','-r',str(fps),'-i','-','-i',str(folder/'mix.wav'),'-vf','vignette=PI/5','-c:v','libx264','-threads','3','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',str(tmp)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for j in range(32*fps):
            if j%(4*fps)==0:print('Plano',j//(4*fps)+1,round(time.perf_counter()-start,2),flush=True)
            proc.stdin.write(frame(j/fps,w,lines).tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError('Falha na codificação')
    report=subprocess.run([exe,'-hide_banner','-xerror','-i',str(tmp),'-map','0:v','-map','0:a','-progress','pipe:1','-nostats','-f','null','-'],capture_output=True,text=True,check=True)
    if 'out_time=00:00:32.000000' not in report.stdout or f'{fps} fps' not in report.stderr or f'frame={32*fps}' not in report.stdout.splitlines() or 'Audio: aac' not in report.stderr or 'Video: h264' not in report.stderr or f'{w}x{w*16//9}' not in report.stderr:
        raise RuntimeError(report.stderr)
    tmp.replace(folder/'O-Sinal.mp4')
    seconds=round(time.perf_counter()-start,2)
    (folder/'validation.txt').write_text(report.stderr+report.stdout+f'\nTotal {seconds}s\n',encoding='utf8')
    print(folder,seconds)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--profile',choices=PROFILES,default='draft')
    parser.add_argument('--seed',type=int,default=0)
    parser.add_argument('--script',type=Path)
    args=parser.parse_args()
    produce(args.profile,args.seed,args.script)
