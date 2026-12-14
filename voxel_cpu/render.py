import math, random, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
P=Path(__file__).parent
W,H=720,1280; FPS=24; DUR=18
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
SMALL='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
font=lambda n:ImageFont.truetype(FONT,n)
F1,F2,F3=font(44),font(30),font(22)
# y up, z forward; use deterministic individual block palettes
rng=random.Random(48)
def shade(c,k):return tuple(max(0,min(255,int(v*k))) for v in c)
def mix(a,b,t):return tuple(int(x*(1-t)+y*t) for x,y in zip(a,b))
def norm(v):return v/np.linalg.norm(v)
class Camera:
 def __init__(self,pos,target,focal=930):
  self.p=np.array(pos,float); self.f=norm(np.array(target)-self.p); self.r=norm(np.cross(self.f,[0,1,0])); self.u=np.cross(self.r,self.f);self.focal=focal
 def project(self,v):
  v=np.array(v)-self.p; z=v@self.f
  if z<.12:return None
  return (W/2+self.focal*(v@self.r)/z,H*.48-self.focal*(v@self.u)/z,z)
# right cross points left with this coordinate convention; fine for image
# each block has face shades and optional top patches
class Block:
 def __init__(self,x,y,z,sx,sy,sz,c,top=None,tex=False): self.x=x;self.y=y;self.z=z;self.sx=sx;self.sy=sy;self.sz=sz;self.c=c;self.top=top;self.tex=tex
 def faces(self,cam):
  x,y,z=self.x,self.y,self.z;a,b,c=self.sx,self.sy,self.sz
  v=[(x,y,z),(x+a,y,z),(x+a,y+b,z),(x,y+b,z),(x,y,z+c),(x+a,y,z+c),(x+a,y+b,z+c),(x,y+b,z+c)]
  # visible faces only
  fs=[([0,1,2,3],(0,0,-1),.77),([5,4,7,6],(0,0,1),.64),([4,0,3,7],(-1,0,0),.91),([1,5,6,2],(1,0,0),.61),([3,2,6,7],(0,1,0),1.10),([4,5,1,0],(0,-1,0),.43)]
  for i,(ids,n,k) in enumerate(fs):
   verts=[v[j] for j in ids];cen=np.mean(verts,axis=0)
   if np.dot(cam.p-cen,n)<=0:continue
   pts=[cam.project(q) for q in verts]
   if any(q is None for q in pts):continue
   depth=sum(q[2] for q in pts)/4
   color=shade(self.top if i==4 and self.top else self.c,k)
   fog=min(.60,max(0,(depth-13)/30));color=mix(color,(55,86,97),fog)
   yield depth,[(p[0],p[1]) for p in pts],color,self.tex,i

def cube(x,y,z,s,c,top=None,tex=False):return Block(x,y,z,s,s,s,c,top,tex)
stone=[(76,82,82),(89,91,87),(68,77,80),(103,101,90),(85,87,79)]
grass=[(71,112,48),(85,133,58),(66,109,47),(94,132,57)]
world=[]
# floor, path, perimeter slopes
for z in range(-8,15):
 for x in range(-8,9):
  path=abs(x)<=1 and z<7
  if path: c=(113+rng.randrange(-12,13),90,66); top=(133+rng.randrange(-15,16),113,75)
  else: c=(83,65,48);top=rng.choice(grass)
  world.append(Block(x,-1,z,1,1,1,c,top,True))
# portal ruin: wall at z=6, inner dark aperture and ruined shoulders
for x in range(-5,5):
 for y in range(0,6):
  if abs(x+.5)<1.5 and y<4:continue
  if y>=4 and abs(x+.5)>3.5 and rng.random()<.7:continue
  if y>=5 and rng.random()<.55:continue
  world.append(cube(x,y,6,1,rng.choice(stone),tex=True))
# pillars / stones
for x,z in [(-4,3),(5,2),(-5,5),(5,5),(-4,-2),(5,-1),(-6,0),(6,-2)]:
 h=rng.choice([1,1,2,3]);
 for y in range(h):world.append(cube(x,y,z,1,rng.choice(stone),tex=True))
# trunks and leaf clusters
for x,z,h in [(-6,-4,4),(5,-5,4),(-6,3,5),(6,4,5),(-5,9,5),(5,10,4),(-8,7,4),(8,0,4),(-7,-7,4),(7,-7,5)]:
 for y in range(h):world.append(Block(x+.18,y,z+.18,.64,1,.64,(98,68,40),None,True))
 for yy in range(h-1,h+2):
  r=1 if yy==h+1 else 2
  for dx in range(-r,r+1):
   for dz in range(-r,r+1):
    if abs(dx)+abs(dz)>r+1 or (abs(dx)==r and abs(dz)==r):continue
    world.append(cube(x+dx,yy,z+dz,1,rng.choice([(43,81,47),(54,103,54),(65,116,59),(35,76,49)]),tex=True))
