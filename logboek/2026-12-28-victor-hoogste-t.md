# Hoogste T met extra dagen, en de telefoon voor later

**Wie:** Victor (met Claude) · **Datum:** 2026-12-28 · **Branch/PR:** `claude/project-thread-22qlk9` (#30)

## Gedaan
- Fout 1 uit Marks test opgelost: een top op een extra dag telt nu mee in "Hoogste T" en "Hoogste punt", in het tochtoverzicht en in het tochtpaneel. Een activiteit met gletsjer of klettersteig telt ook mee als gletsjer/klettersteig van de tocht. Nieuwe functie `xInfo(t)` naast `info(t)` in `schets/index.html`. Getest met een extra dag naar de Große Ochsenwand: T3 → T6, 2.454 → 2.700 m.
- `notities/schets-telefoon.md`: wat we weten over de schets op de telefoon (fout 2 en 3 uit Marks test), voor later.

## Voorstellen en open vragen
- De looptijd van een activiteit telt nog steeds niet mee in de totalen (staat al in het vorige logboek).

## Besloten
- Victor: het ontwerp voor de telefoon wacht tot later. Fout 2 (filters sluiten) en fout 3 (`confirm()`) staan in `notities/schets-telefoon.md`.

## Voor de volgende keer
- Victor: reageren op PR #34 / issue #33 (alle prijzen "richtprijs").
- Later: de punten in `notities/schets-telefoon.md`.
