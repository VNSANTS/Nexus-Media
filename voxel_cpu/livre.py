"""Direção procedural a partir de prosa em português."""
import re, unicodedata, hashlib, json, math, random, argparse, time, subprocess
from pathlib import Path
from functools import lru_cache
from studio import faces, np, Image, ImageDraw, ImageFont, ImageChops, ff, boxes, pack, raster, light, smooth, PROFILES
import lia
from PIL import ImageColor, ImageFilter

def norm(x):
    return unicodedata.normalize("NFKD",x.lower()).encode("ascii","ignore").decode()

places={
    'oficina':'oficina|relogi|laboratorio|atelie',
    'gruta':'caverna|gruta|mina|tunel|subsolo',
    'ponte':'ponte|passarela',
    'mata':'floresta|bosque|mata|selva|arvore',
    'areia':'deserto|duna|areia',
    'neve':'neve|geleira|inverno',
    'vila':'cidade|vila|aldeia|casa|rua',
    'lago':r'lago\w*|mar\b|agua\b|praia|cais|margem|rio\b'}
def parse(text):
    shots=[]
    place='lago'
    last_actor='lia'
    for line in text.splitlines():
        line=line.strip()
        if not line:continue
        direction,phrase=('',line)
        if line.startswith('['):
            direction,sep,phrase=line[1:].partition(']')
            if not sep or not phrase.strip():raise ValueError('Indicação sem fala')
        for part in ([phrase] if direction else re.split(r'(?<=[.!?])\s+',phrase)):
            chunks=[]
            for word in part.split():
                if len(word)>25:raise ValueError('Palavra longa demais para a legenda')
                if not chunks or len(chunks[-1])+len(word)>44:chunks.append(word)
                else:chunks[-1]+=' '+word
            for chunk in chunks:
                # A direção pode substituir a ação narrada ou só sugerir a lente.
                camera_only=norm(direction).strip() in ('close','plano geral','detalhe','panoramica')
                x=norm(direction+' '+chunk if camera_only else direction or chunk)
                def has(pattern):return bool(re.search(r'\b(?:'+pattern+r')',x))
                def action(pattern):
                    return any(not re.search(r'\b(nao|nunca|sem|parou de)\s*$',x[:m.start()])
                               for m in re.finditer(r'\b(?:'+pattern+r')',x))
                found=[(m.start(),key) for key,pattern in places.items()
                       for m in re.finditer(r'\b(?:'+pattern+r')',x)]
                match=max(found)[1] if found else None
                if match:place=match
                run=action('corr(?:e|i|a|o)|dispar|fug|atravess')
                jump=action('salt|pul')
                lift=action('ergu|levant|ilumin|apont|acend')
                door=has(r'porta(?:s|l|o)?\b')
                twin=has('duas|ambas|gemeas')
                wall=has('lanternas|decima segunda')
                hero=has('lia\\b|ela\\b|menin|garot|crianca|heroi|personagem|voce') or run or jump or lift or twin or has('camin|andou|passos')
                father=has(r'pai\b|homem|senhor') and not has(r'lia\b|ela\b|menina')
                if has(r'ele\b') and not has(r'lia\b'):father=last_actor=='pai'
                if father:
                    hero=False
                    last_actor='pai'
                elif hero:last_actor='lia'
                if not direction and not (hero or father) and has(r'ele\b|ficou|olhou|sorriu'):
                    father=last_actor=='pai'
                    hero=not father
                shots.append(dict(text=chunk,place=place,description=direction,run=run,jump=jump,lift=lift,
                    walk=action('caminh(?:a|ou)|andou|anda|passos'),open=door and action('abr|abert'),door=door,
                    hero=hero and not wall,father=father,twin=twin,wall=wall,close=has('close|detalhe|rosto'),
                    rain=has('chuv|tempor|garoa'),rise=has('surg|emerg|subi|aparec') and place=='ponte',
                    turn=action('virou|gir|voltou'),bell=has('sino'),wide=has('geral|panoram'),
                    fallback=not (match or hero or father or door or wall),index=len(shots)))
    if not shots:raise ValueError('Roteiro vazio')
    return shots

