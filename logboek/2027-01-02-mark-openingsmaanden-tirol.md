# Openingsmaanden van hutten in Tirol

**Wie:** Mark (met Claude) · **Datum:** 2027-01-02 · **Branch:** `feature/openingsmaanden`

## Gedaan
- **Gegevens:** van 28 hutten in Tirol de maanden erbij gezocht, op hun eigen website, bij de toerismeregio, op bergwelten.com of op hoehenrausch.de. Nu bekend bij 302 van de 408 bemande hutten (was 274). De bron staat per hut in de tabel; wat we invulden staat in `tools/tabellen/ingevuld/2027-01-02-tirol-openingsmaanden.csv`.
- Alleen ingevuld als de bron het hele jaar duidelijk maakt. Noemt een site alleen het winterseizoen, dan blijft het onbekend, want anders lijkt de hut in de zomer dicht.
- **Steekproef:** 25 hutten die al ingevuld waren vergeleken met hun eigen website. Waar de site data noemt, klopten de maanden op kleine verschillen na. De Alpenrosenhütte stond een maand te lang open (winter tot eind maart, niet april); dat is verbeterd. Bij de Hermann-von-Barth-Hütte en de Stüdlhütte loopt het seizoen in 2027 door tot 2 of 3 oktober; die dagen staan er niet in.
- De Muttekopfhütte gaat volgens de eigen website op 27 mei 2027 weer open; dat staat nu bij de hut.
- **Kaart en schets:** een balkje van 12 maanden per hut. Donkergroen is open, lichtgroen is de eerste of laatste maand van een seizoen, grijs is dicht. Weten we het niet, dan staat er "onbekend". De zin "de meeste hutten zijn open van half juni tot eind september" is weg.
- **Kaart:** een filter "Open in" met een maand, met een vinkje om ook de onbekende hutten te tonen. In de planner kies je wanneer je loopt en zie je welke hutten dan dicht, misschien dicht of onbekend zijn.
- **Schets:** bij "Let op" staat welke hutten dicht zijn in de maand die je kiest.
- Alles werkt ook voor de andere hutten in Oostenrijk waarvan de maanden al in de tabellen stonden.
- Nieuw: `open.js` (gedeeld door kaart en schets), `tools/openingsmaanden/` (zoekt de zinnen over het seizoen; invullen gebeurt na het lezen) en `tools/tests/opentest.js`. `info.json` heeft een nieuw veld `ob`: de bron van de maanden.

## Voorstellen en open vragen
- 106 bemande hutten in Tirol zijn nog onbekend. Dat zijn vooral kleine almen zonder website (#25).
- De Oberissalm staat op haar eigen website en op hoehenrausch.de als gesloten, maar het is niet duidelijk of dat blijvend is. Nog onbekend gelaten.

## Voor de volgende keer
- `open.js` en `ob` toevoegen aan `CLAUDE.md`, in een eigen pull request met akkoord van allebei.
- De rest van Oostenrijk, daarna de andere landen.
