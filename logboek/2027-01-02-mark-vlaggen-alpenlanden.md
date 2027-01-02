# Vlaggen van de Alpenlanden in de schets

**Gedaan**, op verzoek van Mark
- Linksboven staan nu zeven vlaggen: Oostenrijk, Zwitserland, Italië, Frankrijk, Duitsland, Slovenië en Liechtenstein. Ze vervangen de ene Oostenrijkse vlag bij de titel.
- **Klik op een vlag** en de kaart laat dat land precies in beeld zien. Vanaf een ander tabblad gaat hij eerst naar de kaart.
- Oostenrijk, Zwitserland, Slovenië en Liechtenstein staan er tot aan de grens op. Van Frankrijk, Italië en Duitsland zie je het deel in de Alpen, want daar liggen de hutten.
- Op een telefoon staan de vlaggen in een eigen rij boven de kaart, groot genoeg voor een vinger.
- Op tabletbreedte (700 tot 1100 px) liep de titel over de tabbladen heen. Dat is opgelost: de zoekbalk staat daar op een smal scherm onder de tabbladen.
- Nieuwe controle: `tools/tests/landtest.js`.

**Daarna ook op de echte kaart** (Mark: "zet maar live")
- Dezelfde zeven vlaggen naast de titel, op een telefoon in een eigen rij onder de zoekbalk.
- De kaart mag nu iets verder uitzoomen (tot 4,8 in plaats van 5,5), anders past Oostenrijk niet op een telefoon.
- Onder 1100 px breed staat het aantal hutten en routes niet meer in de kop.
- Controle: `tools/tests/landkaart.js`.
- De landvakken staan in `LAND`, in `index.html` en in `schets/index.html`. Wijzig je er een, wijzig dan ook de ander.
