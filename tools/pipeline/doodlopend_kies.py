"""Stap 2: welke stukken verdwijnen van de kaart.  python3 -I doodlopend_kies.py <map met pkl's> <map van de site> <uit.pkl>
Weg gaat: een pad tot en met T3 dat volgens OSM niet of nauwelijks te zien is (trail_visibility horrible/no) en dat in het niets eindigt.
Blijft: eindigt bij een top of pas (300 m), gebouw, water, bron of uitzichtpunt (60 m), andere weg (30 m) of gletsjer (100 m).
Weg gaan ook losse stukjes pad tot 300 m die nergens op aansluiten, met dezelfde uitzonderingen.
Loopt daardoor een aansluitend pad nergens meer heen, dan gaat dat weg tot de laatste splitsing (behalve binnen 60 m van een top)."""
import collections,glob,math,os,pickle,sys
import numpy as np,mapbox_vector_tile as mvt
from scipy.spatial import cKDTree
from shapely.geometry import Point,shape
SX,SY=math.cos(math.radians(46.8))*111320,110540
PAD={'path','footway','steps','bridleway'};SLECHT={'horrible','no'}
T4={'alpine_hiking','demanding_alpine_hiking','difficult_alpine_hiking'}
W={};kern=set();EI=set();P=[];G=[]
for f in sorted(glob.glob(sys.argv[1]+'/*.pkl')):
    d=pickle.load(open(f,'rb'))
    for i,w in d['wegen'].items():
        if i not in W or len(w[4])>len(W[i][4]): W[i]=w
    kern|=d['kern'];EI|={tuple(sorted(e)) for e in d['eiland']};P.append(d['punten']);G.append(d['weg'])
P=np.concatenate(P);G=np.unique(np.concatenate(G),axis=0)
PT=cKDTree(P[:,:2]*[SX,SY]);TT=cKDTree(P[P[:,2]==1][:,:2]*[SX,SY]);GT=cKDTree(G[:,:2]*[SX,SY])
bij=collections.defaultdict(set)
for i,w in W.items():
    for r in w[4][:,0].tolist(): bij[r].add(i)
ring1=set(kern)
for i in kern:
    for r in W[i][4][:,0].tolist(): ring1|=bij[r]
rest={i:[0,len(w[4])-1] for i,w in W.items()}   # wat er van elke weg overblijft (eerste en laatste punt)
def graad(r):
    n=0
    for i in bij[r]:
        if i not in rest: continue
        a,b=rest[i]
        for k in np.flatnonzero(W[i][4][:,0]==r): n+=int(a<k<=b)+int(a<=k<b)
    return n
_pd={}
def loopt_door(r,lo,la):                               # net over de grens van de extracten: de kaart zelf kent daar nog een pad
    n=2**13;X=(lo+180)/360*n;Y=(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n;t=(int(X),int(Y))
    if t not in _pd:
        p=f'{sys.argv[2]}/o/13/{t[0]}/{t[1]}.pbf'
        d=mvt.decode(open(p,'rb').read(),default_options={'y_coord_down':True}) if os.path.exists(p) else {}
        _pd[t]=[shape(g['geometry']) for g in d.get('path',{}).get('features',[])]
    q=Point((X-t[0])*4096,(Y-t[1])*4096)
    return sum(g.distance(q)<2 for g in _pd[t])>len(bij[r])
_gl={}
def gletsjer(lo,la):
    n=2**13
    for dx in(-.0013,0,.0013):
        for dy in(-.0009,0,.0009):
            x=int((lo+dx+180)/360*n);y=int((1-math.asinh(math.tan(math.radians(la+dy)))/math.pi)/2*n)
            if(x,y) not in _gl:
                p=f'{sys.argv[2]}/o/13/{x}/{y}.pbf'
                d=mvt.decode(open(p,'rb').read(),default_options={'y_coord_down':True}) if os.path.exists(p) else {}
                _gl[x,y]=[shape(g['geometry']).buffer(0) for g in d.get('glacier',{}).get('features',[])]
            q=Point(((lo+180)/360*n-x)*4096,((1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n-y)*4096)
            if any(g.distance(q)<100/(4891.97*math.cos(math.radians(la)))*4096 for g in _gl[x,y]): return True
    return False
def doel(i,p,mee=()):
    lo,la=p[1]/1e7,p[2]/1e7;q=(lo*SX,la*SY)
    if PT.query(q)[0]<60 or TT.query(q)[0]<(300 if i in kern else 60): return True
    eigen={i,*mee}|bij[p[0]]
    for r in(W[i][4][rest[i][0]][0],W[i][4][rest[i][1]][0]): eigen|=bij[r]
    if any(int(G[j,2]) not in eigen and not(int(G[j,2]) in W and int(G[j,2]) not in rest) for j in GT.query_ball_point(q,30)): return True
    if loopt_door(p[0].item(),lo,la): tel['over de grens']+=1;return True
    return gletsjer(lo,la)
wacht=[i for i in kern if W[i][0] in PAD and W[i][1] not in T4];vrij=set()
tel=collections.Counter()
while wacht:
    i=wacht.pop()
    if i not in rest or W[i][0] not in PAD or W[i][1] in T4 or i not in ring1: continue
    c=W[i][4];a,b=rest[i]
    for kant in(0,1):
        k=(a,b)[kant];r=int(c[k][0])
        if graad(r)!=1: continue
        if i not in kern and r not in vrij: continue   # een gewoon pad dat altijd al doodliep blijft staan
        if doel(i,c[k]): tel['doel']+=1;continue
        s=1 if kant==0 else -1;j=k
        while True:                                    # terug tot de volgende splitsing
            j+=s
            if j==(b if kant==0 else a) or graad(int(c[j][0]))>2: break
        tel['slecht' if i in kern else 'aansluitend']+=1
        e=int(c[j][0])
        if j==(b if kant==0 else a): del rest[i]
        else: rest[i]=[j,b] if kant==0 else [a,j]
        vrij.add(e);wacht+=[q for q in bij[e] if q in rest]
        break
for e in EI:                                           # losse stukjes pad die nergens op aansluiten en nergens heen gaan
    if any(i not in rest or W[i][1] in T4 for i in e) or any(len(bij[r]-set(e)) for i in e for r in W[i][4][:,0].tolist()): continue
    if any(doel(i,W[i][4][k],e) for i in e for k in(0,-1)): tel['eiland blijft']+=1;continue
    for i in e: del rest[i]
    tel['eiland weg']+=1
U={i:(W[i][0],W[i][1],W[i][3],W[i][4][:,1:]/1e7,rest.get(i)) for i in W if rest.get(i)!=[0,len(W[i][4])-1]}
pickle.dump(U,open(sys.argv[3],'wb'))
km=lambda c:np.hypot(*(np.diff(c,axis=0)*[SX,SY]).T).sum()/1000
print('slecht zichtbaar',len(kern),dict(tel),'wegen gewijzigd',len(U),'helemaal weg',sum(u[4] is None for u in U.values()),'km',round(sum(km(u[3])-(km(u[3][u[4][0]:u[4][1]+1]) if u[4] else 0) for u in U.values()),1))
