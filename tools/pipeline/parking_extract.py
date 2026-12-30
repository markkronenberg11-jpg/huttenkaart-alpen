# Openbare parkeerplekken (amenity=parking) uit een OSM-extract, binnen de Alpen-polygoon. Eerste stap voor parking.json.
# python3 tools/pipeline/parking_extract.py <regio.osm.pbf> <uit.json>   (daarna build_parking.py)
import json,math,os,sys
import osmium
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from alps_poly import PALPS
from shapely.geometry import Point
NEE={'private','no','residents','permit','employees','delivery','members','staff','military','emergency','agricultural','forestry'}
SOORT={'street_side','lane','on_kerb','half_on_kerb','shoulder','garage_boxes','carports','sheds','depot'} # geen echte parkeerplaats
# access=customers is meestal een winkel of hotel; alleen grote terreinen bij een liftstation blijven staan (zie onderaan)
def goed(t):
    return t.get('amenity')=='parking' and t.get('access') not in NEE and t.get('motor_vehicle') not in NEE and t.get('motorcar') not in NEE and t.get('parking') not in SOORT
def rec(i,la,lo,t,opp):
    try:cap=int(t.get('capacity',''))
    except ValueError:cap=0
    fee=t.get('fee','');return dict(i=i,la=la,lo=lo,n=t.get('name',''),f=2 if fee=='no' else 1 if fee and fee!='unknown' else 0,c=cap,o=round(opp),k=int(t.get('access')=='customers'))
out=[];ways=[];need=set();rels=[]
lift=[]
F=osmium.filter.TagFilter(('amenity','parking'),('aerialway','station'))
for o in osmium.FileProcessor(sys.argv[1]).with_filter(F):
    t=o.tags
    if t.get('aerialway')=='station':
        if o.is_node():lift.append((o.location.lat,o.location.lon))
        continue
    if not goed(t):continue
    if o.is_node():out.append(rec(f'n{o.id}',o.location.lat,o.location.lon,t,0))
    elif o.is_way():
        r=[n.ref for n in o.nodes];ways.append((f'w{o.id}',r,dict(t)));need.update(r)
    elif o.is_relation():rels.append((f'r{o.id}',[m.ref for m in o.members if m.type=='w' and m.role in('outer','')],dict(t)))
if rels: # multipolygonen: de buitenste lijnen
    W={w for _,m,_ in rels for w in m};G={}
    for o in osmium.FileProcessor(sys.argv[1],osmium.osm.WAY).with_filter(osmium.filter.IdFilter(W)):G[o.id]=[n.ref for n in o.nodes]
    for i,m,t in rels:
        r=[n for w in m for n in G.get(w,[])]
        if r:ways.append((i,r,t));need.update(r)
P={}
for o in osmium.FileProcessor(sys.argv[1],osmium.osm.NODE).with_filter(osmium.filter.IdFilter(need)):P[o.id]=(o.location.lon,o.location.lat)
for i,r,t in ways:
    c=[P[n] for n in r if n in P]
    if not c:continue
    lo=sum(x for x,_ in c)/len(c);la=sum(y for _,y in c)/len(c);k=111320*math.cos(math.radians(la))
    opp=abs(sum((a[0]-lo)*k*(b[1]-la)*110540-(b[0]-lo)*k*(a[1]-la)*110540 for a,b in zip(c,c[1:]+c[:1])))/2
    out.append(rec(i,la,lo,t,opp))
def bij_lift(p):
    k=111320*math.cos(math.radians(p['la']));return any(math.hypot((la-p['la'])*110540,(lo-p['lo'])*k)<400 for la,lo in lift if abs(la-p['la'])<.004)
def klant(p): # mag dit klantenterrein op de kaart?
    if not p['k']:return True
    if (p['o']>=600 or p['c']>=30) and bij_lift(p):p['n']=(p['n'] or 'Parkeerplaats bij de lift')+' (voor bezoekers)';return True
    return False
out=[p for p in out if klant(p)]
out=[p for p in out if PALPS.contains(Point(p['lo'],p['la']))]
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False);print(sys.argv[1],len(out),flush=True)
