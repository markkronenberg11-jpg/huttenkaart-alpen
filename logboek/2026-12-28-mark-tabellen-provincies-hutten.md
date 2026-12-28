# Tabellen van provincies en hutten

**Wie:** Mark (met Claude) · **Datum:** 2026-12-28 · **Branch/PR:** `claude/project-thread-dxnfz3` (nog geen pull request)

## Gedaan
- `tabellen/provincies.csv`: de 50 provincies in Oostenrijk, Zwitserland, Frankrijk en Italië waar hutten liggen, met hoeveel er per provincie is ingevuld.
- `tabellen/hutten/`: alle 5134 hutten, één bestand per provincie, gevuld met wat al in de repository stond. Wat we niet weten is leeg. Uitleg en invulregels staan in `tabellen/README.md`.
- De provincie komt uit de grenzen van Eurostat; hutten binnen 300 m van een grens zijn nagekeken met OpenStreetMap. Het gebied (gebergte) komt uit Wikidata.
- `tools/tabellen/maak.py` (eenmalig vullen) en `tools/tabellen/bijwerken.py` (na het invullen draaien).
- **Tirol aangevuld** vanaf de websites van de hutten en de seizoenslijst van de Alpenverein: 216 van de 417 bewaarde hutten nagekeken, 84 compleet (was 1). Prijs bekend bij 113, openingsmaanden bij 159. Wat we hebben ingevuld staat ook in `tools/tabellen/ingevuld/`.
- Van 159 bewaarde hutten in Tirol kennen we geen website, en 47 websites gaven niets bruikbaars of waren niet automatisch te lezen. Die zijn niet aangevuld.
- Nieuwe scripts in `tools/tabellen/`: `ophalen.py` (websites lezen), `av_seizoen.py` (seizoenslijst Alpenverein), `samenvat.py` en `kijk.py` (nalezen), `invul.py` (nagekeken gegevens in de tabel zetten), `fouten.py` (lijst van fouten op de site).
- De site, de schets en `huts.json` zijn niet aangeraakt.

## Voorstellen en open vragen
- **Verkeerde prijslijst op de kaart:** 11 hutten in `prices.json` wijzen naar de prijspagina van een andere hut, bijvoorbeeld Stuttgarter Hütte en Eiger-Ostegghütte. In de tabel zijn ze leeg, op de site staan ze nog (hoort bij #17).
- **Verkeerd land of verkeerde regio:** in `huts.json` staan 271 hutten vlak bij een landsgrens bij het verkeerde land (ook #17). In de tabel klopt het land wel.

## Besloten
- 2026-12-28, Mark: beginnen met Tirol aanvullen; de fouten op de site worden hersteld (aparte taak, lijst in `tabellen/fouten-op-de-site.csv`).
- 2026-12-28, Mark: twee tabellen, provincies en hutten, op een aparte branch waar Victor en Mark allebei in kunnen werken.

## Voor de volgende keer
- 46 bewaarde hutten in Tirol missen alleen nog de prijs (filter in `AT-Tirol.csv` op Ontbreekt = prijs). Die kunnen we navragen.
- Vorarlberg is aangevuld (37 bewaarde hutten), maar nog niet als geheel nagelopen. Daarna de volgende provincie kiezen.
