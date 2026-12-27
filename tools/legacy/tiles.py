import numpy as np, pickle, math, os
from PIL import Image, ImageDraw, ImageFilter
A=np.load('/tmp/w/dem/dem12.npy'); z,x0,y0=map(int,open('/tmp/w/dem/dem12.txt').read().split())
A=np.clip(A,0,4200)
from scipy.ndimage import median_filter, gaussian_filter
A=median_filter(A,3)
Hh,Ww=A.shape
# hillshade
lat=47.2; res=40075016*math.cos(math.radians(lat))/(256*2**z)
gy,gx=np.gradient(gaussian_filter(A,0.8),res)
slope=np.arctan(np.hypot(gx,gy)*1.0); aspect=np.arctan2(-gx,gy)
az=math.radians(315); alt=math.radians(45)
hs=np.sin(alt)*np.cos(slope)+np.cos(alt)*np.sin(slope)*np.cos(az-aspect)
hs=np.clip(hs,0,1)
# tint
stops=[(0,(196,214,170)),(700,(214,222,178)),(1200,(226,221,186)),(1800,(222,208,180)),(2400,(214,203,190)),(3000,(232,230,228)),(4000,(250,250,250))]
e=A; col=np.zeros(A.shape+(3,),np.float32)
xs=[s[0] for s in stops]
for c in range(3): col[...,c]=np.interp(e,xs,[s[1][c] for s in stops])
shade=(0.45+0.75*hs)[...,None]
img=np.clip(col*shade,0,255).astype(np.uint8)
del col,shade,gx,gy,slope,aspect
im=Image.fromarray(img); del img
dr=ImageDraw.Draw(im,'RGBA')
d=pickle.load(open('/tmp/w/data/ext.pkl','rb'))
def px(lon,la):
    x=((lon+180)/360*2**z-x0)*256; r=math.radians(la)
    y=((1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*2**z-y0)*256; return (x,y)
for g in d['glac']:
    if len(g)>=3: dr.polygon([px(*p) for p in g],fill=(235,246,255,190),outline=(120,170,210,200))
for g in d['water']:
    if len(g)>=3: dr.polygon([px(*p) for p in g],fill=(150,190,225,255))
for g in d['rivers']: dr.line([px(*p) for p in g],fill=(130,175,215,255),width=3)
W={'motorway':5,'trunk':5,'primary':4,'secondary':3}
for r in d['roads']: dr.line([px(*p) for p in r['c']],fill=(255,255,255,200),width=W[r['k']]+2)
for r in d['roads']: dr.line([px(*p) for p in r['c']],fill=(235,170,90,230) if r['k'] in('motorway','trunk','primary') else (250,225,150,230),width=W[r['k']])
# hiking paths faint
for w in d['ways']:
    if w['hw'] in('path','footway','steps','via_ferrata') and w['sac']:
        dr.line([px(*p) for p in w['c']],fill=(90,70,60,110),width=2)
for ring in d['bound']:
    pts=[px(*p) for p in ring]; dr.line(pts+[pts[0]],fill=(150,60,110,170),width=5)
del dr
# z12 tiles? produce z11..z8 by downscale
os.makedirs('/tmp/w/site/t',exist_ok=True)
cnt=0
cur=im; cz=z
while cz>=8:
    if cz<12:
        w,h=cur.size; cur=cur.resize((w//2,h//2),Image.LANCZOS); cz-=1
        ox=x0>>(12-cz); oy=y0>>(12-cz)
        # alignment: x0,y0 even?
        offx=(x0/(2**(12-cz))-ox)*256; offy=(y0/(2**(12-cz))-oy)*256
        w,h=cur.size
        nx=math.ceil((w+offx)/256); ny=math.ceil((h+offy)/256)
        canvas=Image.new('RGB',(nx*256,ny*256),(225,225,215)); canvas.paste(cur,(int(round(offx)),int(round(offy))))
        if cz<=11:
            for i in range(nx):
                for j in range(ny):
                    t=canvas.crop((i*256,j*256,i*256+256,j*256+256))
                    os.makedirs(f'/tmp/w/site/t/{cz}',exist_ok=True)
                    t.save(f'/tmp/w/site/t/{cz}/{ox+i}_{oy+j}.jpg',quality=72); cnt+=1
        print(cz,nx,ny,ox,oy,offx,offy)
    else:
        cz=12
        cz_=12
        # just move to downscale loop
        cz=12
        w,h=cur.size; cur=cur.resize((w//2,h//2),Image.LANCZOS); cz=11
        ox=x0>>1; oy=y0>>1; offx=(x0/2-ox)*256; offy=(y0/2-oy)*256
        w,h=cur.size; nx=math.ceil((w+offx)/256); ny=math.ceil((h+offy)/256)
        canvas=Image.new('RGB',(nx*256,ny*256),(225,225,215)); canvas.paste(cur,(int(offx),int(offy)))
        for i in range(nx):
            for j in range(ny):
                os.makedirs('/tmp/w/site/t/11',exist_ok=True)
                canvas.crop((i*256,j*256,i*256+256,j*256+256)).save(f'/tmp/w/site/t/11/{ox+i}_{oy+j}.jpg',quality=72); cnt+=1
        print(11,nx,ny,ox,oy,offx,offy)
print('tiles',cnt)
