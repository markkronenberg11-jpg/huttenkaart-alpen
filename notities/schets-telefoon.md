# Schets: ontwerp voor de telefoon (later)

**Wie:** Victor (met Claude) · **Datum:** 2026-12-28

## Besluit

Het ontwerp van de schets voor de telefoon wacht tot later (besluit van Victor, 28 december 2026). Eerst moet het ontwerp voor de computer goed zijn. Wat we nu weten over de telefoon staat hieronder, zodat het niet verloren gaat.

## Bekende problemen op de telefoon

Mark testte de schets op een scherm van 390 px breed (versie `c65e53e9`, reactie op PR #30). Plannen, een parkeerplaats aangeven en het tochtoverzicht werken.

| Probleem | Wat er gebeurt | Waar in de code |
|---|---|---|
| Filters sluiten | Met de filters open ligt de knop "Mijn tochten" over de sluitknop van het filterpaneel. Sluiten lukt alleen door op "Mijn tochten" te tikken. | `schets/index.html`, `@media(max-width:900px)`: `.pl.dicht` staat rechtsboven (`top:10px`) |
| Tocht verwijderen | Gebruikt `confirm()`. In de besloten voorbeeldlink zijn zulke vensters geblokkeerd, dus daar gebeurt waarschijnlijk niets (niet getest). Geldt niet alleen voor de telefoon. | Knop onderaan het paneel Mijn tochten |

## Hoe het nu werkt op een smal scherm

- Onder 900 px is er één paneel tegelijk open. Mijn tochten wordt een blad onderaan (hooguit 62% van het scherm); ingeklapt staat de knop rechtsboven.
- Onder 700 px schuift de legenda naar onderen, boven het blad.

## Voor de volgende keer

- [ ] Filters en Mijn tochten op de telefoon zo plaatsen dat de knoppen elkaar niet bedekken.
- [ ] `confirm()` bij Tocht verwijderen vervangen door een bevestiging in de pagina zelf.
- [ ] Het hele ontwerp opnieuw testen op 390 px, met Mark.
