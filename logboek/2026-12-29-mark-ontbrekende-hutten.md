# 2026-12-29 · Mark · 26 ontbrekende hutten op de kaart

## Gedaan
- 26 Oostenrijkse hutten toegevoegd die op de kaart ontbraken, zoals de Rudolfshütte en de Oberwalderhütte. In OpenStreetMap staan ze als hotel, pension of restaurant, of ze zijn als relatie ingetekend. Daardoor sloeg ons script ze over.
- 98 routes, 242 beklimmingen en 20 nieuwe toppen berekend met dezelfde regels als eerst. Ter controle zijn zes bestaande routes opnieuw berekend: die komen overeen. Bestaande routes en id's zijn niet veranderd.
- Gegevens en 21 vrije foto's uit de tabellen overgenomen.
- De link naar OpenStreetMap werkt nu ook voor hutten die als relatie zijn ingetekend (id begint met `r`).
- Scripts: `tools/pipeline/nieuwe-hutten/` (`dem.py`, `uit.py`, `route.py`, `voegtoe.py`; werkmap `/tmp/w/nh`).

## Voorstellen en open vragen
- Deze branch bouwt voort op PR 45 en PR 46. Voeg die eerst samen.
- De Bergalm ligt naast de Neureithütte en heeft daarom geen eigen routes.

## Volgende keer
- `alps_extract.py` ook relaties laten lezen, voordat we een ander land doen.
