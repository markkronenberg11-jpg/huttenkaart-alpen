# Prijzen die niet over een hut gaan, en verkeerde regio's

**Wie:** Mark (met Claude) · **Datum:** 2026-12-28 · **Branch/PR:** `claude/project-thread-l842dw`, vervolg op #43

## Gedaan
- **8 prijslijsten die niet over een hut gaan** uit `prices.json` gehaald: Heiterwandhütte en Anhalter Hütte (klimhal), Madrisahütte, Waldburgangerhütte, Sesvennahütte en Meranerhütte (abonnement van alpenvereinaktiv), Kögerlalm en Reiterhütte (skipas).
- **212 hutten in de juiste regio** gezet binnen hetzelfde land (#17), bijvoorbeeld 68 hutten in Veneto die onder Trentino-Zuid-Tirol stonden. Ook hier met de grenzen van Eurostat, en de gevallen vlak op een grens met OpenStreetMap.
- `est.json` opnieuw berekend. Vorarlberg en Veneto hebben nu een eigen schatting.
- `tools/correcties.json` en `tools/correcties.py` aangevuld, zodat dit bij nieuwe data goed blijft.

## Voorstellen en open vragen
- Heiterwandhütte en Madrisahütte hebben nu geen richtprijs meer, omdat het onbemande hutten zijn. De andere 6 krijgen de richtprijs van de vereniging of de regio.

## Besloten
- 2026-12-28, Mark: akkoord om dit live te zetten.

## Voor de volgende keer
- De schets opnieuw maken met `tools/schets/build.py`, zodat ook daar de landen, regio's en prijzen kloppen.
