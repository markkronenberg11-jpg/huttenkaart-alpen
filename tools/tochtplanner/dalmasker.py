# Kaart van "niet in de bergen" voor de willekeurige tochten: dorpen, weiden en akkers, en de vlakke dalbodem.
# python3 tools/tochtplanner/dalmasker.py    (na dal.js: gebruikt de tegels in /tmp/w/tegels en de plaatsen uit ov_extract.py)
# -> /tmp/w/tocht/masker.bin: één byte per vakje van ongeveer 50 m (64 x 64 per z13-tegel, vanaf tegel X0,Y0, NX tegels breed)
#    bit 1 = dorp, 2 = weide, akker of wijngaard onder 1700 m, 4 = dalbodem onder 1500 m, of tot 2000 m bij een dorp (hooguit 80 m boven het laagste punt binnen 1,5 km)
import glob,json,math,os,pickle
from multiprocessing import Pool
import numpy as np,mapbox_vector_tile as mvt
from PIL import Image,ImageDraw
from scipy.ndimage import minimum_filter
T='/tmp/w/tegels/';S=64
fs=[tuple(map(int,os.path.basename(f).split('_')[1:])) for f in glob.glob(T+'b13_*') if os.path.getsize(f)]
X0,Y0=min(x for x,_ in fs),min(y for _,y in fs);NX,NY=max(x for x,_ in fs)-X0+1,max(y for _,y in fs)-Y0+1
DORP={'residential','commercial','retail','industrial','school','hospital'};WEI={'meadow','farmland','orchard','vineyard','grass','allotments','golf_course','park','farm'}
def teken(q):
    x,y=q;t=mvt.decode(open(f'{T}b13_{x}_{y}','rb').read(),default_options={'y_coord_down':True});a=Image.new('L',(S,S));b=Image.new('L',(S,S))
    for im,l,ok in((a,'landuse',lambda p:p.get('class') in DORP),(b,'landcover',lambda p:p.get('subclass') in WEI)):
        L=t.get(l)
        if not L:continue
        k=S/L['extent'];d=ImageDraw.Draw(im)
        for f in L['features']:
            g=f['geometry']
            if not ok(f['properties']) or g['type'] not in('Polygon','MultiPolygon'):continue
            for pol in([g['coordinates']] if g['type']=='Polygon' else g['coordinates']):
                for i,r in enumerate(pol):
                    if len(r)>2:d.polygon([(u*k,v*k) for u,v in r],fill=0 if i else 1)
    return x,y,np.asarray(a)|np.asarray(b)*2
def hoogte(f):
    _,x,y=os.path.basename(f).split('_');p=np.asarray(Image.open(f).convert('RGB')).astype(np.float32);return int(x),int(y),(p[...,0]*256+p[...,1]+p[...,2]/256-32768)[::2,::2]
if __name__=='__main__':
    M=np.zeros((NY*S,NX*S),np.uint8);H=np.full((NY*S,NX*S),9999,np.float32)
    with Pool(4) as P:
        for x,y,a in P.imap_unordered(teken,fs,50):M[(y-Y0)*S:(y-Y0+1)*S,(x-X0)*S:(x-X0+1)*S]=a
        for x,y,h in P.imap_unordered(hoogte,[f for f in glob.glob(T+'d11_*') if os.path.getsize(f)],8):
            r,c=(y*4-Y0)*S,(x*4-X0)*S;a,b=max(0,r),max(0,c);e,f=min(NY*S,r+256),min(NX*S,c+256)
            if a<e and b<f:H[a:e,b:f]=h[a-r:e-r,b-c:f-c]
    V=minimum_filter(H,size=61);M[(H>=1700)&(M>=2)]&=1;vloer=H-V<80;M[(H<1500)&vloer]|=4
    # ook een cirkel rond de naam van een dorp of gehucht, want niet elk dorp is als bebouwd ingetekend
    R={'city':600,'town':500,'village':350,'suburb':350,'hamlet':200};n=0
    for f in glob.glob('/tmp/w/data/ov_*.pkl'):
        for _,la,lo,s in pickle.load(open(f,'rb'))['plaats']:
            r=math.radians(la);c=int(((lo+180)/360*8192-X0)*S);q=int(((1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*8192-Y0)*S);k=max(1,round(R[s]/(4891.97*math.cos(r)/S)))
            if k<c<NX*S-k and k<q<NY*S-k:
                yy,xx=np.ogrid[-k:k+1,-k:k+1];M[q-k:q+k+1,c-k:c+k+1][(xx*xx+yy*yy)<=k*k]|=1;n+=1
    # hoge dalen (1500 tot 2000 m) tellen alleen mee waar mensen wonen, zoals bij Vent of Livigno: binnen 1,5 km van een dorp of gehucht.
    # Een leeg gletsjerdal, zoals achter La Bérarde, is gewoon hooggebergte.
    from scipy.ndimage import maximum_filter
    M[(H>=1500)&(H<2000)&vloer&(maximum_filter(M&1,size=61)>0)]|=4
    M.tofile('/tmp/w/tocht/masker.bin');json.dump(dict(X0=X0,Y0=Y0,NX=NX,NY=NY,S=S),open('/tmp/w/tocht/masker.json','w'));print(M.shape,n,'plaatsen; dorp %.1f%%, weide %.1f%%, dalbodem %.1f%%'%tuple(100*np.mean(M&b>0) for b in(1,2,4)))