@lru_cache(24)
def world(place):
    items,b=boxes()
    r=random.Random(910)
    water=place in ('ponte','lago')
    inside=place in ('gruta','oficina')
    if not inside:
        for j in range(130):
            x=r.uniform(-40,40)
            z=r.uniform(-43,-16)
            h=r.uniform(2,11)+abs(x)*.35
            b(x,h/2-1,z,3,h,4,r.choice(['#152c54','#243663','#34345b']))
            b(x,h-1,z,3,.22,4,'#ffc984' if place=='areia' else '#8eabc8')
    if place=='oficina':
        for j in range(33):
            x=j*.52-8.32
            b(x,4,-3.8,.505,12,.22,r.choice(['#522f3b','#633c42','#704247']))
        for y in (.3,1.7,3.25,4.85,6.4):
            b(0,y,-3.48,17,.16,.36,'#2b1c30')
            b(0,y+.09,-3.45,17,.035,.37,'#efa452')
        for j in range(72):
            x=r.choice([-1,1])*r.uniform(3.2,7)
            y=r.choice([.7,2.1,3.65,5.25])
            b(x,y,-3.22,.15,.68,.25,r.choice(['#206768','#9b4343','#bf7950']))
        for x,y in [(-2.5,4.7),(2.4,4.7),(0,5.5),(-3,2),(3,2)]:
            for j in range(24):
                a=j*math.pi/12
                b(x+.92*math.sin(a),y+.92*math.cos(a),-3.1,.23,.24,.16,'#e49b45',lia.rz(-a))
            for a,length in [(.55,.72),(-1.05,.54)]:
                b(x+math.sin(a)*length/2,y+math.cos(a)*length/2,-2.95,.075,length,.06,'#ffdc91',lia.rz(-a))
    if not water:
        for i in range(22):
            for j in range(11):
                x=(j-5)*1.6+(i%2)*.78
                base={'mata':'#245047','areia':'#cb844d','neve':'#b8d9eb','oficina':'#74423c'}.get(place,'#34435a')
                b(x,-.2,4-i*.83,1.59,.39,.82,r.choice([base,base,base,'#463543' if inside else base]))
                b(x+.21,.002,4-i*.83,.39,.008,.046,'#9c7457' if place in ('areia','oficina') else '#456075')
    if place in ('mata','neve','lago','ponte','vila'):
        for i in range(80):
            x=r.uniform(-18,18)
            z=r.uniform(-21,-10) if abs(x)<(7 if water else 2.6) else r.uniform(-18,-.8)
            h=r.uniform(2.5,7.5)
            if water:b(x,-.1,z,3,.7,3,'#193447')
            b(x,h*.42,z,.42,h*.9,.43,'#362839')
            for k in range(4):
                a=(1-.2*k)*h*.53
                b(x,h*(.58+.14*k),z,a,h*.2,a,r.choice(['#134752','#1d6058','#215667']))
                if place=='neve':b(x,h*(.68+.14*k),z,a,.14,a,'#c1def8')
    if place=='vila':
        for x in (-3,3):
            for z in (-4,-8,-12):
                b(x,1.5,z,2.8,3,3,'#cd8b63')
                for j in range(6):b(x,3+j*.24,z,3.4-.5*j,.27,3.6,'#ad4047')
                for dx in (-.62,.62):b(x+dx,1.7,z+1.51,.52,.83,.06,'#ffeb9d')
    if place=='gruta':
        for j in range(30):
            b((j-15)*.7,7,-10,.71,14,.81,'#0e1b33')
        for j in range(160):
            x=r.uniform(-11,11)
            z=r.uniform(-12,-6) if abs(x)<2.65 else r.uniform(-11,.2)
            h=r.uniform(3,12)
            b(x,h/2,z,1.3,h,1.4,r.choice(['#16273f','#233051','#272843','#183851']))
            b(x,h*.16,z+.72,1.31,.08,.07,'#4d7781')
        for j in range(90):
            x=r.choice([-1,1])*r.uniform(1.84,5)
            z=r.uniform(-6,1)
            h=r.uniform(.2,1.68)
            b(x,h/2,z,.17,h,.18,r.choice(['#38ccb9','#598aec','#6deedd']),lia.rz(r.uniform(-.41,.41)))
    if place=='areia':
        for j in range(85):
            x=r.choice([-1,1])*r.uniform(2,13)
            h=r.uniform(.4,3)
            b(x,h/2,r.uniform(-12,0),2,h,2,'#ecab61')
    if place=='lago':
        # Farol de O Sinal na margem distante.
        for j in range(17):
            a=3.1-j*.071
            b(-2.85,.24+.48*j,-14,a,.49,a,'#bf4142' if j//4%2 else '#eedaca')
        for y,a in [(8.25,3.6),(8.55,3),(10.5,3.4),(10.8,2.6),(11.1,1.7),(11.4,.85)]:
            b(-2.85,y,-14,a,.31,a,'#442c49' if y<10 else '#ae3944')
        b(-2.85,9.5,-14,1.85,1.68,1.86,'#ffdc81')
        for j in range(14):b(0,-.14,1-j*.46,4,.27,.44,'#895254' if j%3 else '#663d49')
        for x in (-1.96,1.96):
            for j in range(4):
                b(x,.05,.82-j*1.73,.27,1,.27,'#462740')
                b(x,.38,.82-j*1.73,.31,.11,.31,'#e1a868')
    if place=='mata':
        for j in range(110):
            x=r.choice([-1,1])*r.uniform(1.15,4.5)
            z=r.uniform(-8,1)
            b(x,.05,z,.44,.22,.4,'#397355')
            if j%4==0:
                b(x,.27,z,.08,.37,.08,'#ffdfab')
                b(x,.48,z,.34,.12,.34,'#f15440')
                b(x,.55,z,.19,.06,.19,'#ff9067')
    if place in ('mata','lago','ponte'):
        for i in range(225):
            x=r.choice([-1,1])*r.uniform(1.55 if not water else 2.3,5)
            z=r.uniform(-10,1)
            h=r.uniform(.14,.95)
            b(x,h*.4,z,.074,h,.09,r.choice(['#258575','#3e9561','#1d5757']),lia.rz(r.uniform(-.46,.46)))
            if i%6==0:b(x,h*.91,z,.15,.16,.15,'#f5aa58')
    return pack(items)

@lru_cache(32)
def backdrop(w,place):
    h=w*16//9
    colors={'gruta':[(5,9,28),(25,96,127),(8,22,49)],'oficina':[(26,10,28),(176,70,39),(39,16,37)],
            'areia':[(38,63,137),(248,166,81),(125,56,54)],'neve':[(24,53,101),(210,224,255),(120,155,198)]}
    c=colors.get(place,[(5,10,42),(221,108,115),(4,21,42)])
    a=np.array([np.interp(np.arange(h),[0,h*.51,h],col) for col in zip(*c)]).T.astype('uint8')
    im=Image.fromarray(a[:,None,:]).resize((w,h))
    d=ImageDraw.Draw(im)
    r=random.Random(87)
    if place not in ('gruta','oficina'):
        for _ in range(260):
            x,y=r.random()*w,r.random()*h*.44
            s=w*r.uniform(.0005,.0024)
            d.ellipse((x,y,x+s,y+s),'#e2dcf5')
        x,y,s=w*.705,h*.202,w*.102
        light(im,x,y,w*.45,(84,61,45))
        d.ellipse((x-s,y-s,x+s,y+s),'#fff1c9')
        for _ in range(45):
            x,y=r.uniform(-.3,1)*w,r.uniform(.16,.39)*h
            d.rectangle((x,y,x+w*r.random()*.36,y+w*.004),'#955879' if y>.28*h else '#523967')
    if place in ('lago','ponte'):
        d.rectangle((0,h*.48,w,h),'#103552')
        for j in range(540):
            x,y=r.random()*w,r.uniform(.48,1)*h
            d.rectangle((x,y,x+w*r.random()*.115,y+w*.002),r.choice(['#205773','#163249','#2a6682']))
    return im

def lamp(b,x,y,z,on):
    b(x,y,z,.31,.4,.31,'#fff6ad' if on else '#775238')
    for a in [-1,1]:
        b(x,y+a*.226,z,.44,.082,.42,'#e39142')
        b(x+.175*a,y,z+.16,.038,.43,.038,'#452336')
    b(x,y+.33,z,.15,.14,.13,'#d38c4a')

def frame(s,u,w):
    h=w*16//9
    t=4*(s['index']+u)
    v=smooth(u)
    place=s['place']
    r=random.Random(72)
    moving=s['run'] or s['walk']
    z=(-3.2+3.2*v) if moving else 0
    cx=.82-1.42*v
    pos=(cx,1.5,4.5-.58*v+z)
    aim=(0,1.34,z)
    lens=1.28
    if s['twin']:pos=(cx,1.8,5.9-v);aim=(0,1.45,0)
    elif s['wall']:
        pos=(cx,2.1,4.5-1.15*v);aim=(0,2.42,-3)
        if s['close']:pos=(1.07+.45*v,3.1,.24-.88*v);aim=(1.53,3.19,-2.8)
    elif s['door']:
        pos=(cx,1.34,3.95-2*v);aim=(0,2.1,-3)
        if s['close']:pos=(.33-.52*v,2.1,1.27-.65*v)
    elif s['close']:pos=(-.74+.65*v,1.97,2.62-.54*v+z);aim=(.04,1.74,z)
    elif s['wide'] or not (s['hero'] or s['father']):
        pos=(-1.55+2*v,3.8-2.1*v,4.6);aim=(0,.66,-5.5)
    elif s['lift']:pos=(1.75-1.27*v,.8,3.65-.27*v);aim=(.12,1.39,0)
    elif s['father']:pos=(-1.3+1.12*v,1.92,4.1-v);aim=(0,1.84,0)
    cam=np.array(pos,float)
    fw=np.array(aim)-cam
    fw/=np.linalg.norm(fw)
    right=np.cross(fw,[0,1,0])
    right/=np.linalg.norm(right)
    m=np.stack([right,np.cross(fw,right),fw],1)
    f=lens*w
    def project(x,y,z):
        a,b,c=(np.array((x,y,z))-cam)@m
        return (w/2+a*f/c,h/2+b*f/c,f/c) if c>.1 else (-10000,-10000,0)
    im=backdrop(w,place).copy()
    d=ImageDraw.Draw(im)
    if place in ('lago','ponte'):
        for j in range(99):
            y=r.uniform(.49,1)*h
            x=(.69+r.uniform(-.14,.14)+.04*math.sin(t*3+j))*w
            d.rectangle((x,y,x+w*r.random()*.086,y+.0025*w),'#cf8779' if j%3 else '#ffe0a1')
    raster(im,world(place),cam,m,f)
    items,b=boxes()
    lights=[]
    def glow(x,y,z,col,size):
        lights.append((x,y,z,col,size))
    if place=='ponte':
        for j in range(20):
            height=-.19-(1-smooth((u-j*.034)*4))*.83 if s['rise'] else -.19
            if height<-.98:continue
            zz=1.45-j*.77
            b(0,height,zz,2.75,.36,.735,'#545274' if j%2 else '#404565')
            for sign in [-1,1]:
                b(sign*1.24,height+.19,zz,.12,.05,.72,'#66e2d6')
                if j%3==1:
                    b(sign*1.35,height+.5,zz,.28,.84,.31,'#242b48')
                    b(sign*1.35,height+.94,zz,.25,.13,.28,'#ffe08b')
    if s['door'] or place=='gruta':
        aperture=smooth((u-.22)*1.46) if s['open'] else 0
        b(0,2.1,-3.85,3.45,4.2,.31,'#723d38')
        for j in range(17):
            b((j-8)*.2,2.12,-3.665,.19,4.18,.04,'#ffaa50' if j%4 else '#dc6634')
        for j in range(7):
            b(0,.16+j*.15,-3.61-j*.004,2.33,.105,.06,'#643145')
        for sign in [-1,1]:
            x=sign*(.86+aperture*1.18)
            for j in range(6):
                b(x+sign*(j-2.5)*.28,2.1,-3.53,.273,4.2,.25,'#513041' if j%2 else '#694049')
            for y in [.42,1.05,3.25,3.88]:
                b(x,y,-3.32,1.7,.14,.15,'#d28b47')
                for dx in [-.63,0,.63]:b(x+dx,y,-3.21,.069,.069,.07,'#ffdc7a')
            for j in range(11):
                b(sign*1.96,.2+j*.41,-3.15,.47,.39,.71,'#3f4b6a' if j%2 else '#314561')
        b(0,4.39,-3.23,4.48,.36,.78,'#354159')
        x=aperture*1.18
        for j,a in enumerate([.93,.74,.66,.62,.52,.26]):
            b(x,1.8+j*.134,-3.03,a,.14,a*.6,'#e29c36' if j%2 else '#ffcd60')
        b(x,1.64,-3.03,.16,.19,.16,'#ffc56a')
        if aperture:glow(0,2,-3,'#ffba65',aperture*1.52)
    if place=='oficina':
        for xx,yy in [(-2.5,4.7),(2.4,4.7),(0,5.5),(-3,2),(3,2)]:
            a=math.floor(t)*math.pi/30
            b(xx+.39*math.sin(a),yy+.39*math.cos(a),-2.89,.027,.78,.04,'#ff6437',lia.rz(-a))
            b(xx,yy,-2.83,.11,.11,.06,'#ffdd76')
        for j in range(12):
            x,y=(j%6-2.5)*.62,1.99+(j//6)*1.23
            on=j<11 or (s['wall'] and s['lift'] and u>.52)
            lamp(b,x,y,-2.85,on)
            b(x,y+.58,-2.85,.029,.46,.03,'#d89450')
            if on:glow(x,y,-2.62,'#ff9c41',.61 if j!=11 else 1.28)
    if items:raster(im,pack(items),cam,m,f)
    if place=='lago':
        a,c,k=project(-2.85,9.5,-14)
        light(im,a,c,k*3,(121,73,24))
    if place in ('gruta','mata','oficina'):
        for sign in (-1,1):
            light(im,w*(.5+sign*.48),h*.46,w*.54,(7,52,62) if place!='oficina' else (62,24,4))
    for lx,ly,lz,col,size in lights:
        a,c,k=project(lx,ly,lz)
        if k:light(im,a,c,k*size,tuple(int(q*.56) for q in ImageColor.getrgb(col)))
    lights.clear()
    if s['hero'] or s['father']:
        for side in ([-1,1] if s['twin'] else [0]):
            x=side*.86
            y=.86*math.sin(math.pi*u) if s['jump'] else 0
            actor,put=boxes()
            father=s['father']
            def model(a,b,c,l,h,q,col,rot=None):
                if col=='#83383c' and (father or 'outra lia' in norm(s['description'])):
                    levels=s.get('levels',[])
                    if len(levels) and not side:h+=.082*levels[min(len(levels)-1,int(u*len(levels)))]
                if father:
                    col={'#ffb622':'#23636f','#cf6416':'#194357','#fb4939':'#97b4aa','#342336':'#7b6660','#59333b':'#ad9583'}.get(col,col)
                    b*=1.19
                    h*=1.19
                put(a,b,c,l,h,q,col,rot)
            yaw=-side*1.02 if side else .21*math.sin(t*.9)
            if s['turn']:yaw+=math.pi*v
            def shine(a,b,c,col,size):
                glow(a,b*1.19 if father else b,c,col,size*1.22)
            lia.draw(model,shine,t+.25*side,x,y,z,yaw,1 if s['run'] else .45 if s['walk'] else 0,smooth(u*1.55) if s['lift'] else .1)
            if father:
                for side2 in (-1,1):
                    put(side2*.35,1.975,.43,.146,.35,.13,'#62444a',lia.ry(yaw))
                put(0,1.85,.43,.68,.17,.14,'#704846',lia.ry(yaw))
                put(0,2.058,.49,.31,.06,.075,'#5d3b42',lia.ry(yaw))
            xx,yy,k=project(x,0,z)
            d.ellipse((xx-k*.57,yy-k*.1,xx+k*.57,yy+k*.1),'#19192e')
            mesh=pack(actor)
            if not s['close']:
                shade=mesh[0].copy()
                shade[:,:,0]=np.clip(shade[:,:,0]-.32*shade[:,:,1],-1.95 if side else -1.35,1.95 if side else 1.35)
                shade[:,:,2]-=.22*shade[:,:,1]
                shade[:,:,1]=.01
                plane=(shade-cam)@m
                uv=plane[:,:,:2]*f/np.maximum(.06,plane[:,:,2:])+[w/2,h/2]
                for poly in uv[:,faces[[0,3,5]]].reshape(-1,8).tolist():
                    d.polygon(poly,'#211a31')
            # Luz da lanterna nas superfícies próximas, com queda por distância.
            verts,normals,colors=mesh
            dist=np.linalg.norm(verts.mean(1)-np.array(lights[-1][:3]),axis=1)
            warm=np.exp(-dist*1.65)[:,None]*[75,32,6]
            warm[(colors==[244,171,116]).all(1)]=0
            raster(im,(verts,normals,np.clip(colors+warm,0,255)),cam,m,f)
    for lx,ly,lz,col,size in lights:
        a,c,k=project(lx,ly,lz)
        if k:light(im,a,c,k*size,tuple(int(q*.56) for q in ImageColor.getrgb(col)))
    for j in range(100 if not s['rain'] else 144):
        x=(r.random()+.016*math.sin(t+j))*w
        y=((r.random()+t*(.72 if s['rain'] else .11 if place=='neve' else -.021))%1)*h
        size=r.uniform(.0008,.004)*w
        if s['rain']:d.line((x,y,x-w*.013,y+h*.018),'#8daabe',max(1,w//820))
        else:d.ellipse((x,y,x+size,y+size),'#e9faff' if place=='neve' else '#ffcf84' if j%2 else '#75e8e5')
    # Difusão de altas luzes calculada em uma cópia reduzida.
    mini=im.resize((90,160),Image.Resampling.BILINEAR)
    bloom=mini.point([max(0,int((q-159)*.60)) for q in range(256)]*3).filter(ImageFilter.GaussianBlur(2.1))
    im=ImageChops.add(im,bloom.resize(im.size,Image.Resampling.BILINEAR))
    d=ImageDraw.Draw(im)
    if .033<u<.953:
        words=s['text'].split()
        label=s['text'] if len(words)==1 or len(s['text'])<=20 else min((' '.join(words[:i])+'\n'+' '.join(words[i:]) for i in range(1,len(words))),key=lambda a:max(map(len,a.splitlines())))
        font=caption(w)
        if d.multiline_textbbox((0,0),label,font)[2]>w*.91:font=ImageFont.truetype('arialbd.ttf',int(font.size*w*.9/d.multiline_textbbox((0,0),label,font)[2]))
        d.multiline_text((w*.5,h*.804),label,font=font,anchor='mm',align='center',spacing=int(w*.012),fill='#fff8df',stroke_width=max(1,round(w*.005)),stroke_fill='#0b1023')
    return im

@lru_cache(None)
def caption(w):return ImageFont.truetype('arialbd.ttf',round(w*.058))
def board(shots,w=180):
    h=w*16//9
    im=Image.new('RGB',(4*w,((len(shots)+3)//4)*h))
    for j,s in enumerate(shots):im.paste(frame(s,.64,w),(j%4*w,j//4*h))
    return im


def stamp(ms):
    seconds,ms=divmod(ms,1000)
    minutes,seconds=divmod(seconds,60)
    hours,minutes=divmod(minutes,60)
    return f'{hours:02}:{minutes:02}:{seconds:02},{ms:03}'

def verify(path,shots,w,fps):
    root=path.parent
    exe=ff.get_ffmpeg_exe()
    report=subprocess.run([exe,'-hide_banner','-xerror','-i',str(path),'-map','0:v','-map','0:a','-progress','pipe:1','-nostats','-f','null','-'],capture_output=True,text=True,check=True)
    duration=len(shots)*4
    for token in ('Video: h264','Audio: aac',f'{w}x{w*16//9}',f'{fps} fps','Duration: '+stamp(duration*1000).replace(',','.')[0:-1]):
        if token not in report.stderr:raise ValueError(token)
    for token in (f'frame={fps*duration}','drop_frames=0','dup_frames=0','progress=end'):
        if token not in report.stdout.splitlines():raise ValueError(token)
    (root/'ffmpeg.txt').write_text(report.stderr+report.stdout,encoding='utf8')
    subprocess.run([exe,'-v','error','-y','-i',str(path),'-vf',f'fps=1/4,scale=180:320,tile=4x{(len(shots)+3)//4}','-frames:v','1',str(root/'quadros.png')],check=True)
    voice=json.loads((root/'voz.json').read_text())
    if len(voice)!=len(shots) or any(not 0<q['duration']<3.66 for q in voice):raise ValueError('Duração da voz')
    with path.open('rb') as src:digest=hashlib.file_digest(src,'sha256').hexdigest()
    return dict(seconds=duration,width=w,height=w*16//9,fps=fps,frames=duration*fps,sha256=digest,bytes=path.stat().st_size,decode='OK')

def produce(src,profile,plan_only=False):
    start=time.perf_counter()
    data=src.read_text(encoding='utf-8-sig')
    shots=parse(data)
    if plan_only:profile='plano'
    root=Path('out')/(src.stem+'-'+hashlib.sha256(data.encode()).hexdigest()[:8])/profile
    root.mkdir(parents=True,exist_ok=True)
    print(root,flush=True)
    for shot in shots:
        if shot['fallback']:print(f"Plano {shot['index']+1}: sem ação reconhecida, mantendo ambiente {shot['place']}.")
    (root/'planos.json').write_text(json.dumps(shots,indent=2,ensure_ascii=False),encoding='utf8')
    board(shots,270).save(root/'prancha.png')
    subs=''.join(f"{j+1}\n{stamp(4000*j+132)} --> {stamp(4000*j+3812)}\n{s['text']}\n\n" for j,s in enumerate(shots))
    (root/'pt-BR.srt').write_text(subs,encoding='utf8')
    if plan_only:return root
    import trilha
    trilha.mix(shots,root)
    w,fps=PROFILES[profile]
    internal=1260 if profile=='master' else w
    tmp=root/'parte.mp4'
    cmd=[ff.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{internal}x{internal*16//9}','-r',str(fps),'-i','-','-i',str(root/'mix.wav'),'-vf',f'scale={w}:{w*16//9}:flags=lanczos,vignette=PI/5,fade=t=in:d=0.25,fade=t=out:st={len(shots)*4-.5}:d=0.5','-c:v','libx264','-threads','3','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',str(tmp)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for j,shot in enumerate(shots):
            print(j+1,round(time.perf_counter()-start,1),flush=True)
            for k in range(fps*4):
                proc.stdin.write(frame(shot,k/(fps*4),internal).tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError('Falha no FFmpeg')
    result=verify(tmp,shots,w,fps)
    tmp.replace(root/(src.stem+'.mp4'))
    result['elapsed']=round(time.perf_counter()-start,2)
    (root/'audit.json').write_text(json.dumps(result,indent=2))
    from finalizar import finish
    finish(root/(src.stem+".mp4"))
if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('script',type=Path,nargs='?',default=Path('EP03.txt'))
    arg.add_argument('--profile',choices=PROFILES,default='draft')
    arg.add_argument('--plano',action='store_true',help='Gerar prancha, legendas e planos sem sintetizar ou codificar.')
    args=arg.parse_args()
    produce(args.script,args.profile,args.plano)
