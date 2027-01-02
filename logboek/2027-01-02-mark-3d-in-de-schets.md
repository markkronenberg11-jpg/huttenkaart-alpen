# 3D in de schets

**Wie:** Mark (met Claude) · **Datum:** 2027-01-02 · **Branch:** `feature/schets-3d`

## Gedaan
- Bij **Kaartlagen** staat nu ook **3D**. De kaart kantelt en je ziet de bergen in reliëf, ook samen met luchtfoto en hellingen.
- Draaien en kantelen: slepen met de rechtermuisknop, of met twee vingers. Een kompas boven de kaartlagen zet het noorden weer boven.
- Hutten, namen en je tocht liggen op het terrein. Hutten achter een berg verdwijnen; hutten van je tocht en keuzes blijven lichter zichtbaar. Aanklikken, plannen en de lijn slepen werken zoals in 2D.
- 3D begint altijd uit, zodat de kaart even snel opent als eerst.
- De code staat in `schets/drie-d.js`. In 2D doet dat bestand niets.

## Snelheid
Gemeten in een browser zonder videokaart (800 × 600, Stubai), dus alleen de verhouding telt:

| | Tijd per beeld bij draaien |
|---|---|
| Labels tussen de lijnen, zoals in 2D | 1981 ms |
| Labels bovenaan, verre tegels zoals standaard | 891 ms |
| Labels bovenaan, verre tegels grover (zo staat het nu) | 491 ms |

- MapLibre legt vlakken en lijnen als texturen over het terrein, één set per groep lagen. Labels ertussen gaven drie groepen; in 3D staan ze nu bovenaan en is het er één. Bij het uitzetten gaat de oude volgorde terug.
- Lijnen gaan alleen opnieuw naar de kaart als er iets aan verandert. Hoogtes worden per punt bewaard.
- Hapert het toch, dan wordt de kaart na de beweging iets minder scherp getekend.
- Niet gemeten op een echte telefoon of laptop.

## Voorstellen en open vragen
- De echte kaart (`index.html`) heeft ook 3D, met labels tussen de lijnen. Dezelfde volgorde en grovere verre tegels zouden daar waarschijnlijk ook schelen.

## Besloten
- —

## Voor de volgende keer
- Uitproberen op een telefoon.

Controle: `node tools/tests/drietest.js`.