# dark background wall behind portal
for x in range(-2,2):
 for y in range(4):world.append(cube(x,y,8,1,(15,23,30)))
# flowers, tufts
for _ in range(43):
 x=rng.choice([-1,1])*rng.uniform(2.3,7.5);z=rng.uniform(-6,11)
 world.append(Block(x,0,z,.12,.22,.12,(87,140,60)))
 if rng.random()<.30:world.append(Block(x-.025,.22,z-.025,.17,.13,.17,rng.choice([(224,158,62),(184,74,65),(206,218,153)])))
# character block model, origin center, legs articulated by z swings, skin and face details facing portal (+z)
def hero(x,z,t,walking=True):
 skin=(193,139,97); shirt=(38,141,155); pants=(48,56,89);hair=(66,43,31);boots=(41,46,49)
 phase=math.sin(t*10) if walking else 0; bob=abs(phase)*.045
 out=[Block(x-.34, .80+bob,z-.21,.68,.68,.42,shirt),Block(x-.32,1.48+bob,z-.32,.64,.64,.64,skin),Block(x-.33,1.99+bob,z-.33,.66,.16,.66,hair),Block(x-.33,1.70+bob,z-.335,.66,.31,.11,hair)]
 # eyes face front, only visible when camera in front
 for dx in [-.19,.10]:out.append(Block(x+dx,1.77+bob,z+.323,.10,.09,.025,(25,40,44)))
 for k,dx in enumerate([-.31,.015]):
  dz=.16*phase*(1 if k==0 else -1);out += [Block(x+dx,.20+bob,z-.16+dz,.29,.61,.32,pants),Block(x+dx,.05+bob,z-.21+dz,.29,.18,.40,boots)]
 for k,dx in enumerate([-.56,.35]):
  dz=.18*phase*(1 if k else -1);out += [Block(x+dx,.92+bob,z-.15+dz,.21,.52,.30,shirt),Block(x+dx,.75+bob,z-.15+dz,.21,.22,.30,skin)]
 # backpack
 out.append(Block(x-.23,1.00+bob,z-.36,.46,.50,.16,(92,64,44)))
 return out
# portal pixels glow in aperture on z 6.05
prng=random.Random(12); portal_cells=[(i,j,prng.random()*6.28) for i in range(10) for j in range(14)]
def portal(t,power):
 blocks=[]
 for i,j,ph in portal_cells:
  a=(math.sin(t*5+ph+i*.31+j*.22)+1)/2
  base=mix((15,23,34),(28,145,160),power*(.28+.62*a));
  if power>.4 and (i in [0,9] or j in [0,13]):base=mix(base,(62,249,221),power*.75)
  blocks.append(Block(-1.0+i*.20,.10+j*.27,6.38,.198,.268,.045,base))
 return blocks
# distant gradient sky with layered mountain silhouettes
sky=Image.new('RGB',(W,H));d=ImageDraw.Draw(sky)
for y in range(H):
 q=min(1,y/(H*.8));d.line((0,y,W,y), fill=mix((30,61,93),(176,156,112),q))
for k in range(3):
 rr=random.Random(42+k);pts=[(-30,650+k*50)]+[(x,440+k*55+rr.randint(-45,80)) for x in range(-30,W+80,70)]+[(W+20,H),(-30,H)];d.polygon(pts,fill=[(64,93,109),(52,82,86),(42,73,68)][k])
# screen dark vignette and film overlays
Y,X=np.mgrid[0:H,0:W];vignette=np.clip(1-.32*((X-W/2)/(W*.64))**2-.18*((Y-H/2)/(H*.60))**2,.55,1).astype(np.float32)[...,None]
# batch projection of block faces; cached world geometry avoids per-face Python numpy overhead
FACE_IDS=np.array([[0,1,2,3],[5,4,7,6],[4,0,3,7],[1,5,6,2],[3,2,6,7],[4,5,1,0]])
NORMALS=np.array([[0,0,-1],[0,0,1],[-1,0,0],[1,0,0],[0,1,0],[0,-1,0]])
SHADES=np.array([.77,.64,.91,.61,1.10,.43])
CORNERS=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]])
def geometry(blocks):
 if not blocks:return None
 origin=np.array([[b.x,b.y,b.z] for b in blocks]); size=np.array([[b.sx,b.sy,b.sz] for b in blocks]);verts=origin[:,None,:]+CORNERS[None,:,:]*size[:,None,:];fs=verts[:,FACE_IDS,:].reshape(-1,4,3);cent=fs.mean(1);normals=np.tile(NORMALS,(len(blocks),1));cols=np.array([[b.top if j==4 and b.top else b.c for j in range(6)] for b in blocks]).reshape(-1,3)*np.tile(SHADES,len(blocks))[:,None];tex=np.repeat([b.tex for b in blocks],6);ids=np.tile(np.arange(6),len(blocks));return fs,cent,normals,cols,tex,ids
