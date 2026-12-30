# 2026-12-30 · Victor · Schets: in één keer langs een hut doorlopen

## Wat gedaan

- **Probleem:** Victor wilde in de schets vanaf de Franz-Senn-Hütte naar de Starkenburger Hütte lopen (5,5 uur, langs de Seducker Hochalm). De Starkenburger Hütte stond niet als keuze. Hij moest eerst de Seducker Hochalm aanklikken, daar niet slapen, en dan pas de Starkenburger Hütte.
- **Oorzaak:** de schets zoekt hutten die je in één dag bereikt via 1–3 stukken route (`cands()` in `schets/index.html`). Hij liep alleen over routes waarvan beide hutten door alle filters kwamen. Viel de hut onderweg af, bijvoorbeeld door het filter op hoogte, prijs of reserveren, dan verdwenen ook alle hutten erachter. Een buurhut die zelf niet past bleef wel staan, in grijs.
- **Oplossing:**
  - Nieuwe lijst `OKP`: de route zelf past (moeilijkheid, gletsjer, klettersteig), los van de hutten aan de uiteinden.
  - Voor doorlopen telt alleen of de stukken route passen en of de hut waar je aankomt past. De hut waar je langs loopt doet niet mee, want daar slaap je niet.
  - Past een stuk niet, dan blijft de keuze staan, maar grijs, net als bij een buurhut. Een passende weg gaat voor een snellere die niet past.
  - De grens blijft je langste wandeldag (of 10 uur).
- "1 dagen" in de knop Mijn tochten is nu "1 dag".
- **Getest in headless Firefox:**
  - Filter hoogte tot 2240 m, zodat de Seducker Hochalm (2250 m) afvalt.
  - Oud: alleen Oberissalm, Seducker Hochalm en Neue Regensburger Hütte.
  - Nieuw: daarnaast Potsdamer Hütte, Adolf-Pichler-Hütte, Starkenburger Hütte (5,5 uur) en Kemater Alm.
  - In één keer toevoegen geeft één dag Franz-Senn-Hütte → Starkenburger Hütte.

## Voorstellen en open vragen

- De echte site (`index.html`) heeft deze lijst met keuzes niet. Daar klik je een hut aan en wordt een stuk zonder standaardroute over de paden berekend.

## Besluiten

- Een hut waar je langs loopt, hoeft niet door de hutfilters te komen.
