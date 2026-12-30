# Tirol: vier hutten aangevuld

**Wie:** Victor (met Claude) · **Datum:** 2026-12-30 · **Branch/PR:** `feature/tirol-hutten-invullen`

## Gedaan
- **Armelenhütte:** website (armelenhuette.at), tweede telefoon en mail, online boeken met boekingslink, halfpension ja (prijs op aanvraag), gebied Ötztaler Alpen, type `anders` (privéhut met kamers, geen lager). Opmerking: € 55 met ontbijt geldt vanaf 3 nachten. Er ontbreekt nog een vrije foto.
- **Badener Hütte:** prijs € 18–30 (Matratzenlager, lid tot niet-lid), uit de Hüttentarife 2027 van de Alpenverein Baden. Nu compleet.
- **Gamshütte:** prijs € 18–35 (Matratzenlager), uit de Hüttentarife 2027 van de DAV Sektion Otterfing. Victor had de prijslijst als afbeelding; er is geen link. Nu compleet.
- **Höllensteinhütte:** type `anders`. De prijs blijft leeg, want de site noemt alleen arrangementen met korting ("3 nachten vanaf € 380").
- Tellingen bijgewerkt met `bijwerken.py`. In `info.json` staan alleen deze vier hutten opnieuw.

## Voorstellen en open vragen
- `info.json` loopt achter op de tabellen van #50. Draai je `naar_kaart.py` opnieuw, dan veranderen er 118 hutten: meestal alleen de volgorde van mail en telefoon, en wat extra contactgegevens, maar bij 8 hutten ook het soort hut (berghut of alm wordt "slapen onbekend"). Mark, klopt dat? Dan kan het in een eigen pull request.
- De Badener Hütte-PDF staat op hut-reservation.org. Victor gaf de link; Claude heeft alleen dat ene bestand geopend.

## Besloten
- Victor: Armelenhütte en Höllensteinhütte zijn `anders`. Arrangementsprijzen vullen we niet in als richtprijs.

## Voor de volgende keer
- Verder met de berghutten in Tirol die nog niet compleet zijn, in de invul-app.
