# Foto's van alle klikbare hutten en bergen

**Wie:** Mark (met Claude) · **Datum:** 2026-12-28 · **Branch/PR:** `feature/fotos-hutten-bergen` (#35)

## Gedaan
- **Mark pakt dit op:** vrije foto's voor alle hutten en toppen die je op de kaart kunt aanklikken (#7 en het toppen-deel van #22). De schets (#30) en het lettertype van de site zijn niet aangeraakt.
- **Hutten (deze pull request):** 1220 hutten erbij, samen met Tirol nu 1451 van de 5134 hutten met foto. Bij elke foto staan maker, licentie en een link naar de bron.
- De foto's komen van Wikimedia Commons en zijn gekoppeld via Wikidata, Wikipedia, of naam en plek. De minst zekere foto's (op naam en plek) zijn één voor één bekeken; van de rest een steekproef.
- Alle stappen staan in `tools/fotos/`, met uitleg in `tools/fotos/README.md`. Een foute foto haal je weg via `tools/fotos/afgekeurd.json`.

## Voorstellen en open vragen
- **Victor, graag even meedenken over de grootte:** de hutten voegen 39 MB toe. De bergen worden naar schatting nog eens 120 tot 150 MB. De site komt dan rond 500 MB; de grens is 1 GB.
- `CLAUDE.md` noemt nog dat er alleen foto's voor Tirol zijn. Dat aanpassen kan alleen in een eigen pull request, met akkoord van allebei.
- 3683 hutten hebben nog geen vrije foto. Eigen foto's toevoegen zou kunnen.

## Besloten
- 2026-12-28, Mark: de foto's staan op onze eigen site en worden niet vanaf Wikimedia geladen.
- 2026-12-28, Mark: het siteadres gaat niet mee in de verzoeken aan Wikimedia.

## Voor de volgende keer
- Foto's van de bergen (ongeveer 4200) in een aparte pull request. Het ophalen loopt.
