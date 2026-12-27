# Visit hut websites, find price pages (HTML/PDF), keep text of candidate pages
import ssl, asyncio, aiohttp, json, re, sys, os, subprocess, tempfile, hashlib
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
H=[h for h in json.load(open('/tmp/w/site2/huts.json')) if h.get('w')]
if os.environ.get('ONLY'):
    _o=set(open(os.environ['ONLY']).read().split()); H=[h for h in H if h['i'] in _o]
SKIP=re.compile(r'facebook\.|instagram\.|wikipedia\.|youtube\.|tripadvisor|google\.|booking\.com|twitter\.|x\.com',re.I)
PK=re.compile(r'preis|tarif|prezz|prix|price|rates|kosten|costi|listino|cost|gebühr|gebuehr|tariff',re.I)
P2=re.compile(r'bernacht|overnight|pernott|dormire|hebergement|hébergement|unterkunft|übernachten|accommodation|alloggio|nuit|zimmer|camere|reserv|prenot|booking|buchen|info|hütte|huette|rifugio|refuge|cabane',re.I)
SSLC=ssl.create_default_context(cafile=os.path.expanduser('~/.ccr/ca-bundle.crt'))
UA={'User-Agent':'Mozilla/5.0 (compatible; hut-map-builder/0.1; personal project)','Accept-Language':'de,it,fr,en;q=0.8'}
OUT=os.environ.get('OUT','/tmp/w/prices/pages.jsonl')
done=set()
if os.path.exists(OUT):
    for l in open(OUT): done.add(json.loads(l)['i'])
def pdftext(b):
    with tempfile.NamedTemporaryFile(suffix='.pdf') as f:
        f.write(b); f.flush()
        try: return subprocess.run(['pdftotext','-layout','-l','6',f.name,'-'],capture_output=True,timeout=30).stdout.decode('utf-8','replace')
        except Exception: return ''
async def get(s,url):
    try:
        async with s.get(url,timeout=aiohttp.ClientTimeout(total=int(os.environ.get('TO','20'))),allow_redirects=True,ssl=SSLC) as r:
            if r.status!=200: return None,None,None
            ct=r.headers.get('content-type','').lower(); b=await r.content.read(4_000_000)
            return str(r.url),ct,b
    except Exception: return None,None,None
def html2(url,b):
    soup=BeautifulSoup(b,'html.parser')
    for t in soup(['script','style','noscript']): t.decompose()
    links=[]
    for a in soup.find_all('a',href=True):
        u=urljoin(url,a['href']); 
        if u.startswith('http'): links.append((u.split('#')[0],a.get_text(' ',strip=True)[:80]))
    for fr in soup.find_all(['iframe','frame'],src=True): links.append((urljoin(url,fr['src']),'frame'))
    txt=soup.get_text('\n',strip=True)
    return txt,links
async def page(s,url):
    u,ct,b=await get(s,url)
    if not b: return None,'',[]
    if 'pdf' in ct or u.lower().endswith('.pdf'): return u,pdftext(b),[]
    try: t,l=html2(u,b)
    except Exception: return u,'',[]
    return u,t,l
CUR=re.compile(r'(€|EUR|CHF|Fr\.|SFr)\s?\d|\d\s?(€|EUR|CHF|Euro|Fr\.)',re.I)
async def hut(s,h,sem):
    async with sem:
        w=h['w']
        res=dict(i=h['i'],w=w,pages=[])
        if SKIP.search(w): res['skip']=1; return res
        u,t,links=await page(s,w)
        if u is None:
            p_=urlparse(w); alts=[]
            host=p_.netloc
            alts.append(w.replace('https://','http://') if w.startswith('https://') else w.replace('http://','https://'))
            alts.append(p_.scheme+'://'+(host[4:] if host.startswith('www.') else 'www.'+host)+p_.path)
            alts.append('https://'+host+'/')
            for a_ in alts:
                u,t,links=await page(s,a_)
                if u: break
        if u is None: res['fail']=1; return res
        dom=urlparse(u).netloc.split(':')[0].replace('www.','')
        res['pages'].append(dict(u=u,t=t[:60000]))
        seen={u,w}
        def cand(links,pat):
            c=[]
            for lu,lt in links:
                if lu in seen or SKIP.search(lu): continue
                same=dom in urlparse(lu).netloc
                if not same and not lu.lower().endswith('.pdf'): continue
                sc=(3 if pat.search(lt) else 0)+(2 if pat.search(lu) else 0)
                if sc: c.append((sc+(1 if lu.lower().endswith('.pdf') else 0),lu))
            return [x for _,x in sorted(set(c),reverse=True)]
        c=cand(links,PK)[:4]
        if not c:
            for lu in cand(links,P2)[:3]:
                seen.add(lu); u2,t2,l2=await page(s,lu)
                if u2:
                    res['pages'].append(dict(u=u2,t=t2[:60000])); c+=cand(l2,PK)[:3]
            c=list(dict.fromkeys(c))[:4]
        for lu in c:
            seen.add(lu); u2,t2,l2=await page(s,lu)
            if u2:
                res['pages'].append(dict(u=u2,t=t2[:60000],pk=1))
                for lu3 in [x for x in cand(l2,PK) if x.lower().endswith('.pdf')][:2]:
                    if lu3 in seen: continue
                    seen.add(lu3); u3,t3,_=await page(s,lu3)
                    if u3: res['pages'].append(dict(u=u3,t=t3[:60000],pk=1))
        return res
async def main():
    sem=asyncio.Semaphore(24)
    conn=aiohttp.TCPConnector(limit=48,limit_per_host=2,ttl_dns_cache=600)
    async with aiohttp.ClientSession(headers=UA,connector=conn,trust_env=True) as s:
        todo=[h for h in H if h['i'] not in done]
        print('todo',len(todo),flush=True)
        f=open(OUT,'a'); n=0
        for coro in asyncio.as_completed([hut(s,h,sem) for h in todo]):
            r=await coro; f.write(json.dumps(r,ensure_ascii=False)+'\n'); n+=1
            if n%100==0: f.flush(); print(n,flush=True)
        f.close()
asyncio.run(main())
print('CRAWLDONE')
