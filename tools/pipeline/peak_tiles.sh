cd /tmp/w
for t in $(ls -d tiles/*_*/ | sort); do
  t=$(basename $t); [ -s tiles/pr_$t.pkl ] && continue
  python3 -I - $t <<'PY'
import pickle,glob,sys
t=sys.argv[1]; H={};W={};G=[]
c=pickle.load(open('/tmp/w/tiles/cells.pkl','rb'))[tuple(map(int,t.split('_')))]
for f in glob.glob(f'/tmp/w/tiles/{t}/*.pkl'):
    d=pickle.load(open(f,'rb'))
    for h in d['huts']: H[h['i']]=h
    for w in d['ways']: W[w['id']]=w
    G+=d['glac']
P=[p for p in pickle.load(open('/tmp/w/data/peaks.pkl','rb')) if c[0]<=p['lo']<c[2] and c[1]<=p['la']<c[3]]
pickle.dump(dict(huts=list(H.values()),ways=list(W.values()),glac=G,peaks=P),open(f'/tmp/w/tiles/in_{t}.pkl','wb'),protocol=5)
print(t,len(H),len(W),len(P))
PY
  CORE=$(python3 -c "import pickle;c=pickle.load(open('tiles/cells.pkl','rb'));i,j=map(int,'$t'.split('_'));print(','.join(map(str,c[(i,j)])))")
  CORE=$CORE python3 -I scripts/peak_route.py tiles/in_$t.pkl tiles/pr_$t.pkl | tail -1
  rm -f tiles/in_$t.pkl
done
echo PEAKDONE
