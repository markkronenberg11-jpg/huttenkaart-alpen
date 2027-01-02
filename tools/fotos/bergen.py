# Grote bergfoto's voor bovenaan het Tochtoverzicht in de schets: schets/bergen/<id>.webp en schets/bergen.json.
# De keuze staat in bergen-keuze.json: {topId: {t: [tochten waar deze foto bij hoort], y: hoogte van de uitsnede in %, k: 1 = zonder tochten}}.
# De foto zelf is die uit peakpics.json. python3 tools/fotos/bergen.py [map met al opgehaalde <id>.jpg]   Hervatbaar.
import json,os,sys,time,io,urllib.request,urllib.parse,urllib.error
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__));R=H+'/../../';UIT=R+'schets/bergen/';CACHE=sys.argv[1] if len(sys.argv)>1 else '/tmp/w/bergen'
K=json.load(open(H+'/bergen-keuze.json'));P=json.load(open(R+'peakpics.json'));T={p['i']:p for p in json.load(open(R+'peaks.json'))}
os.makedirs(UIT,exist_ok=True);os.makedirs(CACHE,exist_ok=True)
def haal(f):
    u='https://commons.wikimedia.org/wiki/Special:FilePath/'+urllib.parse.quote(f)+'?width=1920'
    for k in range(8):
        try:return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'hut-map-builder/0.1 (personal project)'}),timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code not in(429,503):raise
            time.sleep(max(5*(k+1),int(e.headers.get('retry-after') or 0)+2))
    raise SystemExit('Wikimedia blijft afremmen; probeer het later nog eens')
L=[]
for i,k in K.items():
    w=UIT+i+'.webp'
    if not os.path.exists(w):
        j=f'{CACHE}/{i}.jpg'
        if not os.path.exists(j):open(j,'wb').write(haal(P[i][1]));time.sleep(1.5)
        im=Image.open(j).convert('RGB');b,h=im.size
        if h>b*.75:im=im.crop((0,(o:=int((h-b*.75)*k.get('y',20)/100)),b,o+int(b*.75))) # staande foto: het stuk met de berg
        im.thumbnail((1920,1440),Image.LANCZOS);im.save(w,quality=64,method=4)
    p=T[i];L.append({'i':i,'n':p['n'].split(' - ')[0].split(' / ')[0],'e':p['e'],'la':round(p['la'],4),'lo':round(p['lo'],4),'a':P[i][0],'f':P[i][1],**{x:k[x] for x in('t','y','k') if x in k}})
for f in os.listdir(UIT):
    if f[:-5] not in K:os.remove(UIT+f)
json.dump(L,open(R+'schets/bergen.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(L),"foto's,",sum(os.path.getsize(UIT+f) for f in os.listdir(UIT))>>20,'MB')
