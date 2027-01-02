"""Stap 4: vectortegels o/ in één land.  python3 -I tegels.py <map van de site> <DE|SI> vakken | plaatsen
vakken: geeft de z8-vakken voor ov_tile.py. plaatsen: zet uit /tmp/w/ovt alleen tegels die het land raken in o/.
Verdwijnt in een bestaande tegel meer dan 3% van een laag, dan blijft de oude staan en wordt dat gemeld (er ontbreekt dan een buurextract)."""
import glob,math,os,pickle,shutil,sys
import mapbox_vector_tile as mvt
from shapely.geometry import box,shape
from shapely.ops import unary_union
from shapely.prepared import prep
sys.path.insert(0,'/tmp/w/scripts')
from alps_poly import ALPS
S=sys.argv[1]+'/';Z=prep(unary_union(list(pickle.load(open(f'/tmp/w/nl/{sys.argv[2]}/land.pkl','rb')).values())).intersection(ALPS))
def bb(z,x,y):
    n=2**z;f=lambda y:math.degrees(math.atan(math.sinh(math.pi*(1-2*y/n))));return box(x/n*360-180,f(y+1),(x+1)/n*360-180,f(y))
if sys.argv[3]=='vakken':
    print(' '.join(f'{x}_{y}' for x in range(133,141) for y in range(86,94) if Z.intersects(bb(8,x,y))));sys.exit()
def maat(f): return {k:(len(v['features']),sum(shape(g['geometry']).length for g in v['features'])) for k,v in mvt.decode(open(f,'rb').read()).items()}
n=v=g=0;oud=[]
for f in glob.glob('/tmp/w/ovt/*/*/*.pbf'):
    z,x,y=f[:-4].split('/')[-3:];b=bb(int(z),int(x),int(y))
    if not Z.intersects(b):continue
    d=f'{S}o/{z}/{x}/{y}.pbf'
    if os.path.exists(d):
        a,c=maat(d),maat(f);m=[k for k in a if c.get(k,(0,0))[1]<a[k][1]*.97-200]
        if m:oud.append((z,x,y,m,[(round(a[k][1]),round(c.get(k,(0,0))[1])) for k in m]));continue
        v+=1;g-=os.path.getsize(d)
    else:n+=1
    os.makedirs(os.path.dirname(d),exist_ok=True);shutil.copy(f,d);g+=os.path.getsize(d)
print('nieuw',n,'vervangen',v,'erbij',round(g/1e6,1),'MB; oud gebleven',len(oud));[print(' ',*o) for o in oud[:40]]
