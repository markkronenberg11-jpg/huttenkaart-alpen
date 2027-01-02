# Huttenkaart Alpen — uitleg voor Claude en voor ons

Interactieve wandelkaart van de Alpen (AT, DE, LI, CH, IT, SI, FR) met berghutten, routes tussen hutten, beklimmingen van toppen, een tochtplanner en prijzen per hut.

- **Live:** https://markkronenberg11-jpg.github.io/huttenkaart-alpen/ (GitHub Pages, branch `main`, map `/`).
- **Taal:** we schrijven alle tekst in het Nederlands. De schets (`schets/`) is ook in het Duits en Engels te bekijken: zet voor elke nieuwe of gewijzigde tekst daar een regel in `schets/teksten.js` (uitleg bovenin dat bestand) en controleer met `node tools/tests/taaltest.js`. De echte kaart is alleen Nederlands.
- **Geen build-stap:** de site is statisch. `index.html` bevat alle HTML, CSS en JavaScript; de data staat als JSON en vectortegels ernaast.

## Werkwijze (we werken met z'n tweeën, elk met een eigen Claude)

1. **Begin altijd vanaf de nieuwste `main`:** `git pull` voordat je iets verandert.
2. **Werk op een eigen feature branch** (bijvoorbeeld `feature/weer-per-hut`) en open een **pull request** naar `main`. Wie de wijziging maakt, mag die zelf samenvoegen en live zetten; goedkeuring van de ander is niet nodig. Bij grote wijzigingen is het fijn als de ander even meekijkt. Na het samenvoegen in `main` staat het live.
   - **Een duidelijke naam:** `feature/…` voor iets nieuws, `fix/…` voor een reparatie, `docs/…` voor uitleg, gevolgd door waar het over gaat (`fix/links-sillianer`, niet `claude/project-thread-l842dw`). Aan de naam moet je zien wat er in de branch gebeurt.
   - **Kijk eerst of er al een branch is:** bekijk de bestaande branches (`git branch -r`) voordat je een nieuwe maakt. Lijkt er een over hetzelfde te gaan, vraag dan of je die moet gebruiken in plaats van een nieuwe te beginnen.
   - **Ruim op, maar alleen met toestemming:** een branch die is samengevoegd of niet meer gebruikt wordt, moet weg, zodat er geen halve branches blijven liggen. Claude stelt dat voor (bijvoorbeeld bij het bijpraten of na het samenvoegen) en zegt per branch waarom hij weg kan. **Claude verwijdert nooit een branch zonder uitdrukkelijke toestemming van Mark of Victor**, ook niet als hij al is samengevoegd.
