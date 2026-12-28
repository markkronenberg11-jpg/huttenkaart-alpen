# Commons-dumps: geotags in de Alpen (geo_alpen.txt) en de titels daarbij (titels.tsv). Duurt ruim 20 minuten.
mkdir -p /tmp/w/foto; cd /tmp/w/foto
curl -sS -A "hut-map-builder/0.1 (personal project)" -o geo.gz https://dumps.wikimedia.org/commonswiki/latest/commonswiki-latest-geo_tags.sql.gz
zcat geo.gz | grep -aoP "^\(\d+,\K\d+,'earth',[01],4[3-8]\.\d+,(1[0-6]|[5-9])\.\d+,(NULL|\d+),(NULL|'[^']*')" | grep -v "'earth',0," > geo_alpen.txt
echo geo klaar $(wc -l < geo_alpen.txt)
curl -sS --retry 5 -A 'hut-map-builder/0.1 (personal project)' https://dumps.wikimedia.org/commonswiki/latest/commonswiki-latest-page.sql.gz | zcat | python3 -I /home/user/huttenkaart-alpen/tools/fotos/pagefilter.py
