# Invul-app voor de hutten

**Wie:** Victor (met Claude) · **Datum:** 2026-12-30 · **Branch/PR:** `feature/hutten-invullen`

## Gedaan
- `tools/tabellen/invullen.py` + `invullen.html`: een kleine app op deze computer (http://localhost:8766/, alleen Python, geen extra pakketten) om met de hand aan te vullen wat Claude niet vond. Hij toont de hutten die nog niet compleet zijn één voor één, met filters op provincie, type, wat ontbreekt en of de hut al nagekeken is.
- Per hut: knoppen om te zoeken (website, Google voor prijs en openingstijden, vereniging, huttengids, foto's in de buurt op Commons, onze kaart, boekingslink), snelle invoer voor maanden en prijzen, en een link naar een Commons-foto plakken haalt maker en licentie op.
- Opslaan gebruikt de regels uit `gemeen.py` (controles, streepjes, Status, Reserveren via) en zet Nagekeken op en Bron vanzelf. Zonder bron slaat hij niets op.
- "Niets gevonden…" schrijft in de opmerking (`kaart-extra.csv`) wat je zocht en niet vond, met datum en naam. Dat valt onder INTERN in `naar_kaart.py`, dus bezoekers zien het niet. De app verbergt die hutten standaard, zodat we niet twee keer hetzelfde zoeken.
- Uitleg in `tabellen/README.md` onder Invullen.
- Getest op een kopie van de tabellen, met de server en in headless Firefox. De echte tabellen zijn niet gewijzigd.

## Voorstellen en open vragen
- Nilljochhütte (Tirol): type misschien `anders` in plaats van `berghut` (privéhut met kamers, met de auto bereikbaar), en `nilljochhuette.at` werkt niet meer; de site is nu `nilljochhuette.com`. Nog niet aangepast.
- Mark: werk je tegelijk in dezelfde provincie, dan kunnen er bij het samenvoegen conflicten in de CSV komen. Spreek per sessie af wie welke provincie doet.

## Besloten
- —

## Voor de volgende keer
- De app gebruiken voor de 36 berghutten in Tirol die nog niet compleet zijn, en kijken wat er nog sneller kan.
