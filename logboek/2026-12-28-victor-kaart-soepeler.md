# Kaart soepeler (issue #23)

**Wie:** Victor (met Claude) · **Datum:** 2026-12-28 · **Branch/PR:** `feature/kaart-soepeler`

## Gedaan
- Gemeten met het nieuwe `tools/tests/meet.py` (headless Firefox via WebDriver BiDi, zonder Node). Het tekenen van de kaart was niet het probleem: 60 beeldjes per seconde bij slepen en zoomen, ongeveer 6 ms per beeldje. Wat haperde, was het werk in de pagina zelf.
- **Filters:** elke filterwijziging stuurde alle 10.578 routes en 5134 hutten opnieuw naar de kaart. Nu staat de data er één keer in en filteren gaat met een filterexpressie op de lagen (`hutF`, `routeF`, `setMapData` in `index.html`). Een route kent daarvoor land, hoogte, bivak en foto van de hutten aan beide kanten (`ca`/`cb`, `ea`/`eb`, `ka`/`kb`, `fa`/`fb`).
- **Hoogteschuif:** het getal loopt meteen mee, de kaart werkt hooguit om de 150 ms bij.
- **Routes dimmen** bij een klik op een hut of top: alleen de routes die oplichten krijgen feature-state `hi`, de rest wordt vaag via één verf-expressie. Eerst werd de stand van alle 10.578 routes los gezet.
- **Laden in stukjes:** tussen de grote stappen (routes uitpakken, data naar de kaart, zoeklijst) krijgt de browser even de tijd om te tekenen.
- **Fout opgelost:** bij het laden werd het bivakteken `k:'b'` overschreven met het volgnummer van de hut. Daardoor deden het bivakfilter, het bivak-icoon en "bivak" in het hutpaneel niets (1457 bivakken). Het volgnummer heet nu `ix`. Gevolg: uitgezoomd (`huts-lo`) staan bivakken nu echt niet meer op de kaart, zoals de bedoeling was.

Gemeten op Victors computer (een telefoon is meestal 3–5 keer trager):

| | voor | na |
|---|---|---|
| Eén filter aan/uit: kaart bevroren | 300 ms | 5–30 ms |
| Eén filter aan/uit: tot de kaart klaar is | 1,4 s | 0,6 s |
| Hoogteschuif 10 stapjes: kaart bevroren | 3 s | 0 s |
| Hoogteschuif 10 stapjes: tot de kaart klaar is | 7,4 s | 0,8 s |
| Klik op een hut: tot het volgende beeldje | 80 ms | 30 ms |
| Langste blokkade bij het laden | 535 ms | 296 ms |

### Inzoomen en uitzoomen
Victor merkte dat zoomen nog traag was. Gemeten per bron hoe lang het duurt tot de tegels er zijn:
- **Hoogtedata** (reliëf, hoogtelijnen, hellingskaart, 3D en hoogteprofielen) kwam van AWS Terrarium: alleen HTTP/1.1 (6 verbindingen tegelijk), ~330 ms per tegel vanuit Europa, 155 verzoeken bij vier zoomstappen. Overgestapt op **Mapterhorn** (`tiles.mapterhorn.com`): open, zonder sleutel, HTTP/2, ~35 ms per tegel, tegels van 512 px dus 4× minder verzoeken (65). Dezelfde terrarium-codering; de zoomniveaus zijn één lager gezet voor dezelfde scherpte. Ook nauwkeuriger in de Alpen (AT 1 m, CH 2 m, IT 2–10 m, FR 1–5 m; was ~30 m). Bronvermelding: "reliëf: Mapterhorn" met link naar mapterhorn.com/attribution. Ook `router.js` (hoogteprofielen) gebruikt nu Mapterhorn; vergeleken met de opgeslagen profielen in `routes.json`: hoogtes binnen ~15 m, stijging binnen 2–3%.
- **Workers:** MapLibre gebruikte maar één worker, dus alle tegels werden na elkaar verwerkt. Nu 2 (`maplibregl.setWorkerCount(2)`). Met 4 kwamen de tegels nog iets sneller, maar zakte de animatie naar 30 beeldjes per seconde.

| Zoomstap (incl. 0,6 s animatie) | voor | na |
|---|---|---|
| 8 → 10: alles klaar | 2,6 s | 1,5 s |
| 10 → 11,5: alles klaar | 1,6 s | 1,15 s |
| 11,5 → 13: alles klaar | 1,0 s | 0,95 s |

Gecontroleerd: aantallen hutten en routes bij filters zijn gelijk aan `main` (behalve het bivakfilter, dat nu werkt), dimmen bij een hut, een kant-en-klare tocht, geen fouten in de console.

## Voorstellen en open vragen
- Het laden blijft het zwaarste: 5,6 MB over het netwerk (20 MB uitgepakt), waarvan `routes.json` 3,5 MB. De overgebleven blokkade van ~300 ms is het doorgeven van alle routelijnen aan de kaart. Mogelijke volgende stappen: de routes in vectortegels zetten (zoals `o/`), of de routes in een eigen worker voorbereiden. `climbs.json` (1 MB) kan later geladen worden.
- De hoogtelijnen en de hellingskaart worden in de browser berekend; dat heb ik niet apart gemeten, omdat het in workers gebeurt en het beeld vloeiend bleef.
- `CLAUDE.md` noemt nog "AWS Terrarium-hoogtetegels" bij de achtergrond. Dat moet Mapterhorn worden, in een eigen pull request met akkoord van allebei.
- Issue #23 open laten voor het laden, of sluiten en een nieuw issue voor het laden maken?

## Besloten
- —

## Voor de volgende keer
- Op een telefoon kijken of het verschil merkbaar is.
