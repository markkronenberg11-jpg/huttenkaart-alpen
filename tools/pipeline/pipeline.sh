cd /tmp/w
while ! grep -q ALLDONE data/ax.log; do sleep 15; done
python3 -I scripts/alps_extract.py data/tirol.osm.pbf data/ax_tirol.pkl
rm -rf tiles ov; mkdir -p tiles
echo SPLIT; python3 -I scripts/tile_split.py
echo ROUTE; sh scripts/tile_route.sh
echo OVSPLIT; python3 -I scripts/ov_split.py
echo PIPEDONE
