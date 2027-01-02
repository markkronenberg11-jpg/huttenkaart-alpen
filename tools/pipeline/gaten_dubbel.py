"""Haalt stukken weg die al (bijna) hetzelfde op de kaart staan of dubbel in twee deelstaten zitten.
python3 -I gaten_dubbel.py <map van de site> <uit.json> <gat.json>..."""
import json,math,os,sys
import mapbox_vector_tile as mvt,shapely
from shapely.geometry import LineString,shape
SX,SY=math.cos(math.radians(47.2))*111320,110540;n=2**13;C={}
def px(lo,la): return (lo+180)/360*n,(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n
def ll(x,y): return (x/n*360-180)*SX,math.degrees(math.atan(math.sinh(math.pi*(1-2*y/n))))*SY
def paden(x,y):
    if (x,y) not in C:
        f=f'{sys.argv[1]}/o/13/{x}/{y}.pbf'
        d=mvt.decode(open(f,'rb').read(),default_options={'y_coord_down':True}) if os.path.exists(f) else {}
        o=[]
        for g in d.get('path',{}).get('features',[]):
            q=shape(g['geometry'])
            for c in getattr(q,'geoms',[q]): o.append(LineString([ll(x+a/4096,y+b/4096) for a,b in c.coords]))
        C[x,y]=o
    return C[x,y]
uit=[];al=dub=0
for f in sys.argv[3:]:
    for u in json.load(open(f)):
        g=LineString([(a*SX,b*SY) for a,b in u['g']])
        t={tuple(map(int,px(*p))) for p in u['g']};r=12 if u['m']>60 else 3
        bij=[q for k in t for q in paden(*k) if q.distance(g)<r]
        if bij and g.intersection(shapely.unary_union(bij).buffer(r)).length>.5*g.length: al+=1;continue
        if any(g.distance(h)<r and g.intersection(h.buffer(r)).length>.5*g.length for h,_ in uit): dub+=1;continue
        uit.append((g,u))
json.dump([u for _,u in uit],open(sys.argv[2],'w'))
print('over',len(uit),'km',round(sum(g.length for g,_ in uit)/1000,1),'stond al op de kaart',al,'dubbel',dub)
