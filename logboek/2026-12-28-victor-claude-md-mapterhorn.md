# CLAUDE.md: hoogtedata van Mapterhorn

**Wie:** Victor (met Claude) · **Datum:** 2026-12-28 · **Branch/PR:** `feature/claude-md-mapterhorn`

## Gedaan
- `CLAUDE.md` bijgewerkt na #40: reliëf, hoogtelijnen, 3D en hoogteprofielen komen van Mapterhorn in plaats van AWS Terrarium. Ook `tools/tests/meet.py` genoemd.
- Nieuw issue voor het trage laden bij de start (5,6 MB data, vooral `routes.json`), omdat #23 gesloten is.

## Voorstellen en open vragen
- Mark: graag goedkeuren, `CLAUDE.md` heeft het akkoord van allebei nodig.
- `tools/pipeline/demA.py` haalt nog AWS Terrarium op voor de routeberekening. Dat is geen probleem (het draait niet in de browser), dus niet aangepast.

## Besloten
- Victor: de hoogtedata in de browser komt van Mapterhorn (sneller en nauwkeuriger).

## Voor de volgende keer
- Het nieuwe issue over het laden bij de start.
