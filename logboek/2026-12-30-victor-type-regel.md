# Type van de Oostenrijkse hutten: berghut, alm of anders

**Wie:** Victor (met Claude) · **Datum:** 2026-12-30 · **Branch/PR:** `feature/type-berghut-alm-anders`

## Gedaan
- **Regel van Victor**, in deze volgorde: staat de hut op alpenverein.at, of is de beheerder een sectie van de Alpenverein (ÖAV, DAV, AVS), dan `berghut`. Staat "alm" in de naam, dan `alm`. Anders `anders`. Onbemand blijft onbemand.
- **Toegepast op Oostenrijk:** 531 van de 1538 hutten kregen een ander type. Vooral: 264 met een leeg type werden `anders`, 154 berghutten werden `anders` (vooral Naturfreunde, ÖTK en privéhutten), en 54 almen zonder "alm" in de naam werden `anders`. Alleen het type is veranderd.
- **`tools/tabellen/av_lijst.py`:** maakt in de werkmap `/tmp/w/av/av-hutten.csv` (niet in de repository): alle 996 pagina's van de Hüttenfinder op alpenverein.at, met hoogte, soort (Kategorie I–III, "-", sonstige, …), deelstaat en gebergte. Eén verzoek per seconde, met onze user-agent.
- **`tools/tabellen/type_regel.py`:** past de regel toe. Zonder `--schrijf` laat hij alleen zien wat er zou veranderen, met `--lijst` ook per hut de reden.
  - Een hut hoort bij een pagina via de link, via dezelfde naam, of via een naam die erop lijkt met hooguit 60 m verschil in hoogte.
  - De koppelingen op "lijkt erop" zijn met de hand nagelopen.
- **Wat als hut telt op alpenverein.at:**
  - Wel: Kategorie I–III, "-" (hutten van anderen in de Hüttenfinder), jeugdhuizen, außeralpine en sektionseigene hutten.
  - Ook: "sonstige" als het geen partnerbedrijf is (25, zoals de Gmünder Hütte en het Hollhaus).
  - Niet: de 157 partnerbedrijven (hotels, pensions, een camping) en gasthöfe zonder soort.
- **`info.json`:** alleen het soort (`c`) bijgewerkt voor de hutten met een ander type. Op de kaart is dat niet te zien: de kaart gebruikt `c` alleen voor onbemand en voor geen slaapplaats.

## Voorstellen en open vragen
- Mark: de types in alle Oostenrijkse tabellen zijn veranderd. Werk je in een tabel, pull dan eerst.
- Het Madlenerhaus (DAV Wiesbaden) staat niet op alpenverein.at en heeft bij ons geen beheerder, dus het is nu `anders`. Vul je de beheerder in, dan wordt het bij opnieuw draaien `berghut`. Zo kunnen er meer zijn.
- De Nilljochhütte, die eerder vandaag misschien `anders` zou worden, staat op alpenverein.at (Kategorie II) en blijft dus `berghut`.

## Besloten
- Victor, 30 december 2026: de regel hierboven, ook voor hutten van de Alpenverein die niet op alpenverein.at staan. Onbemand blijft onbemand. De Höllensteinhütte blijft `anders`, als uitzondering in het script, ook al staat hij in de Hüttenfinder.

## Voor de volgende keer
- Na nieuwe hutten of een nieuwe lijst: `python3 tools/tabellen/type_regel.py --schrijf` en daarna `bijwerken.py`.
