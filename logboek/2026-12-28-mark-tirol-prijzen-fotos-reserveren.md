# Tirol: prijzen, foto's en reserveerlinks

**Wie:** Mark (met Claude) · **Datum:** 2026-12-28 · **Branch/PR:** `feature/tirol-prijzen-fotos-reserveren` (nog geen pull request). Deze branch bouwt voort op `claude/project-thread-dxnfz3`, dus voeg die eerst samen.

## Gedaan
- Tweede ronde voor de 417 bewaarde hutten in Tirol, nu ook bij de Alpenverein-secties, op boekingssites en in prijslijsten die als PDF of afbeelding op een website staan.
- **Prijzen:** 35 erbij, nu 148. Oude prijslijsten (Kalser Tauernhaus 2019, Otto-Mayr-Hütte 2022) staan erbij als opmerking.
- **Reserveerlinks:** 34 erbij, nu 131. Nieuwe kolom **Reserveren via**: online boeken, aanvraagformulier, e-mail of telefoon.
- **Foto's:** 28 bewaarde hutten en 1 bivak erbij, met maker en licentie in `tabellen/fotos/AT-Tirol.csv`. Alle foto's zijn bekeken. Ze staan nog niet op de site.
- Hersteld: de reserveerlinks van de Erlanger Hütte en de Reuttener Hütte wezen naar een andere hut.
- Compleet in Tirol: 113 hutten (was 84).
- Nieuwe scripts in `tools/tabellen/`: `render.js` (websites lezen met een echte browser) en `fotozoek.py` (foto's zoeken op Wikimedia Commons). Wat is ingevuld staat in `tools/tabellen/ingevuld/`.
- De site, `huts.json`, `prices.json` en de schets zijn niet aangeraakt.

## Voorstellen en open vragen
- De 29 foto's op de site zetten (aparte wijziging).

## Voor de volgende keer
- 26 bewaarde hutten missen alleen nog de prijs: navragen bij de hut (filter in `AT-Tirol.csv` op Ontbreekt = prijs).
- 186 bewaarde hutten hebben nog geen foto. Op Wikimedia Commons is niets bruikbaars gevonden; een eigen foto of toestemming van de hut is dan nodig.
- Defreggerhaus, Edmund-Graf-Hütte en Wiener-Neustädter-Hütte: alleen de ledenprijs is bekend.
