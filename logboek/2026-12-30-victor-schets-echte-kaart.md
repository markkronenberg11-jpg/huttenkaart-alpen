# Schets: dezelfde kaart en dezelfde hutdata als de echte site

**Wie:** Victor (met Claude) · **Datum:** 2026-12-30 · **Branch/PR:** `feature/schets-echte-kaart`

## Gedaan
- De kaart in `schets/` (de tab Kaart en het kaartje in het tochtoverzicht) gebruikt nu MapLibre met dezelfde stijl als de echte kaart. Die stijl heeft OpenFreeMap als ondergrond, reliëf en hoogtelijnen van Mapterhorn, en de eigen paden, liften en gletsjers uit `o/`. Eerst waren dit vooraf gemaakte plaatjes (`schets/kaart/*.webp`), alleen van de gebieden van de tochten. De blauwe UI is niet veranderd.
- `schets/stijl.js` is een kopie van de kaartstijl uit `index.html`, zonder luchtfoto en hellingskaart. Verander je de stijl van de echte kaart, neem het dan ook hier over.
- Routes zijn kaartlagen zoals op de echte kaart (kleur per T, witte rand, gletsjer en klettersteig). Filters en het dimmen tijdens het plannen lopen via feature-state. Hutten, de tocht, kandidaten, activiteiten en de parkeerplaats tekent de schets nog steeds zelf, op een canvas boven de kaart. Ze hebben wel het hutpictogram en de namen van de echte kaart: rood, grijs voor bivak en onbemand, namen vanaf z10.5, uitgezoomd zonder overlap.
- De schets laadt nu ook de echte data: `../huts.json`, `../routes.json`, `../info.json` en `../est.json` (functie `echt()` in `schets/index.html`).
  - Alle 5160 hutten staan op de kaart. Het waren er 472.
  - Er zijn 6332 routes. Het waren er 843; routes naar bivakken tellen niet mee, net als eerst.
  - Website, telefoon, e-mail, beheerder en openingstijden komen uit `huts.json` en `info.json`, dus met de verbeterde links uit #56.
  - Een prijs uit de tabellen (`info.json`, bijvoorbeeld "€ 15–27") gaat voor op de richtprijs.
  - Foto's komen uit `../img/`.
- Hutten en routes van de schets houden hun volgnummer en de nieuwe komen erachter. Zo blijven opgeslagen eigen tochten (in localStorage) kloppen.
- Op de kaartpagina zijn de panelen nu altijd licht, ook als de computer in donkere modus staat. Donkerblauwe panelen op de lichte kaart vond Victor lelijk. Op de andere pagina's werkt de donkere modus zoals eerst.
- Getest in headless Firefox: kaart laden, inzoomen, op een hut klikken, een tocht beginnen en etappes toevoegen, filters (T2, rest grijs/verbergen) en het tochtoverzicht.

## Voorstellen en open vragen
- `schets/kaart/` (19 plaatjes) en `bb`/`dots` in `schets/data.json` worden niet meer gebruikt. Mogen ze weg? `tools/schets/build.py` maakt ze nog; dat script heeft bestanden in `/tmp/w/schets` nodig die op deze computer niet staan.
- De schets heeft nu bestanden uit de hoofdmap nodig (`../maplibre-gl.js`, `../o/`, `../huts.json`, …). Hij werkt dus alleen binnen de site (`/schets/`), niet als losse pagina.
- De schets laadt nu ook `routes.json` (11 MB), net als de echte kaart. Het eerste scherm van de schets komt daardoor later.
- Hutten waar je volgens de tabellen niet kunt slapen (soort z/g) staan op de kaart als gewone hut. In de data heten ze `ns`, maar het hutpaneel laat het nog niet zien.
- Komen er nieuwe routes bij in `routes.json`, dan schuiven de volgnummers van de toegevoegde routes op. Een opgeslagen eigen tocht over zo'n route wordt dan afgekapt.

## Voor de volgende keer
- Testen op telefoon (slepen en knijpen gaat nu via MapLibre).
- Besluiten wat er met `schets/kaart/` en `build.py` gebeurt.

## Opgeruimd

- Victor gaf toestemming om de 19 webp's in `schets/kaart/` te verwijderen. De schets gebruikt nu MapLibre.
- De branches `fix/routes-buurhutten` en `feature/schets-echte-kaart` zijn verwijderd, ook met toestemming van Victor. Ze waren samengevoegd in #58 en #59.
