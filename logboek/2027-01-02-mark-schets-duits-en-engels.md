# Schets in het Duits en Engels

**Wie:** Mark (met Claude) · **Datum:** 2027-01-02 · **Branch:** `feature/schets-talen`

## Gedaan
- Bovenin de schets staat op elke tab een vlaggetje. Klik erop voor Nederlands, Duits of Engels. De keuze blijft bewaard in de browser (`schets-taal`).
- `schets/teksten.js`: alle vertalingen, één regel per tekst (`Nederlands | Duits | Engels`). `schets/taal.js`: het vlaggetje en de vertaler.
- `schets/index.html` blijft gewoon Nederlands: de vertaler zet de tekst om op het moment dat hij op de pagina komt. Zo zitten we elkaar niet in de weg. In het Nederlands doet hij niets.
- **Nieuwe tekst toevoegen:** schrijf hem in het Nederlands en zet een regel in `teksten.js`. Zonder regel blijft hij Nederlands. Alleen tekst op het canvas, in `confirm`/`prompt` en in een GPX gaat in de code door `taal('…')`.
- Getallen en datums volgen de taal (ook in `weer.js`; op de echte kaart verandert er niets).
- `tools/tests/taaltest.js` laat zien welke teksten nog geen vertaling hebben.

## Voorstellen en open vragen
- In `CLAUDE.md` staat nog dat alle tekst Nederlands is. Dat moet in een eigen pull request, met akkoord van allebei.
- De vertalingen zijn door Claude gemaakt en nog niet nagelezen door iemand die Duits of Engels als moedertaal heeft.
- Op een telefoon valt de knop "Mijn tochten" over het kruisje van een open filterpaneel. Dat was al zo, ook in het Nederlands.

## Voor de volgende keer
- Namen op de achtergrondkaart blijven in de taal van het land. Prijslijsten en namen van hutten vertalen we niet.
