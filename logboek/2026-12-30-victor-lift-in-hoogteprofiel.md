# 2026-12-30 · Victor · Lift in het hoogteprofiel van de echte kaart

## Wat gedaan

- Het hoogteprofiel van de tocht in `index.html` (`drawProf`) laat een lift nu zien zoals de schets: een lichtblauw vlak, een gestippelde kabel van station naar station, en de tekst "Lift" of "Lift: naam (soort)".
- `drawProf(p, lf)` krijgt de liften als `[van km, tot km, naam]`. `renderTour` haalt ze uit de etappes met `^` (met de lift).
- De lift telt niet mee in km en hoogtemeters, net als eerst. Alleen de rijtijd telt mee.
- **Getest:** Neustift → Elferhütte met de Panoramabahn Elfer geeft 1 dag, 1,7 km, 194 m stijgen en 1:05 uur. Het profiel laat de lift zien.

## Voorstellen en open vragen

- —

## Besluiten

- Victor wilde de lift duidelijk in het hoogteprofiel, in de schets (#64) en op de echte kaart.
