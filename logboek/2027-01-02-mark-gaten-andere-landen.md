# Gaten in paden aangevuld buiten Oostenrijk

**Wie:** Mark (met Claude) · **Datum:** 2027-01-02 · **Branch/PR:** `feature/gaten-andere-landen`

## Gedaan
- Hetzelfde als in Oostenrijk (zie `2027-01-02-mark-gaten-in-paden.md`), nu met de officiële kaarten van andere landen: 689 stukken, samen 184 km. Er is alleen toegevoegd, niets weggehaald.

| Gebied | Bron | Stukken | Km |
|---|---|---|---|
| Zwitserland | swisstopo | 331 | 76 |
| Franse Alpen | IGN BD TOPO (Licence Ouverte 2.0) | 299 | 89 |
| Duitsland | basemap.de (CC BY 4.0) | 63 | 22 |
| Piemonte | Regione Piemonte (CC BY 4.0) | 7 | 2 |
| Liechtenstein | swisstopo | 1 | 0,2 |
| Zuid-Tirol, Trentino | provincie Bolzano, SAT | 0 | 0 |

  De aantallen per gebied tellen op tot iets meer dan 689, omdat 13 stukken bij een grens dubbel waren.
- Zuid-Tirol en Trentino: de officiële paden staan al in OpenStreetMap, dus er viel niets aan te vullen.
- De moeilijkheid van de nieuwe stukken is onbekend. Geen enkel nieuw stuk loopt over een gletsjer.
- Bronvermelding op de kaart, in de uitleg en in de schets aangevuld.
- `gaten_gip.py` heet nu `gaten_officieel.py` en kent alle landen; `gaten_italie.py` zet de Italiaanse bestanden om.

## Voorstellen en open vragen
- Slovenië, Lombardije, Aostadal, Veneto en Friuli: nog geen bruikbare bron met paden gevonden. Voor het Aostadal staat er wel een pagina over het padennet op het geoportaal, maar geen download.
- Een deel van de stukken eindigt nog op een los stukje pad, net als in Oostenrijk.

## Besloten
- Mark: ook voor de andere landen zoeken.
