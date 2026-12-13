"""Generates the ASCII lotus scene on the home page.

Deterministic: the random generators are seeded, so the same code always
draws the same lotus, lily pads and blue ripples. Writes a JSON file with
one text layer per colour (petal edges, petal fill, seed pod, ripples, pads).
Usage: python scripts/lotus.py build/lotus.json
"""
import math, random, json
random.seed(11)
COLS, ROWS = 150, 84
CW, CH = 0.6, 1.0
BX, BY = 45.0, 37.0
# layers: 0 edge,1 fill,2 seed,3 water,4 leaf,5 whirl
L = [[[' ']*COLS for _ in range(ROWS)] for _ in range(6)]
def clear(r,c):
    for k in range(6): L[k][r][c]=' '
def put(k,r,c,ch): clear(r,c); L[k][r][c]=ch
def filled(r,c): return any(L[k][r][c]!=' ' for k in range(6))
def cells():
    for r in range(ROWS):
        for c in range(COLS): yield r,c,c*CW+CW/2,r*CH+CH/2
labels=[]
# ---- lily pads (drawn first; lotus sits on the big one)
pads=[
 dict(id=None,x=45,y=44.5,rx=31,ry=7.2,box=None,big=True),
 dict(id='projects',x=13,y=60,rx=12,ry=4.4,box=0.66),
 dict(id='experiments',x=32,y=56.8,rx=8.2,ry=2.7,box=0.72,small=True),
 dict(id='about',x=47,y=61.2,rx=8.5,ry=3.2,box=0.7,mid=True),
 dict(id='experience',x=68,y=60.5,rx=12,ry=4.4,box=0.66),
 dict(id='contact',x=84,y=54.6,rx=6.5,ry=2.6,box=0.72,small=True),
 dict(id=None,x=86,y=67,rx=3.6,ry=1.4),
 dict(id=None,x=3,y=50,rx=3.6,ry=1.4),
 dict(id=None,x=26,y=66.5,rx=2.2,ry=0.9),
 dict(id=None,x=7,y=72.5,rx=6.5,ry=2.4),
 dict(id=None,x=45,y=70,rx=6.5,ry=2.2),
 dict(id=None,x=24,y=73.5,rx=3.6,ry=1.3),
 dict(id=None,x=63,y=71.5,rx=3,ry=1.1),
 dict(id=None,x=78,y=74,rx=5,ry=1.8),
 dict(id=None,x=36,y=78,rx=3.2,ry=1.2),
 dict(id=None,x=56,y=78.5,rx=5,ry=1.7),
 dict(id=None,x=14,y=81,rx=3,ry=1.1),
 dict(id=None,x=88,y=80.5,rx=5.5,ry=2.0),
 dict(id=None,x=70,y=82.5,rx=2.6,ry=1.0),
 dict(id=None,x=27,y=82.5,rx=5,ry=1.6),
]
def vein(ang):
    a=abs(math.degrees(ang))%180
    return '-' if a<20 or a>160 else ('\\' if a<70 else ('|' if a<110 else '/'))
for p in pads:
    box=p.get('box')
    for r,c,x,y in cells():
        d=math.hypot((x-p['x'])/p['rx'],(y-p['y'])/p['ry'])
        if d>=1: continue
        ang=math.atan2((y-p['y'])/p['ry'],(x-p['x'])/p['rx'])
        if -0.32<ang<0.0 and d>0.3: continue  # notch
        if box and d<box: clear(r,c); continue
        if d>0.9: put(4,r,c,random.choice('#@%#'))
        elif d>0.82: put(4,r,c,random.choice('+=*'))
        elif box and d<box+0.06: put(4,r,c,'.' if (r+c)%2 else ' ')
        elif p.get('big') and abs(math.sin(ang*7))<0.16 and d>0.25: put(4,r,c,vein(ang))
        else: put(4,r,c,random.choice('   .:-') if not p.get('big') else random.choice(' ..:-+:'))
    if p['id']: labels.append(dict(kind=p['id'],x=p['x'],y=p['y'],small=p.get('small',False)))
