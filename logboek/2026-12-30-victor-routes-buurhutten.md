# Routes voor hutten met een buurhut vlakbij

**Wie:** Victor (met Claude) · **Datum:** 2026-12-30 · **Branch/PR:** `fix/routes-buurhutten`

## Gedaan
- Victor zag dat er geen route was tussen de Dresdner Hütte en de Sulzenauhütte, terwijl de Stubaier Höhenweg daar loopt.
- **Oorzaak:** `tools/pipeline/route2.py` gooit elke route weg die binnen 120 m langs een andere hut komt. Op 91 m van de Dresdner Hütte staat in OpenStreetMap een bivak, de Zollhütte. Elke route vanaf de Dresdner Hütte komt daar langs, dus de hut had geen enkele route. Hetzelfde gebeurde bij honderden hutten met een winterruimte, bijgebouw of dubbele invoer ernaast, zoals Refuge de Nice, Rifugio Bozano, Rifugio Gastaldi en Refuge Agnel.
- **Reparatie in `route2.py`:** hutten binnen 150 m (`BUUR`) van de begin- of eindhut tellen niet meer als "een andere hut" onderweg. Dat helpt pas als de hele berekening opnieuw draait. Daarvoor zijn de OSM-extracten en hoogtedata in `/tmp/w` nodig.
- **Intussen aangevuld met `tools/pipeline/routes_aanvullen.py`:**
  - Het script rekent alleen de getroffen hutten na. Per hut zijn dat de 15 dichtste buurhutten binnen 12 km.
  - Het gebruikt dezelfde padenplanner als de site (`router.js` in headless Firefox): paden uit `o/`, wegen van OpenFreeMap en hoogte van Mapterhorn. Gletsjers komen uit de laag `glacier` in `o/`.
  - Daarna gelden dezelfde regels als in de pijplijn: lengte, niet meer dan de helft over de weg, niet langs een andere hut, en snoeien zoals in `build_data3.py`.
  - De nieuwe routes staan achter de bestaande in `routes.json`, met nieuwe id's. Bestaande routes zijn niet veranderd.
  - Uitkomst: 348 hutten met een buurhut binnen 150 m hadden geen enkele route. Nu hebben ze er allemaal minstens één: samen 1366 nieuwe routes, in totaal 12.042.
  - Afgevallen: 1852 langs een andere hut, 783 gesnoeid, 223 zonder pad, 180 te kort of te lang, 58 vooral over de weg.
  - De nieuwe routes lijken op de bestaande: mediaan 7,8 km en 3,6 uur; aandeel zonder SAC-schaal 0,12 (bestaand 0,17). Wegen en karrensporen tellen als T1, zoals in `route2.py`.
  - Dresdner Hütte – Sulzenauhütte: 5,1 km, 3:00 uur, T3, over het Peiljoch. Op de kaart nagekeken: de Dresdner Hütte heeft nu 5 routes naar buurhutten.
  - De tussenresultaten staan in `/tmp/w/aanvul`. Nog een keer draaien rekent alleen wat nog ontbreekt.

## Voorstellen en open vragen
- Draait de hele routeberekening opnieuw (met de verbeterde `route2.py`), dan zijn de aangevulde routes overbodig: die rekent dan alles op de oude manier. (issue #57)
- De aangevulde routes zijn met `router.js` berekend, de rest met `route2.py`. De uitkomsten liggen dicht bij elkaar, maar zijn niet precies gelijk. `router.js` kijkt bijvoorbeeld naar wegen uit OpenFreeMap in plaats van uit OSM zelf.

## Voor de volgende keer
- Op de kaart nakijken of de nieuwe routes kloppen, vooral die over gletsjers (T5–T6).
