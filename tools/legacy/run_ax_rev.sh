cd /tmp/w
for n in provence_alpes_cote_d_azur rhone_alpes friuli_venezia_giulia veneto trentino_alto_adige lombardia valle_aosta piemonte; do
  [ -s data/ax_$n.pkl ] || { python3 -I scripts/alps_extract.py data/$n.osm.pbf data/tmp_$n.pkl && mv data/tmp_$n.pkl data/ax_$n.pkl; }
done
echo REVDONE
