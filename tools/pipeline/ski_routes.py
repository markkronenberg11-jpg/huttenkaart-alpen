# Koppelt de skitourroutes van swisstopo (met de SAC) aan toppen zonder pad tot de top. Alleen regels met bron ©swisstopo.
# Bron: https://data.geo.admin.ch/ch.swisstopo-karto.skitouren/skitouren/skitouren_2056.gpkg.zip (gratis, bronvermelding "©swisstopo" verplicht)
# python3 tools/pipeline/ski_routes.py <map met mx_*.npz> <missing.json> <uit.json> <missing_routes.json> <ski_routes_2056.gpkg>
# Schrijft ook <uit.json>.lijnen: alle skilijnen per top, van begin tot top. missing_route.py zoekt daarmee waar een pad overgaat in de skilijn.
import json,sys,math,sqlite3,collections
import numpy as np
from missing_route import ele,gletsjers,tijd,HU as H # leest zelf de eerste drie argumenten
from shapely import wkb,force_2d,STRtree
from shapely.geometry import LineString,Point
from shapely.ops import linemerge,substring
TOP,HUT=120,250 # m: zo dicht moet de lijn langs de top en langs de hut komen
def lv(la,lo): # WGS84 -> LV95, benaderingsformule van swisstopo (ca. 1 m)
    p=(la*3600-169028.66)/1e4;l=(lo*3600-26782.5)/1e4
    return 2600072.37+211455.93*l-10938.51*l*p-.36*l*p*p-44.54*l**3,1200147.07+308807.95*p+3745.25*l*l+76.63*p*p-194.56*l*l*p+119.79*p**3
def wgs(E,N):
    y=(E-2600000)/1e6;x=(N-1200000)/1e6
    lo=2.6779094+4.728982*y+.791484*y*x+.1306*y*x*x-.0436*y**3
    la=16.9023892+3.238272*x-.270978*y*y-.002528*x*x-.0447*y*y*x-.0140*x**3
    return la*100/36,lo*100/36
S=[];skip=0
for b,sid,tid,at,dif in sqlite3.connect(sys.argv[5]).execute("select geom,sacid,sactid,ascent_time,difficulty_de from ski_routes_2056 where source_txt='©swisstopo'"):
    g=force_2d(wkb.loads(b[8+[0,32,48,48,64][(b[3]>>1)&7]:])) if b else None
    if g is not None and g.geom_type!='LineString':g=linemerge(g) if len(g.geoms)>1 else g.geoms[0]
    if g is None or g.geom_type!='LineString' or not g.length:skip+=1;continue
    S.append((g,sid,tid,at,dif))
T=STRtree([s[0] for s in S])
P={p['i']:p for p in json.load(open(sys.argv[2]))};ok={r['b'] for r in json.load(open(sys.argv[4])) if not r['x']}
hp=[Point(lv(h['la'],h['lo'])) for h in H];HT=STRtree(hp)
hoogte=lambda q:float(ele(*wgs(q.x,q.y)[::-1]))
N=4096;ty=lambda la:(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*N;GL={}
def gletsjer(c):
    tl=LineString([((lo+180)/360*N,ty(la)) for la,lo in c]);b=(min(q[1] for q in c),min(q[0] for q in c),max(q[1] for q in c),max(q[0] for q in c))
    gt,gl,*_=gletsjers(b);return int(any(gl[i].intersects(tl) for i in gt.query(tl)))
gebouw=lambda k:(H[k].get('k')=='b',H[k]['n'].lower() in('winterraum','winterhütte'))
out=[];LIJN={}
for p in P.values():
    if p['i'] in ok:continue # er ligt al een pad tot de top
    q=Point(lv(p['la'],p['lo']));R=[]
    for i in T.query(q.buffer(TOP)):
        g,sid,tid,at,dif=S[i]
        if g.distance(q)>TOP:continue
        dt=g.project(q);A,Z=Point(g.coords[0]),Point(g.coords[-1])
        # begin van de tocht: het andere uiteinde dan de top; ligt de top onderweg, dan het laagste uiteinde
        if dt>g.length-150:st=0
        elif dt<150:st=g.length
        else:st=0 if hoogte(A)<hoogte(Z) else g.length
        l=substring(g,st,dt);t=np.arange(0,l.length,20);xy=[wgs(*l.interpolate(v).coords[0]) for v in t]+[wgs(*l.coords[-1])]
        if l.length>=150:LIJN.setdefault(p['i'],[]).append(dict(k=dif or '?',u=f'{tid}/{sid}',g=[[round(a,6),round(b,6)] for a,b in xy],r=[round(l.length-v) for v in t]+[0]))
        k=None;kan=[(abs(dt-g.project(hp[k_])),k_) for k_ in HT.query(g.buffer(HUT)) if hp[k_].distance(g)<=HUT and (g.project(hp[k_])<dt)==(st==0) and (H[k_]['e'] or 0)<p['e']]
        kan=[x for x in kan if x[0]>=300 and abs(hoogte(g.interpolate(g.project(hp[x[1]])))-hoogte(hp[x[1]]))<80] # niet onder of boven een wand
        if kan: # laatste hut voor de top; van gebouwen bij elkaar liever de hut dan de winterruimte
            d0=min(kan)[0];k=min((x for x in kan if x[0]<d0+300),key=lambda x:(gebouw(x[1]),x[0]))[1]
        van=g.project(hp[k]) if k is not None else st
        if abs(dt-van)<300:continue
        c=list(substring(g,van,dt).coords);L=LineString(c).length;c=LineString(c).simplify(8).coords;c=[wgs(*x) for x in c]
        l=substring(g,van,dt);sm=np.linspace(0,L,max(2,min(150,int(L/60))));w=[wgs(l.interpolate(t).x,l.interpolate(t).y) for t in sm]
        se=np.array(ele([x[1] for x in w],[x[0] for x in w]))
        if len(se)>5:se=np.convolve(np.r_[se[0],se[0],se,se[-1],se[-1]],np.ones(5)/5,'valid')
        if abs(se[-1]-p['e'])<250:se[-1]=max(se[-1],p['e'])
        de=np.diff(se);up=float(de[de>0].sum());dn=float(-de[de<0].sum());km=L/1000
        full=at and abs(van-st)<300 and min(dt,g.length-dt)<150 # tijd van de SAC geldt alleen voor de hele tocht
        R.append(dict(a=H[k]['i'] if k is not None else '',b=p['i'],km=round(km,2),up=round(up),dn=round(dn),tab=round(at/60 if full else tijd(km,up,dn),2),tba=round(tijd(km,dn,up),2),T=0,unk=1,gl=gletsjer(c),vf=0,x=0,
          k=dif or '?',u=f'{tid}/{sid}',g=c,p=[[round(float(a)/1000,2),int(b)] for a,b in zip(sm,se)]))
    R.sort(key=lambda r:(r['tab'],r['km']));hut=[r for r in R if r['a']];nm=set();o=[]
    for r in hut:
        n=next(h['n'] for h in H if h['i']==r['a'])
        if n not in nm:nm.add(n);o.append(r)
    out+=o[:3] if o else R[:1] # zonder hut alleen de kortste, vanaf het beginpunt
json.dump(out,open(sys.argv[3],'w'));json.dump(LIJN,open(sys.argv[3]+'.lijnen','w'))
print(len(S),'lijnen, overgeslagen',skip,'|',len(out),'skitochten naar',len({r['b'] for r in out}),'toppen, waarvan vanaf een hut',len({r['b'] for r in out if r['a']}))