# ---- lotus on top
petals=[(0,29,7.0),(-20,34,9.6),(20,34,9.6),(-56,32,9.4),(56,32,9.4),(-97,30,7.4),(97,30,7.4)]
def halfw(t,W):
    if t<=0 or t>=1: return 0
    return W*(math.sin(math.pi*t)**0.7)*(1.05-0.35*t)
for ang,Ln,W in petals:
    a=math.radians(ang); ax,ay=math.sin(a),math.cos(a)
    for r,c,x,y in cells():
        dx,dy=x-BX,BY-y; u=dx*ax+dy*ay; v=dx*ay-dy*ax
        t=u/Ln; hw=halfw(t,W)
        if hw<=0 or abs(v)>hw: continue
        e=hw-abs(v)
        if e<0.75: put(0,r,c,random.choice('#%@*#%'))
        elif e<1.6: put(0,r,c,random.choice('*+=#'))
        elif abs(v)<0.45: put(1,r,c,'|' if t<0.85 else ':')
        else:
            vv=abs(v)/hw
            if abs((vv*4)%1-0.5)<0.12 and t<0.9: put(1,r,c,random.choice(':;'))
            else: put(1,r,c,random.choice('==++-:') if vv>0.55 else random.choice('+-::..'))
SX,SY,SRX,SRY=BX,BY-3.0,7.6,3.0
for r,c,x,y in cells():
    d=math.hypot((x-SX)/SRX,(y-SY)/SRY)
    if d<1:
        if d>0.8: put(2,r,c,random.choice('oO0o*'))
        elif d>0.45: put(2,r,c,random.choice('.:o*'))
        else: put(2,r,c,random.choice('oO0*'))
# ---- soft blue contour ripples behind (layer 3), like the inspo
import random as _r
_r.seed(21)
def contour(cx,cy,rx,ry,keep=0.62,chars='~~~-.',a0=0,a1=2*math.pi,wob=0.0):
    n=int((rx+ry)*6); seg_on=True; run=0
    for i in range(n):
        t=a0+(a1-a0)*i/n
        if run<=0: seg_on=_r.random()<keep; run=_r.randint(3,9)
        run-=1
        if not seg_on: continue
        rr=1+wob*math.sin(t*5+cx)
        x=cx+math.cos(t)*rx*rr; y=cy+math.sin(t)*ry*rr
        c=int(x/CW); r=int(y)
        if 0<=r<ROWS and 0<=c<COLS and not filled(r,c): L[3][r][c]=_r.choice(chars)
# ripples around the lotus base on the water
for k,(rx,ry) in enumerate([(36,9),(43,12),(50,15.5),(57,19)]):
    contour(45,46+k*0.8,rx,ry,keep=0.6-k*0.07)
# soft cloud outlines in the sky
for (cx,cy,rx,ry) in [(12,10,9,4.5),(79,9,10,5),(20,24,6,2.6),(72,25,7,3)]:
    contour(cx,cy,rx,ry,keep=0.7,chars='..:-~+',wob=0.12)
    contour(cx,cy,rx*0.6,ry*0.55,keep=0.5,chars='..-',wob=0.1)
# a few loose streaks
for (x0,y0,ln) in [(4,36,10),(76,35,11),(10,70,8),(70,79,9),(40,83,12)]:
    for i in range(int(ln/CW)):
        c=int(x0/CW)+i; r=int(y0)
        if 0<=c<COLS and 0<=r<ROWS and not filled(r,c) and _r.random()<0.7: L[3][r][c]=_r.choice('~~-.')
def lay(k):
    lines=[''.join(L[k][r]).rstrip() for r in range(ROWS)]
    f=next((i for i,l in enumerate(lines) if l.strip()),0)
    return dict(top=f,text='\n'.join(lines[f:]).rstrip())
out={'rows':ROWS,'cols':COLS,'layers':[lay(k) for k in range(6)],
     'labels':[dict(l,px=l['x']/(COLS*CW)*100,py=l['y']/(ROWS*CH)*100) for l in labels]}
import sys
json.dump(out,open(sys.argv[1] if len(sys.argv)>1 else 'lotus.json','w'))
raise SystemExit(0)
for r in range(ROWS):
    row=''
    for c in range(COLS):
        ch=' '
        for k in range(6):
            if L[k][r][c]!=' ': ch=L[k][r][c]
        row+=ch
    print(row.rstrip())
