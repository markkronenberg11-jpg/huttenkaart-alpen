# Schets: duidelijker wat je op de kaart kunt aanklikken

**Wie:** Victor (met Claude) · **Datum:** 2027-01-02 · **Branch:** `feature/schets-kaart-ux`

## Gedaan
- **Hutnamen pas vanaf zoom 11.5** (was 10.5), zodat de kaart uitgezoomd rustiger is. Hutten in je tocht, keuzes en een aangeklikte hut krijgen altijd een naam.
- **Geen kringen meer om de toppen.** Het ▲ en de naam komen van de achtergrondkaart; de laag `tops` is onzichtbaar en alleen nog om te klikken.
- **Hover:** een hut wordt donkerder en groter en krijgt zijn naam, een top krijgt een donkere kring, de cursor wordt een handje. Hover en klik gebruiken dezelfde regel (`hutAt`).
  - Een top reageert alleen als de achtergrondkaart zijn ▲ echt tekent, en alleen vlak bij het ▲ (10 px), niet boven de naam. Verborgen toppen (te druk bij die zoom) reageren niet.
  - Schuift of zoomt de kaart onder de muis, dan gaat de hover weg.
- **Gletsjer:** bij hover kleurt de gletsjer zelf blauw, zodat je ziet waar de pop-up over gaat. De tegels knippen een gletsjer in stukken zonder id; we nemen het stuk onder de muis plus de aangrenzende stukken met dezelfde naam en hetzelfde jaar, elk geknipt op de rand van zijn tegel (anders donkere banen waar tegels overlappen).
- **Plannen:** keuzes naar een volgende hut zijn gestippeld, je tocht is doorgetrokken met een donkere rand. Boven de lijst staat een kleine legenda. Wijs je een keuze aan op de kaart, dan wordt hij doorgetrokken en dikker, licht de hut aan het eind op (ook in de lijst) en zegt een pop-up waar hij heen gaat. Klikken op de gestippelde lijn gaat die kant op.
- **Lift als keuze op de kaart:** is een etappe in je tocht met een lift minstens een kwartier sneller, dan staat die weg op de kaart: lopen gestippeld in de kleur van de moeilijkheid, de lift als donkere kabel met witte stippen, en een label "met de lift, … sneller". Aanwijzen laat hem oplichten (ook het voorstel in het paneel), klikken neemt de lift. Niet blauw, want blauw is T5.
- Getest in headless Firefox met echte muisbewegingen en klikken.

## Voorstellen en open vragen
- Keuzes "verder weg, langs een hut" staan alleen op de kaart als je ze in de lijst aanwijst, zoals eerst.
- Gaat een keuze precies over je eigen route terug, dan wint je route (die kun je slepen); kies hem dan in de lijst.
- De lift wordt alleen voorgesteld voor etappes die al in je tocht staan, niet voor de gestippelde keuzes. Kan wel, het liefst pas bij aanwijzen (anders rekent hij alles twee keer).
- Bij zoom 12 tekent de achtergrondkaart niet alle toppen; die zie je pas een stap verder ingezoomd.
- Tijdens het testen gaf OpenFreeMap (`tiles.openfreemap.org/planet`) in de browser af en toe een netwerkfout, ook op de live site. Dan werkt rekenen over de paden niet. Vermoedelijk tijdelijk (veel testen vanaf één adres).

## Voor de volgende keer
- Zien of OpenFreeMap weer gewoon antwoordt.
