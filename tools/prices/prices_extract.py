import json, re, collections
AMT=re.compile(r'(?:(?:€|EUR|CHF|SFr\.?|Fr\.)\s?(\d{1,3}(?:[.,]\d{1,2})?(?:,-|\.-|,–)?))|(?:(\d{1,3}(?:[.,]\d{1,2})?)(?:,-|\.-|,–)?\s?(?:€|EUR|Euro|CHF|Fr\.|SFr))',re.I)
ONLYP=re.compile(r'^\s*(?:ab|da|dès|from|je|pro)?\s*(?:(?:€|EUR|CHF|SFr\.?|Fr\.)\s?\d{1,3}(?:[.,]\d{1,2})?(?:,-|\.-)?|\d{1,3}(?:[.,]\d{1,2})?(?:,-|\.-)?\s?(?:€|EUR|Euro|CHF|Fr\.))\s*[*¹²]?\s*$',re.I)
CAT=[('lager',re.compile(r'lager|matratz|bettenlager|mehrbett|dormitor|camerat|cuccett|dortoir|dormitory|bunk|massenlager|schlafsaal|posto letto in',re.I)),
 ('kamer',re.compile(r'zimmer|camer[ae]|chambre|\broom|doppel|einzel|double|singol|bett im|letto',re.I)),
 ('hp',re.compile(r'halbpension|\bhp\b|mezza pensione|demi[- ]pension|half[- ]board|abendessen|abendmenü|cena|dîner|diner|menu del rifugio|bergsteigeressen',re.I)),
 ('ontbijt',re.compile(r'frühstück|fruehstueck|colazione|petit[- ]d[ée]jeuner|breakfast',re.I)),
 ('nacht',re.compile(r'übernachtung|uebernachtung|nächtigung|pernott|nuit[ée]e|overnight|night|nacht|notte|übernacht',re.I))]
LID=re.compile(r'nicht[- ]?mitglied|nichtmitgl|non[- ]?soci|non[- ]membre|non[- ]member|nicht-?av|nm\b',re.I)
MEM=re.compile(r'mitglied|\bsoci\b|soci cai|membre|member|av-mitgl|\bav\b|sac[- ]mitgl|cai\b',re.I)
KID=re.compile(r'kind|jugend|bambin|ragazz|enfant|junior|children|youth|minori',re.I)
NOISE=re.compile(r'cookie|newsletter|gutschein|spende|mitgliedsbeitrag|jahresbeitrag|versand|porto|parkplatz|parking|taxi|bus\b|ticket|bahn',re.I)
YR=re.compile(r'\b(202[4-7])\b')
def amts(s):
    out=[]
    for m in AMT.finditer(s):
        v=(m.group(1) or m.group(2)).replace(',-','').replace('.-','').replace(',–','')
        try: f=float(v.replace(',','.'))
        except: continue
        if 1<=f<=350: out.append(f)
    return out
def extract(pages):
    items=[];seen=set();years=[]
    pages=sorted(pages,key=lambda p:-p.get('pk',0))
    for pg in pages:
        lines=[re.sub(r'\s+',' ',l).strip() for l in pg['t'].split('\n')]
        lines=[l for l in lines if l]
        if pg.get('pk'): years+=YR.findall(pg['t'])
        i=0
        while i<len(lines):
            l=lines[i]
            if len(l)>220 or NOISE.search(l): i+=1; continue
            if ONLYP.match(l):
                # label = previous non-price line(s)
                j=i-1
                while j>=0 and ONLYP.match(lines[j]): j-=1
                lab=lines[j] if j>=0 and len(lines[j])<120 and not AMT.search(lines[j]) else ''
                if not re.search(r'[A-Za-zÀ-ÿ]{2}',lab): lab=''
                k2=j-1
                while k2>=0 and ONLYP.match(lines[k2]): k2-=1
                if lab and len(lab)<18 and k2>=0 and len(lines[k2])<60 and not AMT.search(lines[k2]) and re.search(r'[A-Za-zÀ-ÿ]{3}',lines[k2]): lab=lines[k2]+' · '+lab
                ps=[l]
                while i+1<len(lines) and ONLYP.match(lines[i+1]) and len(ps)<4: i+=1; ps.append(lines[i])
                if lab: txt=lab; price=' / '.join(p.strip() for p in ps)
                else: i+=1; continue
            elif amts(l):
                txt=l; price=''
            else: i+=1; continue
            a=amts(txt+' '+price)
            if not a: i+=1; continue
            key=(txt[:80].lower(),price)
            if key in seen: i+=1; continue
            seen.add(key)
            ctx=txt+' '+(lines[i-1] if i else '')
            cat='overig'
            for c,rx in CAT:
                if rx.search(txt): cat=c; break
            if cat=='overig' and re.search(r'adult|erwachsen|adulti|personne|person',txt,re.I) and any(25<=v<=150 for v in a): cat='lager'
            if cat=='nacht': cat='lager'
            m='niet-lid' if LID.search(ctx) else ('lid' if MEM.search(txt) else '')
            items.append(dict(c=cat,t=txt[:140],p=price[:60],m=m,k=1 if KID.search(txt) else 0,u=pg['u'],pk=pg.get('pk',0)))
            i+=1
    return items,years
import os
M={}
for fn in ['pages.jsonl','pages2.jsonl','pages3.jsonl','js_pages_pdf.jsonl']:
    fp='/tmp/w/prices/'+fn
    if not os.path.exists(fp): continue
    for l in open(fp):
        r=json.loads(l)
        if r['i'] not in M: M[r['i']]=r; continue
        o=M[r['i']]
        if r.get('fail') or r.get('skip'): continue
        if o.get('fail') or o.get('skip'): M[r['i']]=r; continue
        o['pages']=o['pages']+r['pages']
R=list(M.values())
OUT={};stat=collections.Counter()
for r in R:
    if r.get('skip') or r.get('fail'): stat['nosite']+=1; continue
    items,years=extract(r['pages'])
    core=[x for x in items if x['c'] in('lager','kamer','hp','ontbijt')]
    ok=len(core)>=2 or (len(items)>=4 and any(x['pk'] for x in items))
    if not ok: stat['none']+=1; continue
    stat['ok']+=1
    src=collections.Counter(x['u'] for x in (core or items)).most_common(1)[0][0]
    C=collections.defaultdict(list)
    for x in items:
        C[x['c']].append({k:v for k,v in dict(t=x['t'],p=x['p'],m=x['m'],k=x['k'] or None).items() if v})
    C['overig']=C['overig'][:40]
    yr=max([int(y) for y in years],default=None)
    OUT[r['i']]=dict(u=src,y=yr,c={k:v[:25] for k,v in C.items() if v})
json.dump(OUT,open('/tmp/w/site2/prices.json','w'),ensure_ascii=False,separators=(',',':'))
import subprocess,sys
subprocess.run([sys.executable,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','correcties.py'),'/tmp/w/site2'],check=True) # prijslijsten van een andere hut weg
print(stat,len(OUT))
