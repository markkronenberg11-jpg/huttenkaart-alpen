import numpy as np, os, io, json, base64
from PIL import Image
from scipy.ndimage import median_filter, zoom as nz
A=np.load('/tmp/w/dem/dem12.npy'); z0,x0,y0=map(int,open('/tmp/w/dem/dem12.txt').read().split())
A=median_filter(np.clip(A,0,4200),3)
px_=x0%16; py_=y0%16; x0-=px_; y0-=py_
h_,w_=A.shape; H2=-(-(h_//256+py_)//16)*16*256; W2=-(-(w_//256+px_)//16)*16*256
A=np.pad(A,((py_*256,H2-h_-py_*256),(px_*256,W2-w_-px_*256)))
import pickle, math
from shapely.geometry import box
from shapely.prepared import prep
from shapely.geometry import Polygon
from shapely.ops import unary_union
_b=pickle.load(open('/tmp/w/data/ext_alps.pkl','rb'))['bounds']
PM=prep(unary_union([Polygon(r).buffer(0) for rings in _b.values() for r in rings]).buffer(0.06))
def tb(z,x,y):
    n=2**z; return box(x/n*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*(y+1)/n)))),(x+1)/n*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*y/n)))))
out={}; tot={}
cur=A; cz=12; cx,cy=x0,y0
while cz>=8:
    if cz in (12,11,10,9,8):
        h,w=cur.shape
        for j in range(h//256):
            for i in range(w//256):
                if not PM.intersects(tb(cz,cx+i,cy+j)): continue
                t=np.round(cur[j*256:(j+1)*256,i*256:(i+1)*256]).astype(np.int32)+32768
                rgb=np.dstack([(t>>8)&255,t&255,np.zeros_like(t)]).astype(np.uint8)
                b=io.BytesIO(); Image.fromarray(rgb).save(b,'PNG',optimize=False,compress_level=9)
                out[f'{cz}/{cx+i}/{cy+j}']=b.getvalue(); tot[cz]=tot.get(cz,0)+len(b.getvalue())
    # downsample by 2
    h,w=cur.shape; cur=cur[:h//2*2,:w//2*2].reshape(h//2,2,w//2,2).mean(axis=(1,3)); cz-=1; cx//=2; cy//=2
    # alignment: x0,y0 even at each level? 
print({k:v//1024 for k,v in tot.items()}, len(out))
import pickle; pickle.dump(out,open('/tmp/w/data/demtiles_alps.pkl','wb'))
