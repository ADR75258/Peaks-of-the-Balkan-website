import json,sys,math,os
sys.path.insert(0,'pylib')
import numpy as np
from PIL import Image
exec(open('route.py').read().split("if __name__")[0])
import networkx as nx, urllib.request
Z=13; C='tiles'; os.makedirs(C,exist_ok=True)
T={}
def tile(x,y):
    if (x,y) in T: return T[(x,y)]
    p=f'{C}/{x}_{y}.png'
    if not os.path.exists(p): open(p,'wb').write(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png',timeout=30).read())
    a=np.asarray(Image.open(p).convert('RGB'),dtype=float); T[(x,y)]=a[...,0]*256+a[...,1]+a[...,2]/256-32768; return T[(x,y)]
def ele(lat,lon):
    n=256*2**Z; X=(lon+180)/360*n; Y=(1-math.log(math.tan(math.radians(lat))+1/math.cos(math.radians(lat)))/math.pi)/2*n
    x0,y0=int(X),int(Y); fx,fy=X-x0,Y-y0; v=0
    for dx,dy,w in [(0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)]:
        xx,yy=x0+dx,y0+dy; v+=w*tile(xx//256,yy//256)[yy%256,xx%256]
    return round(v)
def densify(p,step=40):
    out=[p[0]]
    for a,b in zip(p,p[1:]):
        L=d((a[1],a[0]),(b[1],b[0])); k=max(1,int(L//step))
        for i in range(1,k+1): out.append([a[0]+(b[0]-a[0])*i/k,a[1]+(b[1]-a[1])*i/k])
    return out
def stat(p):
    L=sum(d((a[1],a[0]),(b[1],b[0])) for a,b in zip(p,p[1:]))
    e=[q[2] for q in p]; 
    # smooth
    e=np.convolve(np.pad(e,2,mode='edge'),np.ones(5)/5,'valid')
    up=sum(max(0,b-a) for a,b in zip(e,e[1:])); dn=sum(max(0,a-b) for a,b in zip(e,e[1:]))
    return round(L/1000,1),round(up),round(dn),max(q[2] for q in p)
def withele(r): return [[round(a,5),round(b,5),ele(a,b)] for a,b in r]
