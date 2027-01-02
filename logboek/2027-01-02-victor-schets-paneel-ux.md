# Schets: het paneel om een tocht te maken

**Wie:** Victor (met Claude) · **Datum:** 2027-01-02 · **Branch:** `feature/schets-paneel-ux`

## Gedaan

Alles in `schets/`, behalve de twee aanpassingen in `router.js` (zie onder).

- **Kop en cijfers:**
  - De kop "‹ Mijn tochten" is de knop terug; de link onderaan is weg.
  - De naam van je tocht staat in de kop.
  - Bovenaan staan vijf vakjes: Dag(en), Afstand, Looptijd (op een half uur), Stijgen (op 100 m) en Moeilijkheid. De prijs staat er niet meer.
  - Het weer staat niet meer in het paneel terwijl je plant.
- **Laatste etappe:**
  - Van → naar, de cijfers, een klein hoogteprofiel over de volle breedte en "↶ Etappe weghalen".
  - Is de lift sneller, dan staat er een schakelaar **Te voet | Met de lift**. Je kunt terug naar te voet, ook na herladen: de etappe te voet wordt bewaard in het eerste stuk (`leg.lu`).
  - Er is een schakelaar **Niet slapen, doorlopen** voor de hut waar de etappe begint.
- **Volgende hut:**
  - De vijf dichtstbijzijnde hutten, ook die je via een andere hut bereikt, en een regel dat je andere hutten op de kaart kiest.
  - Kun je direct teruglopen naar je auto, dan staat die keuze bovenaan op de plek van de vijfde hut.
  - "Dag voor dag" en "Heen en terug" zijn verborgen met `OUDV=false`; de code staat er nog.
- **Parkeerplaats:** een rij met de knop Aangeven/Wijzigen/Weghalen. Verzet je de parkeerplaats, dan verschuiven het begin en het eind van je tocht mee (als die bij de auto liggen).
- **Per dag** (knop onder de cijfers), een overzicht met per dag:
  - de cijfers en een hoogteprofiel
  - de lift als die sneller is, met dezelfde schakelaar als bij Laatste etappe
  - de schakelaar doorlopen
  - knopjes voor de hutten waar je doorloopt, om er toch te slapen
- **Terug naar je auto** (knop onder de hutten), twee kaarten:
  - Lopen, met een knop om zo terug te lopen.
  - Bus, met In/Uit/Lopen, een link naar de reisplanner en **Met de bus terug**. De busrit wordt dan een etappe: groen op de kaart en groen in het hoogteprofiel, zoals een lift (segmentcode `60` in `s`).
  - Waar je uitstapt, kies je op de kaart; de lijst met haltes is weg.
- **Verder:**
  - Alleen Opslaan en Weggooien staan in een vaste balk onderaan; de kop van het paneel blijft staan bij scrollen.
  - Tocht verwijderen vraagt het in het paneel in plaats van met `confirm()`, dat op mobiel slecht werkt.
  - Een buslijn over een rotonde volgt alleen het stuk dat de bus rijdt.
  - Het stuk lopen van de bus naar je auto gebruikt ook voetpaden.

## Voor Mark: `router.js` (gedeeld met de echte kaart)

- `knoop()`: losse uiteinden van paden binnen 10 m van een ander pad of een weg worden verbonden. Zo'n uiteinde was eerst een doodlopend stuk; nu loopt de route erdoor. De Stubai-testroute werd 0,7 km langer, omdat hij nu een pad verkiest boven de weg. Per route kost het ongeveer 30–40 ms extra.
- `wegen14()`: alleen met de optie `weg` (die gebruikt alleen de schets). De wegen van OpenFreeMap komen dan uit de z14-tegels, en van `path` alleen voetpaden, fietspaden, trappen en voetgangersgebied. Dat lost de grote lus bij de Elferbahn op.

## Voorstellen en open vragen

- Het stuk van de parkeerplaats naar een hut als begin is nog een rechte stippellijn, geen echte route.
- Bij Laatste etappe zie je niet meer in welke hut je niet slaapt: de naam staat alleen in de tooltip, en op een telefoon is er geen tooltip.

## Voor de volgende keer

- "Dag voor dag" en "Heen en terug" (`OUDV`) weer een plek geven, of de code weghalen als Per dag genoeg is.
