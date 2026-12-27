cd /tmp/w
while ! grep -q "done provence" data/dl.log; do sleep 20; done
for n in tirol salzburg karnten steiermark vorarlberg oberosterreich niederosterreich switzerland piemonte valle_aosta lombardia trentino_alto_adige veneto friuli_venezia_giulia rhone_alpes provence_alpes_cote_d_azur; do
  [ -s data/ax_$n.pkl ] || python3 -I scripts/alps_extract.py data/$n.osm.pbf data/ax_$n.pkl
done
echo ALLDONE
