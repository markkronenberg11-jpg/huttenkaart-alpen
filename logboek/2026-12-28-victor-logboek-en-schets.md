# Logboek opgezet, schets (#30) bijgewerkt

**Wie:** Victor (met Claude) · **Datum:** 2026-12-28 · **Branch/PR:** `feature/logboek`, en commit op `claude/project-thread-22qlk9` (#30)

## Gedaan
- Logboek opgezet: `logboek/` (één bestand per sessie, sjabloon in `logboek/README.md`) en `tools/recap.sh` om bij te praten.
- Schets (#30): Rethink Sans staat nu lokaal in `schets/fonts/` (met OFL-licentie) in plaats van via Google Fonts. Reden: geen verbinding met Google per bezoeker (privacy, AVG), werkt straks ook offline (#4), en ziet er op elk systeem hetzelfde uit.
- Schets (#30): per ongeluk meegekomen `tools/schets/__pycache__/` verwijderd, `.gitignore` toegevoegd.

## Voorstellen en open vragen
- Mark is nu niet met de schets bezig; Victor werkt verder aan #30 als proof of concept. Mark, laat het weten als je er weer in wilt.
- De huidige site (`index.html`) haalt Barlow ook nog van Google Fonts. Voorstel: ook lokaal zetten, in een eigen pull request.
- Voorstel: in `CLAUDE.md` vastleggen dat Claude bij het begin van een sessie `tools/recap.sh` draait en aan het eind een logboekbestand schrijft (eigen pull request, akkoord van allebei nodig).
- Nog te besluiten (uit #30): hoe de schets prijslijst, richtprijs en schatting uit elkaar houdt.

## Besloten
- —

## Voor de volgende keer
- Volgende stap voor de schets kiezen: echte kaart (MapLibre), meer tochten uit `routes.json`, zelf een tocht maken, of de prijssoorten.
