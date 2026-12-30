# Vrije routes: klik een begin en een bestemming

**Wie:** Mark (met Claude) · **Datum:** 2026-12-30 · **Branch/PR:** `feature/vrije-routes`

## Gedaan
- Klik op een willekeurige plek op de kaart → knop **Route vanaf hier**. Daarna klik je de bestemming aan: een hut, een top of een andere plek. Met de knop Tocht open kan het direct met twee klikken, in beide standen.
- Een punt komt op het dichtstbijzijnde pad te liggen (tot 1,5 km) en krijgt de naam van het dorp in de buurt.
- **Route aanpassen:** sleep de rode lijn naar een ander pad. Op de telefoon: tik op de lijn en versleep het witte punt. Klik op een wit punt om het weg te halen. Ligt er geen pad, dan blijft de route zoals hij was.
- Tussenpunten tellen niet als aparte etappe, ook niet in de GPX.
- `router.js` zoekt nu de **snelste** weg (looptijd met hoogtemeters) in plaats van de kortste. Grote wegen en moeilijke paden tellen zwaarder. Grens: 20 km hemelsbreed per stuk (was 12).
- "Laatste etappe weg" heet nu **Stap terug** en maakt ook slepen ongedaan. "Zelf kiezen over paden" heet nu "Altijd de snelste weg".
- Hoogteprofiel van de tocht bleef leeg als je eerst een route had aangeklikt: gerepareerd.
- Nieuwe controle: `tools/tests/rtest.js`.

## Voorstellen en open vragen
- Kant-en-klare tochten rekenen stukken zonder standaardroute ook met de nieuwe router. Zeven van de acht blijven vrijwel gelijk; Alta Via 1 gaat van 98,5 naar 100,8 km en van 6464 naar 5658 m stijgen.
- De router geeft één route. Meerdere routes naast elkaar laten kiezen is issue #24.

## Besloten
- —

## Voor de volgende keer
- Victor: dit raakt de tochtplanner in `index.html` (functies `tourAdd`, `renderTour`, klik op de kaart).
