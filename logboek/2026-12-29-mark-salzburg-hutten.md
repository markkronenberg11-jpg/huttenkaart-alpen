# Salzburg: openingstijden, prijzen, reserveren en foto's

**Wie:** Mark (met Claude) · **Datum:** 2026-12-29 · **Branch/PR:** `feature/salzburg-hutten` (nog geen pull request). Deze branch bouwt voort op `feature/tirol-prijzen-fotos-reserveren`, dus voeg die eerst samen.

## Gedaan
- Beide rondes voor de 365 bewaarde hutten in Salzburg: eerst de websites van de hutten, daarna Alpenverein-secties, boekingssites, regionale sites en prijslijsten in PDF's en afbeeldingen.
- Van de bewaarde hutten nu bekend: open 66 (was 14), overnachtingsprijs 46 (was 4), reserveren 152 (was 129), foto 115 (was 60). Compleet: 31 (was 0).
- **Foto's:** 55 bewaarde hutten en 1 bivak erbij, met maker en licentie in `tabellen/fotos/AT-Salzburg.csv`. Alle foto's zijn bekeken. Ze staan nog niet op de site.
- **Controle:** de prijzen van Tirol, Vorarlberg en Salzburg vergeleken met wat zichtbaar op de website staat. De Seespitzhütte in Tirol had een verborgen, oude prijslijst; die prijs is weggehaald (ook op de Tirol-branch).
- De site, `huts.json`, `prices.json` en de schets zijn niet aangeraakt. Wat is ingevuld staat in `tools/tabellen/ingevuld/`.

## Voorstellen en open vragen
- Carl-von-Stahl-Haus: de hut noemt € 15–27 voor 2027, de Alpenverein Salzburg € 18–30. Navragen.

## Voor de volgende keer
- Alleen de prijs ontbreekt nog bij 7 hutten: Breitenebenalm, Erichhütte, Leopold-Happisch-Haus, Neue Thüringer Hütte, Niedersachsenhaus, Radstädterhütte en Warnsdorfer Hütte.
- 216 van de 365 bewaarde hutten hebben geen website in onze gegevens; daar is weinig over te vinden.
- De volgende provincie kiezen.
