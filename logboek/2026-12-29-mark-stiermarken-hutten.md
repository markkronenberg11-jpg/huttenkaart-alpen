# Stiermarken: openingstijden, prijzen, reserveren, slapen en foto's

**Wie:** Mark (met Claude) · **Datum:** 2026-12-29 · **Branch/PR:** `feature/hutten-tabellen` (nog geen pull request)

## Gedaan
- 120 hutten nagelopen op hun eigen website, bij de Alpenverein, Naturfreunde, Bergwelten, steiermark.com en Schladming-Dachstein.
- Er tellen nu 212 hutten mee (was 221): 7 hebben volgens een bron geen slaapplaats en 2 zijn onbemand. De reden staat bij de opmerking.
- Bekend: open 91 (was 23), overnachtingsprijs 34 (was 2), reserveren 112 (was 52), foto 67 (was 60). Compleet: 28 (was 1).
- Berghutten: 26 van de 76 compleet.
- **Foto's:** 10 erbij, met maker en licentie in `tabellen/fotos/AT-Stiermarken.csv`, allemaal bekeken. Ze staan nog niet op de site. Voor ongeveer 75 vooral kleine almen is nog niet op Wikimedia gezocht, want Wikimedia remt af.
- **Controle:** alle 34 prijzen staan op de pagina die als bron is genoemd. Bij de hutten met de Alpenverein-prijslijst van 2027 is de prijs voor niet-leden de ledenprijs plus de toeslag van € 12.
- De site, `huts.json`, `prices.json` en de schets zijn niet aangeraakt. Wat is ingevuld staat in `tools/tabellen/ingevuld/`.

## Voorstellen en open vragen
- **Greimhütte:** greimhuette.at toont nu gokreclame. In de tabel is de link weg, maar in `huts.json` staat hij nog, dus op de site ook.
- Gesloten: Hauereckschutzhütte (zoekt pachter), Reichensteinhütte (nieuwbouw) en Schneealpenhaus (verbouwing, heel 2026). Volgend seizoen nakijken.
- Oude of ongedateerde prijzen: de drie hutten van de Preintaler (Golling, Hans-Wödl, Preintaler) en het Schutzhaus auf der Gaaler Höhe.
- Bergwelten is gebruikt voor hutten zonder eigen gegevens. Die seizoenen kunnen ouder zijn.

## Voor de volgende keer
- Bij 27 hutten ontbreekt alleen de prijs: zoek in de tabel op "prijs" in de kolom Ontbreekt.
- Bij 112 hutten is niet bekend of je er kunt slapen. Van 79 daarvan is verder ook niets bekend; dat zijn vooral kleine almen.
- De volgende provincie kiezen.
