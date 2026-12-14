"""Direção procedural a partir de prosa em português."""
import re, unicodedata, hashlib, json, math, random, argparse, time, subprocess
from pathlib import Path
from functools import lru_cache
from studio import np, Image, ImageDraw, ImageFont, ImageChops, ff, boxes, pack, raster, light, smooth, PROFILES
import lia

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
    'lago':'lago|mar|agua|praia|cais|margem|rio'}
def parse(text):
    shots=[]
    place='lago'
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
            for n,chunk in enumerate(chunks):
                x=norm(direction or chunk)
                def has(pattern):return bool(re.search(r'\b(?:'+pattern+r')',x))
                match=next((k for k,v in places.items() if has(v)),None)
                if match:place=match
                run=has('corr|dispar|fug|atravess')
                jump=has('salt|pul')
                lift=has('ergu|levant|ilumin|apont|acend')
                door=has('porta|portal|portao')
                twin=has('duas|ambas|gemeas')
                wall=has('lanternas|decima segunda')
                hero=has('lia\\b|ela\\b|menin|garot|crianca|heroi|personagem|voce') or run or jump or lift or twin or has('camin|andou|passos')
                father=has('pai|homem|senhor') and not hero
                shots.append(dict(text=chunk,place=place,description=direction,run=run,jump=jump,lift=lift,
                    walk=has('camin|andou|anda|passos'),open=door and has('abr|abert'),door=door,
                    hero=hero and not wall,father=father,twin=twin,wall=wall,close=has('close|detalhe|rosto'),
                    rain=has('chuv|tempor|garoa'),rise=has('surg|emerg|subi|aparec') and place=='ponte',
                    turn=has('virou|gir|voltou'),bell=has('sino'),wide=has('geral|panoram'),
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
            b(x,3,-3.8,.505,8,.22,r.choice(['#522f3b','#633c42','#704247']))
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
        for j in range(14):b(0,-.14,1-j*.46,4,.27,.44,'#895254' if j%3 else '#663d49')
        for x in (-1.96,1.96):
            for j in range(4):
                b(x,.05,.82-j*1.73,.27,1,.27,'#462740')
                b(x,.38,.82-j*1.73,.31,.11,.31,'#e1a868')
    if place in ('mata','lago','ponte'):
        for i in range(225):
            x=r.choice([-1,1])*r.uniform(1.55 if not water else 2.3,5)
            z=r.uniform(-10,1)
            h=r.uniform(.14,.95)
            b(x,h*.4,z,.074,h,.09,r.choice(['#258575','#3e9561','#1d5757']),lia.rz(r.uniform(-.46,.46)))
            if i%6==0:b(x,h*.91,z,.15,.16,.15,'#f5aa58')
    return pack(items)
