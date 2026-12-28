# Zet de gedownloade foto's in de site: img/<id>.webp, velden img/ic/iu in huts.json en peakpics.json voor toppen.
# Met argument "hutten" alleen de hutten.
import json,os,shutil,sys
sys.path.insert(0,'/home/user/huttenkaart-alpen/tools/fotos')
from kies import kies
R='/home/user/huttenkaart-alpen/';D='/tmp/w/foto/webp/'
o={i:x for i,x in kies().items() if os.path.exists(D+i+'.webp') and not (sys.argv[1:]==['hutten'] and i[0]=='p')}
def credit(x):
    a=x['a']; a=a if len(a)<=80 else a[:79].rstrip()+'…'
    return (a or 'Onbekende maker')+' · '+(x['l'][0].upper()+x['l'][1:])
H=json.load(open(R+'huts.json'));n=0
for h in H:
    if h.get('img')==1: continue
    for k in('img','ic','iu'): h.pop(k,None)
    x=o.get(h['i'])
    if x: h['img']=2;h['ic']=credit(x);h['iu']=x['pg'];n+=1
json.dump(H,open(R+'huts.json','w'),ensure_ascii=False,separators=(',',':'))
P={i:[credit(x),x['t'].replace(' ','_')] for i,x in sorted(o.items()) if i[0]=='p'}
if P: json.dump(P,open(R+'peakpics.json','w'),ensure_ascii=False,separators=(',',':'))
for f in os.listdir(R+'img'):
    if f.endswith('.webp') and f[:-5] not in o: os.remove(R+'img/'+f)
for i in o: shutil.copyfile(D+i+'.webp',R+'img/'+i+'.webp')
print('hutten',n,'toppen',len(P),'MB',sum(os.path.getsize(D+i+'.webp') for i in o)/1e6)
