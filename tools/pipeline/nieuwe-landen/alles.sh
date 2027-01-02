# Duitse, Sloveense en Liechtensteinse Alpen op de kaart (#8), van begin tot eind.  sh tools/pipeline/nieuwe-landen/alles.sh <map van de site>
# Vooraf: osmium-tool en de Python-pakketten uit CLAUDE.md, tools/pipeline/*.py en deze map in /tmp/w/scripts,
# hoogtedata met demA.py 11, en voor de buurgebieden (AT, Friuli, Zwitserland) data/ax_*.pkl met alps_extract.py (zie run_ax.sh).
# samenvoegen.py zet de gegevens achter de bestaande en kan per land één keer.
S=$(realpath $1); cd /tmp/w; mkdir -p ov data/si; X='python3 -I scripts'
# Duitsland: het hele land (6 GB), Beieren heeft geen eigen extract; daaruit de Alpenrand knippen
curl -f -o data/germany.osm.pbf https://download.openstreetmap.fr/extracts/europe/germany-latest.osm.pbf
osmium extract --bbox 9.3,47.2,13.4,48.05 -s complete_ways -O -o data/duitsland.osm.pbf data/germany.osm.pbf
# Slovenië en Liechtenstein: geen extract, dus in stukken via Overpass (duurt ongeveer 25 minuten). Haalt ook de landsgrenzen op.
$X/overpass_si.py data/si
# stukken overlappen: van een object dat tussendoor gewijzigd is, blijft de nieuwste versie over
osmium merge data/si/si_*.osm -O -o data/si_ruw.osm.pbf && osmium time-filter -O -F pbf,history=true -o data/slovenie.osm.pbf data/si_ruw.osm.pbf
osmium cat data/si/li.osm -O -o data/liechtenstein.osm.pbf
for n in duitsland slovenie liechtenstein; do $X/alps_extract.py data/$n.osm.pbf data/ax_$n.pkl; $X/parking_extract.py data/$n.osm.pbf data/park_$n.json; done
$X/peaks_extract.py data/duitsland.osm.pbf data/slovenie.osm.pbf data/liechtenstein.osm.pbf
$X/ov_split.py
for L in DE SI LI; do
  $X/voorbereiden.py $S $L && sh scripts/rekenen.sh $L && $X/samenvoegen.py $S $L
  rm -rf ovt; $X/ov_tile.py $($X/tegels.py $S $L vakken) && $X/tegels.py $S $L plaatsen
done
