# Verkeerde prijslijsten en landen hersteld

**Wie:** Mark (met Claude) · **Datum:** 2026-12-28 · **Branch/PR:** `claude/project-thread-l842dw`

## Gedaan
- **Land en regio van 271 hutten bij een landsgrens** in `huts.json` hersteld (#17). Nagekeken met de grenzen van Eurostat, en de gevallen vlak op de grens met OpenStreetMap. `c` kan nu ook `DE`, `SI` en `LI` zijn, met als regio Beieren, Slovenië en Liechtenstein. Nieuw is ook de regio Ligurië.
- **11 prijslijsten die bij een andere hut horen** uit `prices.json` gehaald. Van de lijst uit `tabellen/` klopten er 10. Chalet du Drizon blijft staan: die bron gaat wel over de hut zelf. Rifugio Gana Rossa is erbij gekomen: die toonde de prijzen van Capanna Prodör.
- `est.json` opnieuw berekend met `region_est.py`, omdat hutten van regio wisselden.
- De correcties staan in `tools/correcties.json`. `build_data3.py` en `prices_extract.py` passen ze zelf toe met `tools/correcties.py`, zodat de fouten niet terugkomen.

## Voorstellen en open vragen
- 35 hutten hebben nu geen richtprijs meer, vooral in Slovenië en Beieren. Ze kregen eerst een schatting van een ander land, en voor hun eigen land zijn er te weinig prijslijsten.
- 8 hutten tonen een prijslijst die niet over een hut gaat: Heiterwandhütte en Anhalter Hütte (klimhal), Madrisahütte, Waldburgangerhütte, Sesvennahütte en Meranerhütte (abonnement van alpenvereinaktiv), Kögerlalm en Reiterhütte (skipas). Nog niet aangepast.
- Ongeveer 200 hutten staan in het goede land maar in de verkeerde regio, bijvoorbeeld 62 hutten in Veneto onder Trentino-Zuid-Tirol. Nog niet aangepast.
- De website van Chalet d'Aigue Faru in `huts.json` wijst naar Chalet du Drizon (fout in OpenStreetMap).
- De schets (`schets/data.json`) heeft nog de oude landen en de oude prijs van de Stuttgarter Hütte, tot `tools/schets/build.py` opnieuw draait.
- `CLAUDE.md` noemt bij `c` alleen AT/CH/IT/FR; aanvullen in een eigen pull request.

## Besloten
- 2026-12-28, Mark: de verkeerde prijslijsten en landen op de site herstellen.

## Voor de volgende keer
- De 8 prijslijsten die niet over een hut gaan en de verkeerde regio's binnen een land.
