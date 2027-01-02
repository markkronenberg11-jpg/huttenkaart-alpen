# Duitse en Sloveense Alpen op de kaart

**Wie:** Mark (met Claude) · **Datum:** 2027-01-01 · **Branch/PR:** `feature/duitsland-slovenie` (#8)

## Gedaan
- De Beierse en de Sloveense Alpen staan op de kaart met dezelfde gegevens als de andere landen:

| | Duitsland | Slovenië |
|---|---|---|
| Nieuwe hutten | 149 (totaal 196) | 132 (totaal 161) |
| Nieuwe routes tussen hutten | 494 | 327 |
| Nieuwe toppen | 719 | 782 |
| Nieuwe beklimmingen | 2042 | 2182 |
| Nieuwe parkeerplaatsen | 4430 | 3747 |

- Ook routes over de grens: 83 tussen Duitsland en Oostenrijk, 12 tussen Slovenië en Italië, 5 tussen Slovenië en Oostenrijk.
- Duitse en Sloveense hutten die al op de kaart stonden omdat ze vlak bij de grens liggen, hebben nu ook de routes die door het eigen land lopen.
- Paden, liften en gletsjers (`o/`) lopen nu door over de grens, dus "Zelf kiezen over paden" werkt daar ook.
- Alles wat er al stond (hutten, routes, beklimmingen, toppen) is niet veranderd en heeft hetzelfde id.
- **Bronnen:** Duitsland uit het extract van heel Duitsland bij openstreetmap.fr (6 GB, daarna bijgeknipt). Slovenië heeft daar geen extract en komt in 32 stukken van de Overpass-server van private.coffee.
- De grens van het kaartgebied (`alps_poly.py`) is in Slovenië iets ruimer: Pohorje, Golte en Menina horen er nu bij.
- `peak_route.py` heeft nu dezelfde regel voor buurhutten als `route2.py`: een bijgebouw binnen 150 m blokkeert geen beklimmingen meer. Dit werkt alleen voor wat nieuw berekend wordt.
- **Schets:** leest dezelfde hutten, routes en toppen, dus die heeft de nieuwe gebieden ook. De landen Duitsland, Slovenië en Liechtenstein staan nu in de namenlijst, zodat ze in de regiofilter en bij de hut kloppen. Voorgestelde tochten in die landen zijn er nog niet.
- Scripts: `tools/pipeline/nieuwe-landen/`, begin bij `alles.sh`.

## Voorstellen en open vragen
- De site wordt 26 MB groter (van 465 naar 491 MB; de grens van GitHub Pages is 1 GB). `routes.json`, `climbs.json`, `huts.json` en `peaks.json` laden bij de start en zijn samen ongeveer 7% groter; dat hoort bij #41.
- Nog niet gedaan voor de nieuwe hutten: foto's en prijslijsten. Bij hutten van de Duitse Alpenvereniging staan de vaste tarieven er wel bij; bij Sloveense hutten staat "Geen richtprijs bekend".
- Liechtenstein (ook in #8) is niet meegenomen; daar staat alleen de Pfälzerhütte.
- In Slovenië staan ook berghutten in lage heuvels dicht bij steden, omdat OpenStreetMap ze zo noemt.
- `CLAUDE.md` zegt nog dat Duitsland en Slovenië ontbreken en noemt oude aantallen. Dat moet in een eigen pull request, met akkoord van allebei.

## Besloten
- Mark: Duitsland en Slovenië erbij, in een eigen branch zodat de willekeurige tocht er geen last van heeft.
- Mark (2 januari): live op de echte kaart en in de schets.

## Voor de volgende keer
- Foto's voor de nieuwe hutten.
