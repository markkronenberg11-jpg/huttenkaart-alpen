# Stap 2: routes en beklimmingen per cel (drie tegelijk; zwaarste eerst).  sh rekenen.sh <DE|SI>
cd /tmp/w/nl/$1
ls -S in_*.pkl | sed 's/.*in_//;s/.pkl//' | xargs -P3 -I{} sh -c 'export CORE=$(cat core_{}) OPENBLAS_NUM_THREADS=1
[ -s r_{}.pkl ] || echo {} $(python3 -I /tmp/w/scripts/route2.py in_{}.pkl r_{}.pkl | tail -1)
[ -s pr_{}.pkl ] || echo {} $(python3 -I /tmp/w/scripts/peak_route.py in_{}.pkl pr_{}.pkl | tail -1)'
echo REKENKLAAR
