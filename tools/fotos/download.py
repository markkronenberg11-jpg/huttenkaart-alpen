# Download de miniaturen (500 px) en bewaar ze als webp in img/. Hervatbaar.
# Eén tegelijk met ruim 1 seconde ertussen: sneller geeft HTTP 429. Alleen standaardmaten.
import sys,json,os,io,re,time,urllib.request,urllib.error
from PIL import Image,ImageCms
sys.path.insert(0,'/home/user/huttenkaart-alpen/tools/fotos')
from kies import kies
UA={'User-Agent':'hut-map-builder/0.1 (personal project)'}
MAX=int(sys.argv[1]) if len(sys.argv)>1 else 10**9
D='/tmp/w/foto/webp/'; os.makedirs(D,exist_ok=True)
SRGB=ImageCms.createProfile('sRGB')
laatst=[0]
def rem():
    time.sleep(max(0,laatst[0]+1.1-time.time())); laatst[0]=time.time()
def mini(u):
    # kleine foto's (tot 500 px): geen origineel vragen (geeft 429 met Retry-After 600), maar de standaardmaat 330 px
    if '/thumb/' in u: return u
    m=re.match(r'https://[^/]+/wikipedia/commons/(./../)(.+)$',u)
    return 'https://thumb.wikimedia.org/wikipedia/commons/thumb/%s%s/330px-%s'%(m[1],m[2],m[2])
def een(a):
    hid,x=a; p=D+hid+'.webp'
    for k in range(12):
        rem()
        try: b=urllib.request.urlopen(urllib.request.Request(mini(x['th']),headers=UA),timeout=60).read(); break
        except urllib.error.HTTPError as e:
            if e.code in(429,503): print(e.code,e.headers.get('retry-after'),flush=True); time.sleep(int(e.headers.get('retry-after') or 10)+1); continue
            print('fout',hid,e.code,x['th'],flush=True); return 0
        except Exception as e: time.sleep(3)
    else: print('opgegeven',hid,flush=True); return 0
    try:
        im=Image.open(io.BytesIO(b)); icc=im.info.get('icc_profile')
        if icc and im.mode=='RGB':
            try: im=ImageCms.profileToProfile(im,ImageCms.ImageCmsProfile(io.BytesIO(icc)),SRGB)
            except Exception: pass
        im=im.convert('RGB'); im.thumbnail((500,500)); im.save(p+'~','WEBP',quality=50,method=6); os.replace(p+'~',p); return 1
    except Exception as e: print('beeldfout',hid,e,flush=True); return 0
# hutten eerst, daarna toppen
w=[(i,x) for i,x in sorted(kies().items(),key=lambda a:a[0][0]=='p') if not os.path.exists(D+i+'.webp')][:MAX]
print('te doen',len(w),flush=True); n=0; t=time.time()
for k,a in enumerate(w):
    n+=een(a)
    if k%100==99: print(k+1,n,round(time.time()-t),flush=True)
print('KLAAR',n)