STATIC=geometry(world)
def fastfaces(geo,cam):
 if geo is None:return []
 fs,cent,normals,cols,tex,ids=geo
 visible=np.einsum('ij,ij->i',cam.p-cent,normals)>0
 fs=fs[visible];cols=cols[visible];tex=tex[visible];ids=ids[visible]
 v=fs-cam.p;zz=v@cam.f;good=(zz>.12).all(1);v=v[good];zz=zz[good];cols=cols[good];tex=tex[good];ids=ids[good]
 x=W/2+cam.focal*(v@cam.r)/zz;y=H*.48-cam.focal*(v@cam.u)/zz
 good=(x.max(1)>=0)&(x.min(1)<=W)&(y.max(1)>=0)&(y.min(1)<=H)
 x=x[good];y=y[good];dep=zz[good].mean(1);cols=cols[good];tex=tex[good];ids=ids[good]
 fog=np.clip((dep-13)/30,0,.6)[:,None];cols=np.clip(cols*(1-fog)+np.array([55,86,97])*fog,0,255).astype(int)
 return list(zip(dep.tolist(),np.stack([x,y],axis=-1).tolist(),map(tuple,cols.tolist()),tex.tolist(),ids.tolist()))
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def render(t):
 if t<5.5:
  q=t/5.5; z=-4.3+3.2*q;cam=Camera((2.8-.5*q,3.2,-8.8+2.9*q),(0,1.6,1.0+q),850);walk=True;power=.03
 elif t<11.5:
  q=(t-5.5)/6; z=-1.1+4.0*smooth(q);cam=Camera((2.8-.25*q,2.8,-3.9+2.2*q),(0,1.95,5.2),980);walk=q<.91;power=.06+.94*smooth((q-.25)/.55)
 else:
  q=(t-11.5)/6.5;z=2.9;cam=Camera((2.2-.35*q,2.2,-.8+.55*q),(0,2.05,5.2),1020);walk=False;power=1
 # render faces painter ordered back to front
 im=sky.copy();draw=ImageDraw.Draw(im);faces=[]
 faces=fastfaces(STATIC,cam)+fastfaces(geometry(hero(.15,z,t,walk)+portal(t,power)),cam)
 # ominous large silhouette, eyes in portal surface, only appears at final beat
 if t>=13.2:
  q=smooth((t-13.2)/1.1); col=mix((30,100,105),(10,20,26),q)
  for b in [Block(-.65,.6,6.22,1.3,2.0,.10,col),Block(-.56,2.55,6.17,1.12,.93,.12,col),Block(-.96,1.15,6.22,.30,1.5,.10,col),Block(.66,1.15,6.22,.30,1.5,.10,col),Block(-.40,3.05,6.12,.27,.13,.10,(255,215,113)),Block(.13,3.05,6.12,.27,.13,.10,(255,215,113))]:faces.extend(b.faces(cam))
 faces.sort(key=lambda a:a[0],reverse=True)
 for dep,pts,col,tex,face in faces:
  if max(p[0] for p in pts)<0 or min(p[0] for p in pts)>W or max(p[1] for p in pts)<0 or min(p[1] for p in pts)>H:continue
  draw.polygon([tuple(p) for p in pts],fill=col)
  if tex and dep<11:
   # subtle blocky texture patches, bilinear face interpolation
   a,b,c,d=pts
   for i,j,k in [(1,1,.93),(3,2,1.055),(0,3,.96)]:
    def pt(u,v):return ((1-u)*(1-v)*a[0]+u*(1-v)*b[0]+u*v*c[0]+(1-u)*v*d[0],(1-u)*(1-v)*a[1]+u*(1-v)*b[1]+u*v*c[1]+(1-u)*v*d[1])
    u=i/4;v=j/4;draw.polygon([pt(u,v),pt(u+.20,v),pt(u+.20,v+.20),pt(u,v+.20)],fill=shade(col,k))
 # airborne dust & portal motes
 if power>.1:
  for k in range(32):
   r=random.Random(k+400); ph=r.random()*6.28; zz=6.1-r.random()*1.6; xx=math.sin(ph+t*.8)*r.uniform(.9,1.7); yy=(r.random()*4+t*.35)%4
   p=cam.project((xx,yy,zz));
   if p and 0<p[0]<W and 0<p[1]<H:
    sz=max(2,7/p[2]*3);draw.rectangle((p[0]-sz,p[1]-sz,p[0]+sz,p[1]+sz),fill=mix((36,93,100),(104,255,222),power))
 im=Image.fromarray((np.asarray(im)*vignette).astype(np.uint8));draw=ImageDraw.Draw(im)
 # cinematic lower gradient for text
 overlay=Image.new('RGBA',(W,H));od=ImageDraw.Draw(overlay)
 for y in range(850,H):od.line((0,y,W,y),fill=(4,10,17,int(205*((y-850)/(H-850))**1.1)))
 im=Image.alpha_composite(im.convert('RGBA'),overlay).convert('RGB');draw=ImageDraw.Draw(im)
 draw.rectangle((38,42,44,76),fill=(72,228,193));draw.text((57,42),'NEXUS  /  VOXEL STORIES',font=F3,fill=(233,240,232));draw.text((W-110,42),'01',font=F2,fill=(233,240,232))
 # text beats
 if t<2.8:lines=['EU NÃO DEVIA','TER VINDO AQUI.']
 elif t<5.5:lines=['Encontrei uma ruína','que não estava no mapa.']
 elif t<8.6:lines=['E então...','ela começou a brilhar.']
 elif t<11.5:lines=['Eu achei que','era uma passagem.']
 elif t<14.6:lines=['Mas alguma coisa','estava do outro lado.']
 elif t<16.4:lines=['Ela estava','esperando por mim.']
 else:lines=['NÃO ERA UMA','PASSAGEM.']
 for i,l in enumerate(lines):
  f=F1 if t<2.8 or t>=16.4 else F2;box=draw.textbbox((0,0),l,font=f);draw.text(((W-box[2])/2,1010+i*58),l,font=f,fill=(245,246,235),stroke_width=2,stroke_fill=(6,13,20))
 draw.rectangle((56,1196,W-56,1200),fill=(48,65,66));draw.rectangle((56,1196,56+(W-112)*t/DUR,1200),fill=(75,230,195))
 if t>=16.4:draw.text((W/2,1148),'CONTINUA...',font=F3,fill=(100,239,206),anchor='mm')
 return im

