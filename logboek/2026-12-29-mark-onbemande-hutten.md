# Onbemande hutten apart in de tabellen

**Wie:** Mark (met Claude) · **Datum:** 2026-12-29 · **Branch/PR:** `feature/karinthie-hutten` (nog geen pull request)

## Gedaan
- In alle tabellen heet `onbewaard` nu `onbemand`. Dat zijn 1497 hutten, waarvan 21 buiten de vier landen.
- 40 daarvan stonden nog als bewaard: 21 zijn volgens de Alpenverein een Selbstversorgerhütte, de andere 19 blijken onbemand uit hun naam, hun website of de seizoenslijst. De lijst met reden staat in `tools/tabellen/ingevuld/2026-12-29-onbemand.csv`.
- Onbemande hutten blijven in de tabel staan met status `telt niet mee`. Het overzicht en `provincies.csv` tellen alleen nog bewaarde hutten; het aantal onbemande staat er los naast.
- `bijwerken.py` zet `onbewaard` uit een oudere branch vanzelf om naar `onbemand`.

## Besluiten
- Mark: onbemande hutten tellen niet meer mee en worden vanaf nu niet meer aangevuld.

## Voor de volgende keer
- Deze branch bevat ook alles van de tabellen-, Tirol- en Salzburg-branch. Werk hierin verder, want op die oudere branches staat de oude indeling nog.
- Buiten Oostenrijk komt het label vooral uit OpenStreetMap. Bij het aanvullen van een provincie eerst nagaan welke hutten onbemand zijn.
