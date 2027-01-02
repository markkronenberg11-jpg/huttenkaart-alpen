# Foto's ophalen

Vrije foto's voor hutten en toppen, van Wikimedia Commons. Werkmap `/tmp/w/foto`; de paden staan hard in de scripts. Nodig: Python 3 met Pillow.

1. `wd_fotos.py`: hutten en bergen met een foto uit Wikidata.
2. `wp_fotos.py`: hetzelfde via de Wikipedia-verwijzing van een hut of top.
3. `koppel_wd.py`: koppelt die aan `huts.json` en `peaks.json` (OSM-id, Wikipedia, of naam met plek en hoogte).
4. `commons_geo.sh` en `koppel_geo.py`: vult aan met Commons-foto's die in de buurt gemaakt zijn en de naam in de titel hebben.
5. `info.py 2`: maker, licentie en miniatuur per foto. Hervatbaar.
6. `kies.py`: houdt alleen vrije licenties over, en elke foto één keer. Foute foto's zet je in `afgekeurd.json` als `"id"` of `"id|titel"`.
7. `download.py`: miniaturen van 500 px naar webp. Hervatbaar.
8. `bouw.py` (of `bouw.py hutten` voor alleen de hutten): zet de foto's in `img/`, vult `img`, `ic` en `iu` in `huts.json` en schrijft `peakpics.json`.

**Bovenaan het Tochtoverzicht (schets):** `bergen.py` haalt de grote foto's op die in `bergen-keuze.json` staan (zelfde bron als `peakpics.json`, 1920 px breed) en schrijft `schets/bergen/` en `schets/bergen.json`. Een andere foto kiezen: zet het top-id in `bergen-keuze.json` en draai het script opnieuw.

Controle: `node tools/tests/ftest.js <url> <map> <id> [id ...]`.

**Tempo:** Wikimedia laat zonder contactgegevens 10 API-verzoeken per minuut toe en ongeveer één miniatuur per seconde. De scripts houden zich daaraan; maak ze niet sneller.

**Formaten:** `img: 1` = `img/<id>.jpg` (de oude foto's van Tirol), `img: 2` = `img/<id>.webp`. `peakpics.json` is `{topId: ["maker · licentie", "bestandsnaam op Commons"]}` en laadt pas bij de eerste klik op een top.
