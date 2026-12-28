# Schets: zelf een tocht plannen en filters op de kaart

**Wie:** Victor (met Claude) · **Datum:** 2026-12-28 · **Branch/PR:** `claude/project-thread-22qlk9` (#30)

## Gedaan
- Verwijzingen naar de oude site uit de schets gehaald ("Open de volledige kaart", "Open op de volledige kaart"). De schets is een voorbeeld van het eindproduct en hoort zelfstandig te werken.
- Tab **Kaart**: de kaart vult het hele scherm. **Filters** (linksboven) en **Jouw tocht** (rechtsboven) zijn zwevende panelen die je inklapt tot een knop; ingeklapt laat de knop van Jouw tocht kort zien hoe ver je bent ("3 dagen, 22 km. Kies de volgende hut."). Op een smal scherm is er één paneel tegelijk open, Jouw tocht als blad onderaan.
- **Jouw tocht:** begint ingeklapt en gaat open zodra je een hut aanklikt. Je kunt ook met het paneel dicht plannen door hutten met een rode ring aan te klikken. Zonder gekozen hut legt het paneel uit wat het is en waarom het leeg is (drie stappen). Klik je een hut aan, dan zie je een hutkaartje met hoogte, prijs (met soort prijs) en parkeren, en de knop "Begin hier je tocht". Daarna lichten de hutten op die je in één etappe haalt (rode ring op de kaart, lijst in het paneel, aanwijzen in de lijst licht de route op). Per etappe: "Hier niet slapen, doorlopen" om dagen samen te voegen, met een waarschuwing als de dag langer wordt dan je langste wandeldag. Verder "Laatste etappe weg", "Opnieuw" en "Bekijk tochtoverzicht". De tocht telt de weg van en naar de parkeerplek mee, net als de voorgestelde tochten.
- **Filters:** beginnen altijd dicht, en elk filter is apart in te klappen (bij openen staan ze allemaal dicht). Achter elk filter staat wat er nu gekozen is, zoals "overal" of "tot T3, geen gletsjer". Filters: regio (per land, met aantallen), prijs per nacht, soort prijs (prijslijst / richtprijs / schatting), hoogte van de hut, routes tot en met T1–T6, gletsjer, klettersteig, alleen met parkeerplek, alleen met reserveerlink. Kies of wat niet past grijs wordt of verdwijnt. Toont hoeveel hutten en routes passen, en "Alle filters wissen".
- **Te doen bij de hut** (nieuw filter en in het hutkaartje en de hutgegevens): gletsjer vlakbij (binnen 1 km), klettersteig vlakbij (binnen 2 km, of een top via een klettersteig), en toppen die je vanaf de hut beklimt (met looptijd naar de top, instelbaar van 1 tot 6 uur; de moeilijkheid bij Routes telt mee). Gemaakt met het nieuwe script `tools/schets/doen.py` → `schets/doen.json` (97 kB): gletsjers en klettersteigen uit de eigen tegels in `o/12`, toppen uit `climbs.json` en `peaks.json`. Het script leest de vectortegels zelf, dus er zijn geen extra pakketten nodig.
- **Meerdere tochten met een naam:** het paneel heet nu **Mijn tochten**. Je ziet daar de lijst van je eigen tochten; klik er een aan om verder te werken, of klik een hut op de kaart voor een nieuwe tocht. Bij het beginnen staat bovenin meteen een naamveld klaar. Andere tochten staan vaag op de kaart. Een tocht verwijderen kan onderaan het paneel. Een tocht uit de vorige versie wordt overgenomen als "Mijn eigen tocht".
- **Rustiger tochtpaneel:** de totalen staan op één regel, bij de volgende hut alleen naam, looptijd en T (afstand en hoogtemeters bij aanwijzen), hooguit vijf hutten en de rest onder "Nog … hutten", en "Dag voor dag" is in te klappen. De lange uitleg is weg.
- **Kaart los van Tocht vinden:** de instellingen van Tocht vinden (zoals de langste wandeldag) werken niet meer door op de kaart. De kaart heeft nu een eigen filter **Langste wandeldag** (onder Routes): etappes die langer duren vallen weg, en het tochtpaneel waarschuwt op basis van dit filter. Het tochtoverzicht van een eigen tocht laat ook geen oordeel "past bij je instellingen" meer zien.
- **Parkeerplaats zelf aangeven:** een eigen tocht loopt nu van hut tot hut. Pas als de tocht er staat, kun je onder **Parkeerplaats** in het tochtpaneel op "Parkeerplaats aangeven" drukken en op de kaart klikken. De plek staat op de kaart (P met een stippellijn naar de starthut) en in het tochtoverzicht, met de afstand hemelsbreed en een route met de auto in Google Maps. De looproute van de parkeerplaats naar de hut rekent de schets nog niet uit (dat kan later met `router.js`).
- **Tochtoverzicht:** bovenaan een keuzelijst met je eigen tochten en de voorgestelde tochten.
- Tochtoverzicht werkt ook voor de eigen tocht, met de knop "Aanpassen op de kaart". De eigen tocht en de filters blijven bewaard in de browser.
- **Doorlopen langs een hut:** een hut waar je niet slaapt ("Hier niet slapen, doorlopen") staat nu ook in het tochtoverzicht: als kleinere grijze hut in de hoogteprofielen, op de kaart, en per dag als "Onderweg langs … na 5:20 uur" (handig voor de lunch). Ook het aanlopen vanaf de parkeerplaats laat zo de starthut zien.
- **Hutten verderop kiezen:** onder de volgende hut staat nu ook "Verder, onderweg doorlopen": hutten die je over twee of drie etappes haalt binnen de langste wandeldag van het filter (zonder grens rekent de schets met 10 uur), met "via …". Kies je er een, dan worden de etappes toegevoegd en staat de hut ertussen op doorlopen. Deze hutten hebben ook een rode ring op de kaart; aanwijzen in de lijst toont de route.
- `window.__schets` toegevoegd om in de console te kunnen testen (zoals `window.__map` op de echte site).

## Voorstellen en open vragen
- Het hutkaartje in het paneel laat de echte soort prijs zien (groen/oranje/grijs, zoals `CLAUDE.md` vraagt). Elders in de schets staat nog overal "richtprijs". Voorstel: overal hetzelfde onderscheid maken.
- In de schets zitten alleen de 843 routes rond de 18 tochten, dus je kunt niet overal plannen. Met de echte kaart (MapLibre en `routes.json`) valt die beperking weg.
- Een voorgestelde tocht aanpassen op de kaart kan nog niet: een deel van de etappes van de kant-en-klare tochten zit niet in de routes van de schets.

- Gletsjer en klettersteig zijn hemelsbreed gemeten, niet over het pad. Kleine firnvelden die in OpenStreetMap als gletsjer staan tellen ook mee (bijvoorbeeld bij de Langkofel). Voor de echte site kan hetzelfde script over alle 5134 hutten draaien.

## Besloten
- Victor: plannen gaat hut voor hut. De kaart staat voorop: beide panelen zijn in te klappen, en de filters openen met alle onderdelen dicht.

## Voor de volgende keer
- Victor en Mark: kijken of dit de goede richting is voor het eindproduct.
- Daarna eventueel: de echte kaart in de schets, zodat ook ver inzoomen scherp blijft.
