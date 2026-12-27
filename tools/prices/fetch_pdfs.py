import json,asyncio,aiohttp,ssl,os,subprocess,tempfile
SSLC=ssl.create_default_context(cafile=os.path.expanduser('~/.ccr/ca-bundle.crt'))
UA={'User-Agent':'Mozilla/5.0 (compatible; hut-map-builder/0.1; personal project)'}
def pdftext(b):
    with tempfile.NamedTemporaryFile(suffix='.pdf') as f:
        f.write(b);f.flush()
        try: return subprocess.run(['pdftotext','-layout','-l','6',f.name,'-'],capture_output=True,timeout=30).stdout.decode('utf-8','replace')
        except Exception: return ''
async def one(s,r,sem):
    async with sem:
        for u in r.get('pdfs',[]):
            try:
                async with s.get(u,timeout=aiohttp.ClientTimeout(total=40),ssl=SSLC) as x:
                    if x.status==200:
                        b=await x.content.read(8_000_000)
                        if b[:4]==b'%PDF': r['pages'].append(dict(u=str(x.url),t=pdftext(b)[:60000],pk=1))
            except Exception: pass
        return r
async def main():
    R=[json.loads(l) for l in open('/tmp/w/prices/js_pages.jsonl')]
    sem=asyncio.Semaphore(12)
    async with aiohttp.ClientSession(headers=UA,trust_env=True) as s:
        R=await asyncio.gather(*[one(s,r,sem) for r in R])
    with open('/tmp/w/prices/js_pages_pdf.jsonl','w') as f:
        for r in R: f.write(json.dumps(r,ensure_ascii=False)+'\n')
    print(len(R),sum(len(r.get('pdfs',[])) for r in R))
asyncio.run(main())
