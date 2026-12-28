import sys,re
bm=bytearray(260_000_000)
for l in open('/tmp/w/foto/geo_alpen.txt'): bm[int(l.split(',',1)[0])]=1
rx=re.compile(rb"^\((\d+),6,'((?:[^'\\]|\\.)*)'")
n=k=0
with open('/tmp/w/foto/titels.tsv','wb') as o:
    for l in sys.stdin.buffer:
        n+=1
        m=rx.match(l)
        if m and bm[int(m[1])]: k+=1;o.write(m[1]+b'\t'+m[2].replace(b"\\'",b"'").replace(b'\\"',b'"').replace(b'\\\\',b'\\')+b'\n')
        if n%10_000_000==0: print(n,k,flush=True)
print('KLAAR',n,k)