3. **`CLAUDE.md` alleen met akkoord van allebei.** Dit bestand en `.github/CODEOWNERS` hebben twee eigenaren (`@markkronenberg11-jpg` en `@VvWijhe`). Een pull request die ze wijzigt, kan pas samengevoegd worden als de ander hem heeft goedgekeurd. Pas ze dus nooit stilletjes aan als onderdeel van een andere wijziging, maar in een eigen pull request.
4. **Verdeel het werk** zodat jullie niet tegelijk in hetzelfde stuk van `index.html` zitten. Spreek af wie wat doet; de to-dolijst staat in de GitHub-issues. Zet `Closes #nummer` in je pull request.
5. **Data opnieuw maken** gaat met de scripts in `tools/` (zie hieronder). Zet nieuwe of gewijzigde scripts ook in `tools/`, zodat de ander ze heeft.
6. **Grote bestanden:** GitHub Pages stopt bij 1 GB. De site is nu ongeveer 490 MB, waarvan `o/` (vectortegels) 265 MB en `img/` (foto's) 160 MB. Voeg geen grote data toe zonder te overleggen.
7. **Na een push:** Pages bouwt in 1–2 minuten (`gh api repos/markkronenberg11-jpg/huttenkaart-alpen/actions/runs`). Browsers bewaren de pagina tot 10 minuten: herlaad met Ctrl+Shift+R.
8. **Geen geheimen** (sleutels, wachtwoorden) in de repository. De site gebruikt alleen open bronnen zonder sleutel.
9. **Bijpraten aan het begin:** draai `tools/recap.sh` (wat is er veranderd sinds de vorige keer), lees de nieuwe bestanden in `logboek/` en geef een korte samenvatting: wat de ander gedaan heeft, wat er voorgesteld is en waar een besluit voor nodig is.
10. **Logboek aan het eind:** schrijf per werksessie een bestand `logboek/JJJJ-MM-DD-naam-onderwerp.md` (sjabloon in `logboek/README.md`): wat gedaan, voorstellen en open vragen, besluiten, en wat de volgende keer moet. Zet het in dezelfde pull request als de wijziging. Voorstellen waar de ander op moet reageren worden ook een issue met label `voorstel`.

## Bestanden van de site

| Bestand | Inhoud |
|---|---|
| `index.html` | De hele app: MapLibre-kaartstijl, panelen, tochtplanner, prijzen, filters. |
| `maplibre-gl.js/.css` | MapLibre GL JS 5.6.0, lokaal. |
| `mlcontour.js` | maplibre-contour 0.2.0: hoogtelijnen worden in de browser berekend. |
| `router.js` | Routeplanner in de browser voor "Zelf kiezen over paden" (Dijkstra over paden uit `o/` en wegen van OpenFreeMap, z13). |
| `huts.json` | 5442 hutten en bivakken. |
| `routes.json` | 12.871 routes tussen buurhutten (met geometrie). |
| `peaks.json` | 26.253 toppen met naam en hoogte. |
| `climbs.json` + `cg/*.json` | 55.993 beklimmingen hut → top; de geometrie staat per z8-tegel in `cg/` en wordt pas geladen als het nodig is. |
| `prices.json` | Uitgelezen prijslijsten per hut (490 hutten). |
| `est.json` | Regionale prijsschatting (bandbreedte per regio/land). |
| `classics.json` | Kant-en-klare tochten (Stubaier Höhenweg, Alta Via 1, …). |
| `o/{z}/{x}/{y}.pbf` | Eigen vectortegels z10–13: lagen `path` (c, s = SAC 0–6, n), `aerial` (liften), `glacier` (y = jaar laatste bewerking). |
| `img/` | Foto's van hutten (alleen Tirol), van Wikimedia Commons. |
| `fonts/` | Niet meer in gebruik (lettertypen komen nu van OpenFreeMap). |
| `tools/` | Scripts die de data maken (niet nodig om de site te draaien), en `tools/recap.sh` om bij te praten. |
| `logboek/` | Wat we per sessie gedaan, voorgesteld en besloten hebben (zie `logboek/README.md`). |

### Dataformaten

**`huts.json`** — lijst van objecten:
`i` id (`n`/`w` + OSM-id), `n` naam, `la`/`lo`, `e` hoogte (m), `c` land (AT/DE/LI/CH/IT/SI/FR), `r` regio (Nederlandse naam), `k:'b'` = bivak, `w` website, `bk` reserveringslink, `res` reserveren-tag, `op` beheerder/vereniging, `ph` telefoon, `em` e-mail, `beds`, `oh` openingstijden, `wr` winterruimte, `wp` Wikipedia, `img`/`ic`/`iu` foto, maker en bron.

**`routes.json`** — `id`, `a`/`b` hut-id's, `km`, `up`/`dn` (m, van a naar b), `tab`/`tba` looptijd in uren, `T` moeilijkheid 0–6 (0 = onbekend), `unk` aandeel zonder SAC-tag, `gl` gletsjer, `vf` klettersteig, `g` geometrie (delta-gecodeerd lat/lon × 1e5), `e` hoogteprofiel (delta-gecodeerd). Decodering: `dec()` in `index.html`.

**`climbs.json`** — als routes, maar `b` is een top-id (`p…`) en `s` is de `cg/`-shard met de geometrie.

**`prices.json`** — `{hutId: {u: bron-URL, y: jaar, c: {lager|kamer|hp|ontbijt|overig: [{t: omschrijving, p: prijs, m: 'lid'|'niet-lid', k: 1 bij kind/jeugd}]}}}`.

**`est.json`** — `{r: {regio: {lager: [p25, p75, n], hp: [...]}}, c: {land: {...}}}`.

**`classics.json`** — `[{n: naam, d: beschrijving, t: tochtcode}]`.

**Tochtcode** (ook in de URL `#tocht=`): id's gescheiden door `|`. `~id` = dit stuk wordt over de paden berekend (geen standaardroute), `@lat,lon` = vrij punt. Een dag eindigt bij aankomst in een hut.

### Belangrijke onderdelen in `index.html`

- **Achtergrond:** OpenFreeMap-vectortegels (`https://tiles.openfreemap.org/planet`) met eigen stijl, reliëf, hoogtelijnen, 3D en hoogteprofielen uit Mapterhorn-hoogtetegels (`https://tiles.mapterhorn.com`, terrarium, 512 px, zonder sleutel), hellingshoek via een eigen `slope://`-protocol, luchtfoto's van Esri World Imagery.
- **Lagen:** hutten (`huts-lo` uitgezoomd, `huts` vanaf z10), routes (vanaf z8.5), toppen, tochtlagen `t-*`, grenzen `border`/`border4`.
- **Panelen:** `hut`, `peak`, `tour`, `filters`.
- **Prijzen:** `pkind(h)` bepaalt het soort prijs: `p` = prijslijst van de hut, `r` = richtprijs van de vereniging (DAV/ÖAV/AVS, CAI, SAC, via `richt(h)`), `s` = regionale schatting. Voor bezoekers heten alle prijzen "richtprijs", in één kleur; de tekst eronder zegt waar de prijs vandaan komt. Het soort prijs blijft in de data staan.
- **localStorage:** `hk4-v` (kaartweergave), `hk4-f` (filters), `hk4-t` (huidige tocht), `hk4-ts` (routeerstand), `hk4-saved` (opgeslagen tochten).
- **Debug:** `window.__map` is de MapLibre-kaart.

## Data opnieuw maken (`tools/`)

De scripts gaan uit van een werkmap `/tmp/w` (paden staan hard in de scripts; pas ze aan als je een andere map gebruikt). Nodig: Python 3 met `osmium`, `shapely`, `scipy`, `numpy`, `mapbox-vector-tile`, `aiohttp`, `beautifulsoup4`; `pdftotext`; Node met Playwright.

**`tools/pipeline/`** — kaartdata:
1. OSM-extracten per regio downloaden van `https://download.openstreetmap.fr/extracts/europe/...-latest.osm.pbf` naar `/tmp/w/data/` (namen: zie `run_ax.sh`).
2. `run_ax.sh` → `alps_extract.py` (+ `alps_poly.py`, de Alpen-polygoon): hutten, paden, gletsjers, liften per regio.
3. `demA.py`: hoogtedata (AWS Terrarium z11) naar `/tmp/w/dem/demA11.npy`.
4. `pipeline.sh`: `tile_split.py` → `tile_route.sh` (roept `route2.py` aan: Dijkstra hut→hut, looptijd volgens DIN) → `ov_split.py`.
5. `ovpipe.sh` / `ov_tile.py`: vectortegels voor `o/`.
6. `build_data3.py`: samenvoegen en snoeien → `huts.json`, `routes.json`.
7. Toppen: `peaks_extract.py` → `peak_tiles.sh` (`peak_route.py`) → `build_peaks.py` → `peaks.json`, `climbs.json`, `cg/`.
8. `photos.py`: foto's van Wikimedia Commons (alleen Tirol gedaan; Wikimedia remde af).
9. `classics.py`: `classics.json` (hut-id's van de bekende tochten).

**`tools/pipeline/nieuwe-landen/`** — een land erbij zetten zonder de rest opnieuw te berekenen. Zo zijn Duitsland, Slovenië en Liechtenstein toegevoegd. `alles.sh` beschrijft de stappen. Duitsland komt uit het extract van het hele land (6 GB), Slovenië en Liechtenstein komen via Overpass, omdat openstreetmap.fr daar geen extract van heeft. De nieuwe gegevens komen achter de bestaande; id's veranderen niet. `build_data3.py` en `build_peaks.py` kennen deze drie landen nog niet: wie daarmee alles opnieuw maakt, moet daarna `nieuwe-landen/` nog draaien.

**`tools/prices/`** — prijzen:
1. `wd_fetch.py` → `wd_match.py`: Wikidata-koppeling, vult ontbrekende `op` en `w` in `huts.json` aan.
2. `prices_crawl.py` (gewone HTTP) en `render_crawl.js` (Playwright, voor sites die met JavaScript laden) → `/tmp/w/prices/*.jsonl`; `fetch_pdfs.py` haalt gevonden PDF's op.
3. `prices_extract.py` → `prices.json`; `region_est.py` → `est.json`.
4. `ffcam_guess.py`: poging om FFCAM-hutsites te vinden (leverde weinig op).

Afspraken bij het ophalen van data: gebruik de algemene user-agent `hut-map-builder/0.1 (personal project)`, laat TLS-controle aan, en lees reserveringssites (alpsonline.org, hut-reservation.org) niet automatisch uit: hun voorwaarden staan dat meestal niet toe.

**`tools/tests/`** — Playwright-controles (`node tools/tests/ctest.js <url> [tochtnummers]` voor de kant-en-klare tochten en opslaan, `ptest.js` voor de prijsknoppen). Zonder Node: `python3 tools/tests/meet.py [url]` meet laden, slepen en zoomen in headless Firefox. Lokaal testen: `python3 -m http.server 8765` in de repo en open `http://localhost:8765/`.

**`tools/legacy/`** — oudere scripts uit de Tirol-versie; niet meer nodig, bewaard ter referentie.

## Bekende beperkingen

- De 282 hutten die in januari 2027 in Duitsland, Slovenië en Liechtenstein zijn toegevoegd, hebben nog geen foto's en prijslijsten.
- Routes zijn berekend over het padennet van OpenStreetMap, niet de officiële gemarkeerde routes. Over gletsjers zonder pad kan de planner niet routeren.
- Foto's alleen voor Tirol.
- Prijzen zijn automatisch uitgelezen en kunnen fouten bevatten; de bron-URL staat erbij.

## Ideeën die nog openstaan

Eigen locatie en weer per hut, offline gebruik, bus/trein/bergbanen bij routes, waterpunten, filter op prijs en tochtkosten, lawinebulletin, favorieten, app op startscherm.
