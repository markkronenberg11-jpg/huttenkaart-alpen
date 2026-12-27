import pickle, json, urllib.request, urllib.parse, time, os, re
UA={'User-Agent':'hut-map-builder/0.1 (personal project)'}
def get(url):
    for i in range(10):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60))
        except urllib.error.HTTPError as e:
            if e.code==429: time.sleep(10*(i+1)); continue
            raise
d=pickle.load(open('/tmp/w/data/routes_alps.pkl','rb')); huts=d['huts']
qids=sorted({h['t']['wikidata'] for h in huts if 'wikidata' in h['t']})
p18={}
for i in range(0,len(qids),50):
    j=get('https://www.wikidata.org/w/api.php?action=wbgetentities&props=claims&format=json&ids='+'|'.join(qids[i:i+50]))
    if not j: continue
    for q,e in j.get('entities',{}).items():
        c=e.get('claims',{}).get('P18')
        if c:
            try: p18[q]=c[0]['mainsnak']['datavalue']['value']
            except KeyError: pass
    time.sleep(3)
print('p18',len(p18))
files={}
for h in huts:
    t=h['t']; f=None
    if t.get('wikidata') in p18: f=p18[t['wikidata']]
    elif t.get('wikimedia_commons','').startswith('File:'): f=t['wikimedia_commons'][5:]
    elif 'image' in t:
        m=re.search(r'(?:File:|/wiki/File:)([^?#]+)',t['image'])
        if m: f=urllib.parse.unquote(m.group(1)).replace('_',' ')
    if f: files[h['i']]=f
print('files',len(files))
info={}
names=sorted(set(files.values()))
for i in range(0,len(names),40):
    tl='|'.join('File:'+n for n in names[i:i+40])
    j=get('https://commons.wikimedia.org/w/api.php?action=query&format=json&prop=imageinfo&iiprop=url|extmetadata&iiurlwidth=480&iiextmetadatafilter=Artist|LicenseShortName&titles='+urllib.parse.quote(tl))
    if not j: continue
    norm={x['to']:x['from'] for x in j['query'].get('normalized',[])}
    for p in j['query']['pages'].values():
        if 'imageinfo' not in p: continue
        ii=p['imageinfo'][0]; md=ii.get('extmetadata',{})
        art=re.sub('<[^>]+>','',md.get('Artist',{}).get('value','')).strip()
        info[p['title'][5:]]=dict(thumb=ii.get('thumburl'),page=ii.get('descriptionurl'),artist=art[:80],lic=md.get('LicenseShortName',{}).get('value',''))
    time.sleep(3)
print('info',len(info))
os.makedirs('/tmp/w/site/img',exist_ok=True)
out={}
for hid,f in files.items():
    f2=f.replace('_',' ')
    inf=info.get(f2) or info.get(f)
    if not inf or not inf['thumb']: continue
    p=f'/tmp/w/site/img/{hid}.jpg'
    if not os.path.exists(p):
        for k in range(4):
            try:
                data=urllib.request.urlopen(urllib.request.Request(inf['thumb'],headers=UA),timeout=60).read(); break
            except urllib.error.HTTPError as e:
                if e.code==429: time.sleep(5*(k+1)); continue
                data=None; break
        if not data: continue
        open(p+'.raw','wb').write(data); time.sleep(0.3)
    out[hid]=dict(page=inf['page'],artist=inf['artist'],lic=inf['lic'])
json.dump(out,open('/tmp/w/data/photos_alps.json','w'))
print('downloaded',len(out))
