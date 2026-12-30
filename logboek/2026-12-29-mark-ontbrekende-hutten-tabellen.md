# 2026-12-29 · Mark · Ontbrekende berghutten in Oostenrijk

## Gedaan
- Uitgezocht waarom de Rudolfshütte ontbreekt: die staat in OpenStreetMap als hotel. Ook hutten die als restaurant, pension of vakantiehuis staan, en hutten die als relatie zijn ingetekend (zoals de Oberwalderhütte), sloegen we over.
- Lijst gemaakt van hutten die ontbreken: `tabellen/ontbrekende-hutten-oostenrijk.md`. De zoekscripts staan in `tools/tabellen/ontbrekend/` (werkmap `/tmp/w/mis`).
- Met akkoord van Mark de 26 hutten van groep 1 en 2 in de tabellen gezet (`tools/tabellen/toevoegen.py`), met openingstijd, prijs, reserveren en 21 vrije foto's voor zover te vinden.
- Op de kaart komen ze via een eigen pull request (branch `feature/ontbrekende-hutten`), met 98 routes en 242 beklimmingen.

## Voorstellen en open vragen
- 28 twijfelgevallen (vooral berghotels) en 21 bivakken staan nog in de lijst en zijn niet toegevoegd.
- Nog zonder prijs: Rudolfshütte (alleen met halfpension), Matreier Tauernhaus, Johann-Waller-Hütte, Berghaus Hochschneeberg, Hochkar-Schutzhaus, Waxeneckhaus en Bockhartseehütte.

## Volgende keer
- `tools/pipeline/alps_extract.py` ook relaties laten lezen, voordat we een ander land doen, en meteen naar hotels en restaurants met een hutnaam kijken.
