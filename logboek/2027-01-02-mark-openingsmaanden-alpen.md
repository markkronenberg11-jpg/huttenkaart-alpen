# Openingsmaanden van berghutten in de rest van de Alpen

**Wie:** Mark (met Claude) · **Datum:** 2027-01-02 · **Branch:** `feature/openingsmaanden` (zelfde pull request als Tirol)

## Gedaan
- Van 720 hutten buiten Tirol de maanden opgezocht: op de eigen website, in huttengidsen (bergwelten.com, hoehenrausch.de, capanneti.ch) en in officiële lijsten (Valle d'Aosta, Provence-Alpes-Côte d'Azur, Lombardije). De bron staat per hut in de tabel.
- Maanden die al uit OpenStreetMap in de tabellen stonden, nagekeken op de website van de hut: 64 bevestigd of verbeterd. Van die 64 klopten er 28 niet helemaal, vaak omdat een seizoen miste. De maanden die we niet konden nakijken staan nog wel in de tabel, maar niet op de kaart. Daar staat "onbekend".
- Stand van de berghutten met maanden op de kaart: Oostenrijk 359 van 375, Italië 308 van 1044, Zwitserland 219 van 354, Frankrijk 153 van 283, Duitsland 75 van 131, Slovenië 18 van 144, Liechtenstein 2 van 2. Samen 1134 van 2333. In Duitsland, Slovenië en Liechtenstein telt alles mee wat geen bivak is, want daar is het soort hut nog niet nagekeken.
- **Steekproef:** 222 hutten vergeleken met een tweede bron. 137 gelijk, 64 schelen één maand aan de rand van het seizoen, 21 schelen meer. Bij die 21 mist meestal de gids het winterseizoen of is de eigen website nieuwer; dan volgen we de eigen website.
- Alleen ingevuld als de bron het hele jaar duidelijk maakt. Alleen een winterseizoen genoemd, of een twijfelachtige periode: onbekend.
- "Nagekeken op" blijft leeg bij hutten buiten Oostenrijk, want prijs en contact zijn niet nagekeken.
- Nieuw: `tools/openingsmaanden/haal.py` (websites ophalen), `maanden.py` (periodes in de tekst vinden), `zet.py` (in de tabellen zetten) en `tabellen/openingsmaanden-overig.csv` (hutten die nog in geen tabel staan). `naar_kaart.py` neemt van de andere landen alleen de maanden mee.

## Voorstellen en open vragen
- Vooral in Italië en Slovenië is veel onbekend. Veel van die hutten hebben geen website, of de site noemt geen maanden. De hutten zelf vragen levert daar het meest op.
- refuges.info hebben we niet gebruikt, want die site staat automatisch uitlezen niet toe.

## Voor de volgende keer
- 33 hutsites, bijna allemaal Italiaans, waren niet te bereiken; later opnieuw proberen.
- De almen.
