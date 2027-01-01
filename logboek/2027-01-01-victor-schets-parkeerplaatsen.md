# Schets: parkeerplaatsen zoals op de echte kaart

**Wie:** Victor (met Claude) · **Datum:** 2027-01-01 · **Branch/PR:** `feature/schets-parkeerplaatsen`

## Gedaan
- Nagekeken wat er sinds de vorige bijwerking (#64) op de echte kaart veranderd is:
  - **Parkeerplaatsen (#63):** nu ook in de schets, zie hieronder.
  - **Ontbrekende toppen en skilijnen (#66):** niet nodig. De schets laat geen toppen of beklimmingen uit `peaks.json` en `climbs.json` zien, alleen de namen van toppen op de achtergrondkaart.
  - **Kaartstijl:** die is niet veranderd, dus `schets/stijl.js` blijft gelijk.
- **Parkeerplaatsen in de schets (`schets/index.html`):**
  - Ze staan als dezelfde blauwe P op de kaart als op de echte kaart. Vanaf zoom 11 zie je de plekken bij een huttenroute, vanaf zoom 13 allemaal.
  - `../parking.json` wordt pas opgehaald als je inzoomt (vanaf zoom 10,8), net als op de echte kaart.
  - **Met de muis op een P:** pop-up met naam, gratis of betaald, en het aantal plekken.
  - **Klik op een P zonder open tocht:** de pop-up boven de kaart toont de naam en "Parkeerplaats: gratis" (of betaald, of kosten onbekend), met de knop **Tocht vanaf hier**.
  - **Klik op een P met een open tocht:** de tocht loopt over de paden naar die parkeerplaats, zoals bij elke andere plek.
  - **Parkeerplaats aangeven** (bij een eigen tocht): klik je op een P, dan komt de parkeerplaats precies daar.
  - **Bij Filters → Verder:** schakelaar "Parkeerplaatsen op de kaart" (staat standaard aan). "Alle filters wissen" verandert hem niet, omdat het een weergave is en geen filter.
  - **In de legenda:** "P parkeren".
  - De eigen `schets/parkeren.json` (snelste plek per hut, voor de tochten en het filter "Alleen met parkeerplek in de buurt") is niet veranderd.
- **Getest in headless Firefox, op de computer (1360 × 850) en in telefoonformaat (390 × 844):**
  - `parking.json` wordt niet geladen bij de start.
  - Bij Neustift staan er P's op zoom 11,5 en zoom 14.
  - De pop-up met de muis werkt.
  - Een klik op een P geeft "Tocht vanaf hier" en de tocht begint daar.
  - De schakelaar zet de P's uit en weer aan.
  - Geen fouten in de console.

## Voorstellen en open vragen
- —

## Besloten
- —

## Voor de volgende keer
- Komen toppen en beklimmingen ooit in de schets, neem dan ook de skilijnen en "pad stopt voor de top" van #66 over.
