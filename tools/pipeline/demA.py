import math, os, concurrent.futures as cf, urllib.request, numpy as np, sys
from PIL import Image
z=int(sys.argv[1]); W,E,S,N=5.1,16.5,43.5,48.35
def tx(lon): return (lon+180)/360*2**z
def ty(lat): r=math.radians(lat); return (1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*2**z
x0,x1=int(tx(W)),int(tx(E)); y0,y1=int(ty(N)),int(ty(S))
os.makedirs(f'/tmp/w/dem/{z}',exist_ok=True)
jobs=[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]
print(len(jobs),x0,x1,y0,y1)
def get(j):
    x,y=j; p=f'/tmp/w/dem/{z}/{x}_{y}.png'
    if not os.path.exists(p):
        urllib.request.urlretrieve(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',p)
with cf.ThreadPoolExecutor(8) as ex: list(ex.map(get,jobs))
H=(y1-y0+1)*256; Wd=(x1-x0+1)*256
A=np.zeros((H,Wd),np.int16)
for x,y in jobs:
    im=np.asarray(Image.open(f'/tmp/w/dem/{z}/{x}_{y}.png').convert('RGB')).astype(np.float32)
    A[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=np.clip(im[...,0]*256+im[...,1]+im[...,2]/256-32768,-100,4900)
np.save(f'/tmp/w/dem/demA{z}.npy',A); open(f'/tmp/w/dem/demA{z}.txt','w').write(f'{z} {x0} {y0}')
print(A.shape,A.min(),A.max())
