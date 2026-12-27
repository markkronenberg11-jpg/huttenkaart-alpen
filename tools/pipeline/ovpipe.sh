cd /tmp/w
while ! grep -q ROUTE data/pipe.log; do sleep 15; done
mkdir -p ov; python3 -I scripts/ov_split.py && echo OVS_OK && python3 -I scripts/ov_tile.py && echo OVTILE_DONE
