# Slovenië en Liechtenstein: geen extract bij openstreetmap.fr, dus dezelfde gegevens in stukken via Overpass. python3 overpass_si.py <map>
import sys,os,time,urllib.request,urllib.parse
D=sys.argv[1];os.makedirs(D,exist_ok=True);URL='https://overpass.private.coffee/api/interpreter'
HW='path|footway|steps|via_ferrata|bridleway|track|service|unclassified|residential|tertiary|living_street|pedestrian|secondary'
W,S,E,N,DX,DY=13.3,45.9,15.9,46.7,.325,.2
def haal(f,q):
    f=f'{D}/{f}.osm'
    if os.path.exists(f):return
    for p in range(12):
        try:
            r=urllib.request.Request(URL,urllib.parse.urlencode({'data':q}).encode(),{'User-Agent':'hut-map-builder/0.1 (personal project)'})
            b=urllib.request.urlopen(r,timeout=240).read()
            if b'</osm>' not in b[-20:] or b'<remark> runtime error' in b[-2000:]:raise ValueError(b[-400:])
            open(f,'wb').write(b);print(f,len(b)>>20,'MB',flush=True);return
        except Exception as e:print(f,'opnieuw',str(e)[:200],flush=True);time.sleep(5+5*p)
    sys.exit('mislukt: '+f)
def stuk(f,b):haal(f,f'[out:xml][timeout:200][bbox:{b}];(way[highway~"^({HW})$"];way[aerialway];node[aerialway=station];nwr[tourism~"^(alpine_hut|wilderness_hut)$"];nwr[natural=glacier];nwr[amenity=parking];node[natural~"^(peak|volcano)$"];);(._;>;);out meta;')
stuk('li','47.03,9.44,47.28,9.66')
for i in range(8):
    for j in range(4):
        b=f'{S+j*DY:.4f},{W+i*DX:.4f},{S+(j+1)*DY:.4f},{W+(i+1)*DX:.4f}'
        stuk(f'si_{i}_{j}',b)
for k,i in(('DE',51477),('SI',218657),('LI',1155955)):haal('grens_'+k,f'[out:xml][timeout:200];rel({i});way(r);(._;>;);out body;')
print('OVERPASS KLAAR')