def audio():
 sr=44100;N=DUR*sr;t=np.arange(N)/sr;r=np.random.default_rng(12);s=np.zeros(N)
 # original cinematic dark drone with slow harmonic motion and wind
 s+=.055*np.sin(2*np.pi*55*t)*(.65+.35*np.sin(2*np.pi*.19*t));s+=.025*np.sin(2*np.pi*82.41*t+.15*np.sin(t));s+=.018*np.sin(2*np.pi*110*t)
 noise=r.normal(0,1,N);wind=np.convolve(noise,np.ones(400)/400,mode='same');s+=.20*wind
 def hit(at,duration,fn):
  i=int(at*sr);n=min(int(duration*sr),N-i);u=np.arange(n)/sr;s[i:i+n]+=fn(u,n)
 for at in np.arange(.5,10.4,.42):hit(at,.17,lambda u,n:.11*r.normal(0,1,n)*np.exp(-u*32)+.08*np.sin(2*np.pi*75*u)*np.exp(-u*25))
 hit(6.5,5,lambda u,n:.06*np.sin(2*np.pi*(85*u+12*u*u))*np.minimum(u/1.5,1)*np.exp(-u*.15))
 for at in [8.6,11.5,13.2,16.4]:hit(at,1.5,lambda u,n:.18*np.sin(2*np.pi*(65*u-10*u*u))*np.exp(-u*4)+.022*r.normal(0,1,n)*np.exp(-u*8))
 s*=np.minimum(t/.3,1)*np.minimum((DUR-t)/.2,1);s=np.clip(s,-1,1)
 with wave.open(str(P/'sound.wav'),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((s*32767).astype('<i2').tobytes())
if __name__=='__main__':
 import sys,time
 if '--preview' in sys.argv:
  for t in [1,7,10,14,17]:render(t).resize((360,640)).save(P/f'preview_{t}.png')
 else:
  audio();cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(P/'sound.wav'),'-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart','-shortest',str(P/'NEXUS_VoxelStories_EP01.mp4')];p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
  for i in range(DUR*FPS):
   p.stdin.write(render(i/FPS).tobytes())
   if i%48==0:print(f'{i}/{DUR*FPS}',flush=True)
  p.stdin.close();assert p.wait()==0
