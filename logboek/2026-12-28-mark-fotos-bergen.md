# Foto's van bergen

**Wie:** Mark (met Claude) · **Datum:** 2026-12-28 · **Branch/PR:** `feature/fotos-bergen` (volgt op #35)

## Gedaan
- 4195 van de 15.926 toppen hebben nu een vrije foto, met maker, licentie en een link naar de bron. Klik op een top en de foto staat bovenaan het paneel.
- Maker en bron staan in het nieuwe bestand `peakpics.json` (347 kB). Dat laadt pas bij de eerste klik op een top, zodat de kaart niet trager start (#23).
- De ruim 450 minst zekere foto's (gekoppeld op naam en plek) zijn één voor één bekeken; 67 zijn afgekeurd, zoals wegwijzers, dieren en gebouwen. Van de rest is een steekproef van 126 bekeken.

## Voorstellen en open vragen
- **Victor:** de bergen zijn 101 MB, minder dan de 120 tot 150 MB uit het vorige logboek. Met de hutten erbij groeit de site met 140 MB, naar ongeveer 440 MB (grens: 1 GB). De vraag of dat goed is, staat in #35.
- `CLAUDE.md` moet `peakpics.json`, `img: 2` (webp) en `tools/fotos/` nog noemen. Dat kan alleen in een eigen pull request, met akkoord van allebei.

## Besloten
- —

## Voor de volgende keer
- Foto's van onderweg, het andere deel van #22.
