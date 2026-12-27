# Route each tile: merge its chunks (dedupe ways by id), run route2.py with CORE bbox
cd /tmp/w
for t in $(ls -d tiles/*_*/ | sort); do
  t=$(basename $t); [ -s tiles/r_$t.pkl ] && continue
  python3 -I - $t <<'PY'
import pickle,glob,sys
t=sys.argv[1]; H={};W={};G=[]
for f in glob.glob(f'/tmp/w/tiles/{t}/*.pkl'):
    d=pickle.load(open(f,'rb'))
    for h in d['huts']: H[h['i']]=h
    for w in d['ways']: W[w['id']]=w
    G+=d['glac']
pickle.dump(dict(huts=list(H.values()),ways=list(W.values()),glac=G),open(f'/tmp/w/tiles/in_{t}.pkl','wb'),protocol=5)
print(t,len(H),len(W))
PY
  CORE=$(python3 -c "import pickle;c=pickle.load(open('tiles/cells.pkl','rb'));i,j=map(int,'$t'.split('_'));print(','.join(map(str,c[(i,j)])))")
  CORE=$CORE python3 -I scripts/route2.py tiles/in_$t.pkl tiles/r_$t.pkl | tail -1
  rm -f tiles/in_$t.pkl
done
echo ROUTEDONE
