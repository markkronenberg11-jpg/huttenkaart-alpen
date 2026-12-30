# 2026-12-29 · Mark · Tirol: hutten in categorieën

## Gedaan
- Nieuwe kolom `Categorie` in alle huttentabellen, tot nu toe alleen in Tirol ingevuld (467 hutten): berghut 183, alm met slaapplaats 43, alm zonder slaapplaats 20, onbemand 69, slapen onbekend 138, anders 14.
- Het overzicht in `tabellen/README.md` toont per ingedeelde provincie de aantallen per categorie. `bijwerken.py` controleert of Categorie bij Type past.
- Ingedeeld op naam, bron en slaapplaats (`tools/tabellen/ingevuld/2026-12-29-tirol-categorie.csv`). Alleen "alm met slaapplaats" als een bron een slaapplaats noemt.
- "slapen onbekend" is meer dan de 63 van eerder: toen telden alleen hutten waarbij het in de opmerking stond, nu ook hutten waarvan we bijna niets weten.
- Schafalm heeft volgens almen-und-berge.de geen slaapplaats en telt niet meer mee.

## Open vragen
- 14 hutten passen in geen van de vier: vooral gasthoven, verder huurhuizen, bijgebouwen en een gesloten huis. Een eigen categorie "gasthof" maken, of ze laten staan bij "anders"?
- Is de indeling goed voor de andere provincies?
