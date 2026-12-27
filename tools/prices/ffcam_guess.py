import json,re,unicodedata,asyncio,aiohttp,ssl,os
SSLC=ssl.create_default_context(cafile=os.path.expanduser('~/.ccr/ca-bundle.crt'))
UA={'User-Agent':'Mozilla/5.0 (compatible; hut-map-builder/0.1; personal project)'}
H=json.load(open('/tmp/w/site2/huts.json'));P=json.load(open('/tmp/w/site2/prices.json'))
def norm(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
    s=re.sub(r'\(.*?\)','',s); return s
def variants(n):
    s=norm(n); s=re.sub(r"[’'`]",' ',s)
    w=re.findall(r'[a-z0-9]+',s); v=set()
    if not w: return v
    full=''.join(w); v.add(full)
    if w[0] not in('refuge','chalet','gite','cabane'): v.add('refuge'+full)
    arts={'de','du','des','la','le','les','l','d','a','au','aux'}
    if w[0] in('refuge','chalet'):
        core=[x for x in w[1:]]
        v.add(w[0]+''.join(x for x in core if x not in arts))
    return {x for x in v if 4<len(x)<60}
C=[h for h in H if h['c']=='FR' and h['i'] not in P]
async def chk(s,h,sem):
    async with sem:
        for v in sorted(variants(h['n'])):
            u=f'https://{v}.ffcam.fr/tarifs.html'
            try:
                async with s.get(u,timeout=aiohttp.ClientTimeout(total=15),ssl=SSLC,allow_redirects=True) as r:
                    if r.status==200:
                        t=await r.text()
                        if 'Tarifs' in t and 'ffcam' in str(r.url): return h['i'],u
            except Exception: pass
        return h['i'],None
async def main():
    sem=asyncio.Semaphore(16)
    async with aiohttp.ClientSession(headers=UA,trust_env=True) as s:
        R=await asyncio.gather(*[chk(s,h,sem) for h in C])
    R={i:u for i,u in R if u}
    json.dump(R,open('/tmp/w/ff/found.json','w'),indent=0); print(len(C),len(R))
asyncio.run(main())
