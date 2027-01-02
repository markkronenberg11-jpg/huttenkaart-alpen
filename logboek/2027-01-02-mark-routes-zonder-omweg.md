# Directe routes terug die door het dal werden omgeleid

**Wie:** Mark (met Claude) · **Datum:** 2027-01-02 · **Branch/PR:** `fix/routes-zonder-omweg`

## Gedaan
- Mark zag dat de planner van de Essener-Rostocker Hütte naar de Johannishütte door het dal gaat, terwijl er een pad bovenlangs is.
- **Oorzaak:** bij het maken van `routes.json` wordt gesnoeid: een directe route valt weg als het via een hut ertussen ook kan. De regel keek naar het langste van de twee deelstukken, niet naar de twee samen. Via de Islitzeralm is elk stuk korter dan de route bovenlangs (4:10 uur), maar samen duurt het 6:50 uur.
- **Nieuwe regel** in `tools/pipeline/snoeien.py`: een directe route blijft als de omweg minstens een kwart én minstens een half uur langer duurt. De vier scripts die snoeien, gebruiken nu allemaal deze regel.
- **Aangevuld:** 2608 directe routes in de hele Alpen, bij 2752 hutten (eerste hut in Italië 1109, Oostenrijk 774, Frankrijk 320, Zwitserland 222, Duitsland 137, Slovenië 44, Liechtenstein 2). Ze staan achter de bestaande in `routes.json`; bestaande routes en id's zijn niet veranderd. Totaal nu 15.479.
- Gerekend met `routes_omweg.py` en `reken_paren.js`: 27.799 paren, met de planner van de site (`router.js`).
- `routes_aanvullen.py` paste niet meer op de huidige `router.js`: gletsjers en wegen werden stil verkeerd geteld. Hersteld, en het script stopt nu als `router.js` weer verandert.

## Voorstellen en open vragen
- `routes.json` groeit van 13,6 naar 17,1 MB (ingepakt van 4,1 naar 5,3 MB).
- Er komen meer lijnen op de kaart. Waar routes over hetzelfde pad lopen, liggen hun kleuren over elkaar.
- De nieuwe routes zijn berekend en niet stuk voor stuk nagekeken.
- #57 (alles opnieuw berekenen) blijft open. Die berekening gebruikt straks ook de nieuwe regel.
- In `CLAUDE.md` staat nog het oude aantal routes (12.871). Dat bestand vraagt een eigen pull request met akkoord van allebei.

## Voor de volgende keer
- Na het live zetten steekproeven doen, vooral bij T5 en T6.
