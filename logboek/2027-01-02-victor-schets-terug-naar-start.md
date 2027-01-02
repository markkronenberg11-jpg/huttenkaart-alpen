# Schets: terug naar je auto of de start

**Wie:** Victor (met Claude) · **Datum:** 2027-01-02 · **Branch:** `feature/schets-terug-naar-start`

## Gedaan
- In het tochtpaneel staat bovenaan bij Volgende hut een groene keuze **Terug naar je auto** (als je een parkeerplaats hebt aangegeven) of **Terug naar de start**. Eén klik en je tocht eindigt daar.
- De route over de paden wordt op de achtergrond berekend. De keuze staat er als je hem binnen je langste wandeldag haalt, samen met wat je die dag al loopt ("vandaag samen … uur").
- **Niet door het dal:** de terugweg mag hoogstens 3 km vlak door het dal gaan (`DALMAX`, zoals de eerste en laatste dag in de proef Willekeurige tocht). Dal = stukken met minder dan 8% helling (per 250 m) die 600 m of meer onder het hoogste punt van de terugweg liggen, of minder dan 250 m boven je auto (`dalKm`).
  - Omgekeerde Stubaier Höhenweg met de auto bij Parkplatz Pfurtschell (Neustift): bij de Starkenburger Hütte wel (2:30, 0,5 km dal), bij de Innsbrucker Hütte (4,7 km door het Pinnistal) en de Sulzenauhütte (19 km) niet. De Dresdner Hütte is te ver.
  - Bij 40 Tiroler hutten naar hun eigen parkeerplaats hadden 37 minder dan 3 km dal.
- **Eerste dag:** begin je in het dal (bij een P of een plek op de kaart) en heb je nog nergens geslapen, dan kun je altijd terug naar je auto. Is het langer dan je langste wandeldag of meer dan 3 km door het dal, dan staat dat als waarschuwing bij de keuze.
- Kun je de start al met een standaardroute bereiken, dan staat hij gewoon in de lijst met "(terug naar de start)" en niet twee keer.
- Getest in headless Firefox (via WebDriver BiDi, geen Node).

## Voorstellen en open vragen
- De terugweg gaat nu alleen te voet. Ben je met een lift omhoog gegaan, dan is terug met de lift vaak sneller. De planner kan dat al (de voorstellen "Sneller met de lift").
- De terugweg staat pas op de kaart als je hem kiest.

## Voor de volgende keer
- Eventueel de terugweg ook met de lift laten rekenen.
