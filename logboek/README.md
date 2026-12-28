# Logboek

Hier schrijven we op wat we gedaan hebben, wat we voorstellen en wat we besloten hebben, zodat de ander (en zijn Claude) kan bijlezen.

## Hoe

- **Eén bestand per werksessie:** `logboek/JJJJ-MM-DD-naam-onderwerp.md`, bijvoorbeeld `2026-12-28-victor-logboek.md`. Losse bestanden geven geen samenvoegconflicten als we tegelijk schrijven.
- **Zet het bestand in dezelfde pull request** als de wijziging. Werk je zonder pull request (alleen ideeën), maak dan een korte pull request met alleen het logboekbestand.
- **Voorstellen waar iets mee moet gebeuren** worden ook een GitHub-issue (label `voorstel`), zodat de ander kan reageren. In het logboek staat dan de link.
- **Besluiten** die we samen nemen, zet je onder "Besloten", met datum en wie het besloot.

## Sjabloon

```markdown
# Korte titel

**Wie:** Victor (met Claude) · **Datum:** 2026-12-28 · **Branch/PR:** #30

## Gedaan
- …

## Voorstellen en open vragen
- … (issue #…)

## Besloten
- …

## Voor de volgende keer
- …
```

## Bijpraten

`tools/recap.sh` laat zien wat er veranderd is sinds je het de vorige keer draaide: commits, pull requests, issues, reacties en nieuwe logboekbestanden (ook in pull requests die nog open staan). Het moment van de vorige keer staat per computer in `.git/hk-recap-laatst` en gaat dus niet mee naar GitHub.

```
tools/recap.sh                 # sinds de vorige keer
tools/recap.sh --sinds 2026-12-20
tools/recap.sh --niet-onthouden   # kijken zonder het moment te verschuiven
```

Vraag je Claude aan het begin van een sessie om bij te praten: hij draait het script, leest de nieuwe logboekbestanden en vat samen.
