# Karinthië: openingstijden, prijzen, reserveren en foto's

**Wie:** Mark (met Claude) · **Datum:** 2026-12-29 · **Branch/PR:** `feature/karinthie-hutten` (nog geen pull request). Deze branch bouwt voort op `feature/salzburg-hutten`, dus voeg die eerst samen.

## Gedaan
- Beide rondes voor de 172 bewaarde hutten in Karinthië: de websites van de hutten, Alpenverein-secties, Bergwelten, toerismesites en prijslijsten in PDF's en afbeeldingen. 73 hutten zijn aangevuld.
- Van de bewaarde hutten nu bekend: open 68 (was 7), overnachtingsprijs 32 (was 0), reserveren 86 (was 42), foto 60 (was 44). Compleet: 26 (was 0).
- **Foto's:** 16 bewaarde hutten en 2 onbewaarde erbij, met maker en licentie in `tabellen/fotos/AT-Karinthie.csv`. Alle foto's zijn bekeken. Ze staan nog niet op de site.
- **Controle:** alle 32 prijzen vergeleken met de bron. Bij zes hutten noemt de bron alleen de ledenprijs en een toeslag van € 12; de prijs voor niet-leden is daaruit berekend.
- De site, `huts.json`, `prices.json` en de schets zijn niet aangeraakt. Wat is ingevuld staat in `tools/tabellen/ingevuld/`.

## Voorstellen en open vragen
- Vier hutten zijn volgens hun eigen site dicht: Alter Pocher, Eisenkappler Hütte, Obere Frondell-Alm en Walderhütte. Volgend seizoen opnieuw nakijken.
- De prijzen van de Duisburger Hütte zijn van 2022; die van de Feldnerhütte, Salzkofelhütte, Neue Bonner Hütte en Wangenitzseehütte van 2025.
- Bergwelten is gebruikt voor hutten zonder eigen gegevens. Die seizoenen kunnen ouder zijn.

## Voor de volgende keer
- Alleen de prijs ontbreekt nog bij 17 open hutten: zoek in de tabel op "prijs" in de kolom Ontbreekt.
- 113 van de 172 bewaarde hutten hebben geen website in onze gegevens; daar is weinig over te vinden.
- De volgende provincie kiezen.
