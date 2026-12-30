# Websites van de hutten gecontroleerd

**Wie:** Victor (met Claude) · **Datum:** 2026-12-30 · **Branch/PR:** `feature/tirol-hutten-aanvullen`

## Gedaan
- Victor zag dat kobingerhuette.at naar een goksite gaat. Daarna zijn alle 2459 websites in de tabellen gecontroleerd met het nieuwe script `tools/tabellen/websites_check.py`. Het kijkt naar foutcodes, gokreclame, domeinen die te koop staan, dode sites, en of de naam van de hut op de pagina staat. Uitkomst in de werkmap `/tmp/w/web/check.csv`, niet in de repository. Sites die Claude of alle bots weren in robots.txt (99) zijn overgeslagen.
- 24 links verbeterd, in de tabellen en in `huts.json`, waar de kaart de website uit leest:
  - **Naar de pagina bij de Alpenverein:** Kobingerhütte, Hamburger Schihütte en Dobratsch Gipfelhaus. Alle drie toonden gokreclame; de site van het Dobratsch-Gipfelhaus lijkt gehackt.
  - **Link weg in Oostenrijk:** Bürglhütte (gokreclame) en Volkzeiner Hütte (dode site).
  - **Link weg in Zwitserland, Italië en Frankrijk (19):**
    - Gokreclame of contentfarm: Rifugio Coca, Vaccaro, Elisa, San Giuliano, Santa Pulenta, Città di Mortara, Valle di Mompiano, Malga Masi, Capanna Tremorgio, Miralago en Righetti Fibbioli (Val Cama), Gîte de la Léchère, Refuge de Mévonne, Combe Madame, Auberge de Roybon.
    - Domein te koop: Rifugio Monte Bianco, Naturfreundehaus Brünig, Bivacco Comino (het hele domein van CAI Mondovì).
    - Lege server: Refuge de Bise.
- Bij de Oostenrijkse hutten staat in `kaart-extra.csv` welke oude website het was. Die opmerking valt onder INTERN, dus bezoekers zien haar niet. Nagekeken op en Bron zijn niet veranderd.
- `type_regel.py` herkent nu ook links naar `alpenverein.at/huetten/<nummer>.php`. Dat leverde geen ander type op.

## Voorstellen en open vragen
- Nog 233 links geven een foutcode 404 of 410, of zijn onbereikbaar (IT 114, AT 62, CH 31, FR 24). Die zijn niet aangepast: vaak is de site verhuisd, en dan is een nieuwe link beter dan geen. Ze staan in `/tmp/w/web/check.csv`.
- 99 sites weren Claude in robots.txt, zoals adolf-pichler-hütte.at en kobingerhuette.at. Die moet Mark of Victor zelf openen.

## Besloten
- —

## Voor de volgende keer
- De 62 kapotte Oostenrijkse links nalopen en een nieuwe link zoeken.
