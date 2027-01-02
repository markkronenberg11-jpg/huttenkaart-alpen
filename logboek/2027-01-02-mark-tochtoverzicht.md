# Tochtoverzicht vernieuwd (schets)

**Gedaan**
- Het tabje begint met **Mijn tochten**: kaartjes met datum en hoeveel er geregeld is. Elke tocht heeft een eigen adres (`#tocht/<id>`).
- Bovenaan een tocht vul je de vertrekdatum, het aantal mensen en auto of trein in. Elke dag krijgt dan zijn datum.
- Eén blok per dag met de route, waarschuwingen en de hut (foto, prijs, open, telefoon, reserveren). Binnen een week voor vertrek ook het weer.
- De kaart blijft in beeld. De dag die je bekijkt licht op; klik op de kaart en die dag gaat open.
- **Nog te regelen**: afvinken, met een paklijst en eigen regels. Een vinkje bij een hut staat ook bij de dag.
- **Meenemen en delen**: link (met datum en aantal mensen), GPX, printen en exporteren bij elkaar.
- Een voorgestelde tocht komt in Mijn tochten met de knop, of vanzelf zodra je een datum of vinkje zet. "Aanpassen op de kaart" maakt er een eigen tocht van.
- Test: `tools/tests/overzichttest.js`; `taaltest.js` loopt nu ook door de lijst, alle dagen en de printversie.

**Goed om te weten**
- Wat je invult staat in `S.reis` in de browser (uitleg boven "3 tochtoverzicht" in `schets/index.html`) en gaat niet mee bij exporteren.

**Open vragen**
- Gebruikt Mark dit vooral thuis of ook onderweg? Nu werkt het op allebei.
