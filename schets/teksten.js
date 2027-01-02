/* Alle vertalingen van de schets: één regel per tekst, "Nederlands | Duits | Engels".
   Een nieuwe tekst? Schrijf hem gewoon in het Nederlands in index.html en zet hier een regel bij. Zonder regel blijft de tekst Nederlands.
   Plekhouders: # = een getal, tijd of bedrag (12 · 1.234,5 · 3:40), {} = iets anders (een naam, of tekst die zelf ook vertaald wordt).
   Andere volgorde nodig? {1}, {2}, … in de vertaling is de eerste, tweede, … plekhouder (# telt mee).
   Losse stukken werken ook: "3:40 uur, 12 km, over de paden" wordt op de komma's geknipt en per stuk vertaald (ook op " · ", ". ", "; ", ": ", " (" en " en ").
   Staat er een tag midden in een zin (<b>…</b>), dan is elk stuk tekst ertussen een eigen regel.
   Controle: node tools/tests/taaltest.js laat zien welke teksten nog geen vertaling hebben. Hoe het werkt staat in taal.js. */
window.TEKSTEN=String.raw`
// ---- kop en tabbladen ----
Schets huttenkaart | Entwurf Hüttenkarte | Hut map draft
Huttenkaart Alpen | Hüttenkarte Alpen | Alpine Hut Map
Schets, geen echte site | Entwurf, keine echte Website | Draft, not a real site
Pagina's | Seiten | Pages
Tocht vinden | Tour finden | Find a tour
Kaart | Karte | Map
zoom # | Zoom # | zoom #
Zoomniveau | Zoomstufe | Zoom level
Tochtoverzicht | Tourübersicht | Tour overview
Taal: {} | Sprache: {} | Language: {}
Land op de kaart tonen | Land auf der Karte zeigen | Show a country on the map
{} op de kaart | {} auf der Karte | {} on the map
Kies een taal | Sprache wählen | Choose a language
Zoek een hut, top of plaats… | Hütte, Gipfel oder Ort suchen… | Search hut, summit or place…
Zoek een hut, top, stad of dorp | Hütte, Gipfel, Stadt oder Dorf suchen | Search for a hut, summit, town or village
Gevonden hutten, toppen en plaatsen | Gefundene Hütten, Gipfel und Orte | Huts, summits and places found
Geen hut, top of plaats gevonden. | Keine Hütte, keinen Gipfel und keinen Ort gefunden. | No hut, summit or place found.
Even laden… | Wird geladen… | Loading…
hut | Hütte | hut
top | Gipfel | summit
stad | Stadt | town
Stad | Stadt | Town
dorp | Dorf | village
Dorp | Dorf | Village
stadsdeel | Stadtteil | district
Stadsdeel | Stadtteil | District
gehucht | Weiler | hamlet
Gehucht | Weiler | Hamlet

// ---- landen en regio's ----
Oostenrijk | Österreich | Austria
Zwitserland | Schweiz | Switzerland
Italië | Italien | Italy
Frankrijk | Frankreich | France
Duitsland | Deutschland | Germany
Slovenië | Slowenien | Slovenia
Liechtenstein | Liechtenstein | Liechtenstein
Tirol | Tirol | Tyrol
Karinthië | Kärnten | Carinthia
Stiermarken | Steiermark | Styria
Neder-Oostenrijk | Niederösterreich | Lower Austria
Opper-Oostenrijk | Oberösterreich | Upper Austria
Wenen | Wien | Vienna
Beieren | Bayern | Bavaria
Lombardije | Lombardei | Lombardy
Piëmont | Piemont | Piedmont
Ligurië | Ligurien | Liguria
Veneto | Venetien | Veneto
Friuli-Venezia Giulia | Friaul-Julisch Venetien | Friuli-Venezia Giulia
Trentino-Zuid-Tirol | Trentino-Südtirol | Trentino-South Tyrol
Zuid-Tirol | Südtirol | South Tyrol
Valle d'Aosta | Aostatal | Aosta Valley
Milaan | Mailand | Milan
Turijn | Turin | Turin
Venetië | Venedig | Venice
Wallis | Wallis | Valais
Genève | Genf | Geneva
Luzern | Luzern | Lucerne
Fribourg | Freiburg | Fribourg
Neuchâtel | Neuenburg | Neuchâtel
Vaud | Waadt | Vaud
Ticino | Tessin | Ticino

// ---- maanden, dagen en losse woorden ----
januari | Januar | January
februari | Februar | February
maart | März | March
april | April | April
mei | Mai | May
juni | Juni | June
juli | Juli | July
augustus | August | August
september | September | September
oktober | Oktober | October
november | November | November
december | Dezember | December
Januari | Januar | January
Februari | Februar | February
Maart | März | March
April | April | April
Mei | Mai | May
Juni | Juni | June
Juli | Juli | July
Augustus | August | August
September | September | September
Oktober | Oktober | October
November | November | November
December | Dezember | December
jan | Jan. | Jan
feb | Feb. | Feb
mrt | März | Mar
apr | Apr. | Apr
jun | Juni | Jun
jul | Juli | Jul
aug | Aug. | Aug
sep | Sept. | Sep
okt | Okt. | Oct
nov | Nov. | Nov
dec | Dez. | Dec
{} tot en met {} | {} bis {} | {} to {}
hele jaar | ganzjährig | all year
gesloten | geschlossen | closed
onbekend | unbekannt | unknown
Onbekend | Unbekannt | Unknown
Niet bekend | Nicht bekannt | Not known
Nog niet bekend: | Noch nicht bekannt: | Not known yet:
Ja | Ja | Yes
geschat | geschätzt | estimated
Geschat | Geschätzt | Estimated
deels geschat | teils geschätzt | partly estimated
geschat T# | geschätzt T# | estimated T#
mogelijk T# | möglicherweise T# | possibly T#
tot en met T# | bis T# | up to T#
Tot en met T# | Bis T# | Up to T#
tot T# | bis T# | up to T#
Tot T#: | Bis T#: | Up to T#:
T# {} | T# {} | T# {}
precies # | genau # | exactly #
maakt niet uit | egal | any
tot € # | bis € # | up to € #
# uur | # Std. | # h
tot # uur | bis # Std. | up to # h
# dag | # Tag | # day
# dagen | # Tage | # days
Dag # | Tag # | Day #
Dag | Tag | Day
Dagen | Tage | Days
dag # | Tag # | day #
op dag # | an Tag # | on day #
op dagen {} | an den Tagen {} | on days {}
verder | weiter | onward
Start | Start | Start
Sluiten | Schließen | Close
Annuleren | Abbrechen | Cancel
lift | Lift | lift
Lift | Lift | Lift
Lift: {} | Lift: {} | Lift: {}
kabelbaan | Seilbahn | cable car
gondel | Gondelbahn | gondola
gondel- en stoeltjeslift | Gondel- und Sesselbahn | gondola and chairlift
stoeltjeslift | Sessellift | chairlift
{} (kabelbaan) | {} (Seilbahn) | {} (cable car)
{} (gondel) | {} (Gondelbahn) | {} (gondola)
{} (gondel- en stoeltjeslift) | {} (Gondel- und Sesselbahn) | {} (gondola and chairlift)
{} (stoeltjeslift) | {} (Sessellift) | {} (chairlift)
gletsjer | Gletscher | glacier
Gletsjer | Gletscher | Glacier
klettersteig | Klettersteig | via ferrata
Klettersteig | Klettersteig | Via ferrata
Top | Gipfel | Summit
Toppen | Gipfel | Summits
skitour (winter) | Skitour (Winter) | ski tour (winter)
# km skitour (winter) | # km Skitour (Winter) | # km ski tour (winter)
Skitour | Skitour | Ski tour
ski | Ski | ski
parkeren | Parken | parking
Parkeren | Parken | Parking
Parkeren: | Parken: | Parking:
bus | Bus | bus
Bus | Bus | Bus
Bus {} | Bus {} | Bus {}
Trein | Zug | Train
Trein {} | Zug {} | Train {}
Bushalte | Bushaltestelle | Bus stop
bushalte | Bushaltestelle | bus stop
Station | Bahnhof | Station
Station {} | Station {} | {} station
Parkeerplaats | Parkplatz | Car park
P {} | P {} | P {}
Parkeerplek | Parkplatz | Car park
Parkeerplek zonder naam | Parkplatz ohne Namen | Unnamed car park
kosten onbekend | Kosten unbekannt | cost unknown
betaald | kostenpflichtig | paid
gratis | kostenlos | free
# plek | # Platz | # space
# plekken | # Plätze | # spaces
je auto | deinem Auto | your car

// ---- tab Tocht vinden ----
Welke huttentocht past bij jou? | Welche Hüttentour passt zu dir? | Which hut tour suits you?
Vul in wat je zoekt. Dan stellen wij bestaande tochten voor. Liever zelf een tocht maken? | Gib an, was du suchst. Dann schlagen wir dir bestehende Touren vor. Lieber selbst eine Tour planen? | Tell us what you are looking for and we will suggest existing tours. Prefer to make your own?
Plan hem op de kaart | Plane sie auf der Karte | Plan it on the map
Minste aantal dagen | Mindestanzahl Tage | Minimum number of days
Meeste aantal dagen | Höchstanzahl Tage | Maximum number of days
Langste wandeldag | Längster Wandertag | Longest walking day
Gemiddelde prijs per nacht | Durchschnittspreis pro Nacht | Average price per night
Per persoon, alleen slapen | Pro Person, nur Übernachtung | Per person, bed only
Per persoon, alleen slapen, {} | Pro Person, nur Übernachtung, {} | Per person, bed only, {}
Zo moeilijk mag het worden | So schwierig darf es werden | How difficult it may get
Wat betekenen T1 tot en met T6? | Was bedeuten T1 bis T6? | What do T1 to T6 mean?
Dit is de wandelschaal van de Zwitserse alpenclub SAC. Een tocht krijgt het niveau van het zwaarste stuk. Makkelijkere tochten blijven altijd in de lijst. | Das ist die Wanderskala des Schweizer Alpen-Clubs SAC. Eine Tour bekommt die Stufe ihres schwersten Abschnitts. Leichtere Touren bleiben immer in der Liste. | This is the hiking scale of the Swiss Alpine Club SAC. A tour gets the grade of its hardest section. Easier tours always stay in the list.
Over een gletsjer mag | Über einen Gletscher ist okay | Crossing a glacier is fine
Klettersteig mag | Klettersteig ist okay | Via ferrata is fine
Waar? | Wo? | Where?
Mag je leeg laten | Kannst du leer lassen | Optional
Wandelen | Wandern | Hiking
Bergwandelen | Bergwandern | Mountain hiking
Pittig bergwandelen | Anspruchsvolles Bergwandern | Demanding mountain hiking
Alpien wandelen | Alpinwandern | Alpine hiking
Zwaar alpien wandelen | Anspruchsvolles Alpinwandern | Demanding alpine hiking
Moeilijk alpien wandelen | Schwieriges Alpinwandern | Difficult alpine hiking
wandelen | Wandern | hiking
bergwandelen | Bergwandern | mountain hiking
pittig bergwandelen | anspruchsvolles Bergwandern | demanding mountain hiking
alpien wandelen | Alpinwandern | alpine hiking
zwaar alpien wandelen | anspruchsvolles Alpinwandern | demanding alpine hiking
moeilijk alpien wandelen | schwieriges Alpinwandern | difficult alpine hiking
Goed aangelegd pad, weinig risico. Gewone sportschoenen zijn genoeg. | Gut angelegter Weg, wenig Risiko. Normale Sportschuhe reichen. | Well-made path, little risk. Ordinary trainers are enough.
Doorlopend pad, soms steil. Wandelschoenen aangeraden, een beetje zeker lopen. | Durchgehender Weg, teils steil. Wanderschuhe empfohlen, etwas Trittsicherheit nötig. | Continuous path, sometimes steep. Hiking boots recommended, some sure-footedness needed.
Pad niet overal zichtbaar, steile stukken vaak met kabel of ketting. Je loopt zeker en hebt geen hoogtevrees. | Weg nicht überall sichtbar, steile Stellen oft mit Seil oder Kette gesichert. Du bist trittsicher und schwindelfrei. | Path not visible everywhere, steep sections often secured with cable or chain. You are sure-footed and have a head for heights.
Soms geen pad en op plekken je handen nodig. Steil gras, rots of sneeuw. Ervaring in de bergen nodig. | Teils weglos, stellenweise brauchst du die Hände. Steiles Gras, Fels oder Schnee. Bergerfahrung nötig. | Sometimes no path, and you need your hands in places. Steep grass, rock or snow. Mountain experience needed.
Vaak geen pad, met korte makkelijke klimstukken. Bergschoenen en ervaring met touw en pickel nodig. | Oft weglos, mit kurzen leichten Kletterstellen. Bergschuhe und Erfahrung mit Seil und Pickel nötig. | Often no path, with short easy climbing sections. Mountain boots and experience with rope and ice axe needed.
Meestal geen pad, klimstukken tot graad II en erg blootgesteld. Alleen voor ervaren alpinisten. | Meist weglos, Kletterstellen bis Grad II und sehr ausgesetzt. Nur für erfahrene Alpinisten. | Mostly no path, climbing up to grade II and very exposed. For experienced alpinists only.
Voorbeeld: {} | Beispiel: {} | Example: {}
Männlichen naar Kleine Scheidegg | Männlichen zur Kleinen Scheidegg | Männlichen to Kleine Scheidegg
naar de Täschhütte vanaf Täschalp | zur Täschhütte ab Täschalp | to the Täschhütte from Täschalp
naar de Schreckhornhütte | zur Schreckhornhütte | to the Schreckhornhütte
naar de Cabane Dent Blanche | zur Cabane Dent Blanche | to the Cabane Dent Blanche
Tochten laden… | Touren werden geladen… | Loading tours…
De tochten konden niet geladen worden. Herlaad de pagina. | Die Touren konnten nicht geladen werden. Lade die Seite neu. | The tours could not be loaded. Reload the page.
# tocht past bij jou | # Tour passt zu dir | # tour suits you
# tochten passen bij jou | # Touren passen zu dir | # tours suit you
Geen tocht past helemaal | Keine Tour passt ganz | No tour fits completely
Sorteer op | Sortieren nach | Sort by
Past het best | Passt am besten | Best match
Minste dagen | Wenigste Tage | Fewest days
Minste kilometers | Wenigste Kilometer | Fewest kilometres
Minste hoogtemeters | Wenigste Höhenmeter | Least ascent
Makkelijkst | Am leichtesten | Easiest
Goedkoopst per nacht | Am günstigsten pro Nacht | Cheapest per night
Zet een voorkeur wat ruimer, zoals de langste wandeldag of het aantal dagen. | Stell eine Vorgabe etwas weiter ein, zum Beispiel den längsten Wandertag oder die Anzahl Tage. | Loosen one of your preferences, such as the longest walking day or the number of days.
Past bijna | Passt fast | Almost a match
Past niet bij je instellingen | Passt nicht zu deinen Einstellungen | Does not match your settings
Past | Passt | Match
Bijna: {} | Fast: {} | Almost: {}
te moeilijk: tot T# | zu schwierig: bis T# | too difficult: up to T#
gaat over een gletsjer | führt über einen Gletscher | crosses a glacier
heeft een klettersteig | enthält einen Klettersteig | has a via ferrata
ligt in {} | liegt in {} | is in {}
ligt in Zwitserland | liegt in der Schweiz | is in Switzerland
langste dag # uur | längster Tag # Std. | longest day # h
gemiddeld € # per nacht | durchschnittlich € # pro Nacht | € # per night on average
{}, etappe # t/m # | {}, Etappe # bis # | {}, stages # to #
{}, etappe # | {}, Etappe # | {}, stage #
Een deel van de # etappes. {} | Ein Teil der # Etappen. {} | Part of the # stages. {}
Bekijk tocht | Tour ansehen | View tour
Afstand | Strecke | Distance
Hoogtemeters | Höhenmeter | Ascent and descent
Hoogste T | Höchste T-Stufe | Highest T grade
Hutten, per persoon | Hütten, pro Person | Huts, per person
richtprijs | Richtpreis | guide price
Per dag bekijken | Tag für Tag ansehen | View day by day
Lopen | Gehzeit | Walking
Omhoog | Aufstieg | Ascent
Omlaag | Abstieg | Descent
Looptijd | Gehzeit | Time
Stijgen | Aufstieg | Ascent
Moeilijkheid | Schwierigkeit | Difficulty
vanaf de parkeerplaats | ab dem Parkplatz | from the car park
Van en naar de parkeerplaats | Vom und zum Parkplatz | From and to the car park
Terug naar de parkeerplaats | Zurück zum Parkplatz | Back to the car park
Deze schets rekent met 18 tochten uit de echte data. Van langere bekende tochten zoeken we een deel dat past. Elke tocht loopt van parkeerplaats tot parkeerplaats. Is het meer dan een uur lopen naar of van de hut, dan is dat een eigen dag. De bergbeelden zijn getekend uit echte hoogtedata: het uitzicht boven het hoogste punt van elke tocht. Alle prijzen zijn richtprijzen. € 1 is hier CHF 0,92, de koers van de ECB van 24 december 2026. Van gearceerde stukken is de moeilijkheid niet bekend in OpenStreetMap. Die hebben we geschat uit het terrein. | Dieser Entwurf rechnet mit 18 Touren aus den echten Daten. Bei längeren bekannten Touren suchen wir einen passenden Teil. Jede Tour führt von Parkplatz zu Parkplatz. Ist es mehr als eine Stunde zu Fuß zur oder von der Hütte, zählt das als eigener Tag. Die Bergbilder sind aus echten Höhendaten gezeichnet: die Aussicht über dem höchsten Punkt jeder Tour. Alle Preise sind Richtpreise. € 1 entspricht hier CHF 0,92, dem Kurs der EZB vom 24. Dezember 2026. Bei schraffierten Abschnitten ist die Schwierigkeit in OpenStreetMap nicht bekannt. Wir haben sie aus dem Gelände geschätzt. | This draft uses 18 tours from the real data. For longer well-known tours we look for a part that fits. Every tour runs from car park to car park. If it is more than an hour's walk to or from the hut, that counts as a separate day. The mountain pictures are drawn from real elevation data: the view above the highest point of each tour. All prices are guide prices. € 1 is CHF 0.92 here, the ECB rate of 24 December 2026. For hatched sections the difficulty is not known in OpenStreetMap. We estimated it from the terrain.
€ 1 is hier CHF 0,92, de koers van de ECB van 24 december 2026. | € 1 entspricht hier CHF 0,92, dem Kurs der EZB vom 24. Dezember 2026. | € 1 is CHF 0.92 here, the ECB rate of 24 December 2026.

// ---- hoogteprofiel ----
Hoogteprofiel van de hele tocht met hutten, kilometers en moeilijkheid per stuk | Höhenprofil der ganzen Tour mit Hütten, Kilometern und Schwierigkeit je Abschnitt | Elevation profile of the whole tour with huts, kilometres and difficulty per section
Hoogteprofiel van dag # met hutten, kilometers en moeilijkheid per stuk | Höhenprofil von Tag # mit Hütten, Kilometern und Schwierigkeit je Abschnitt | Elevation profile of day # with huts, kilometres and difficulty per section
Hoogteprofiel van de beklimming | Höhenprofil des Aufstiegs | Elevation profile of the climb
Hoogste punt # m | Höchster Punkt # m | Highest point # m
Met de {}, # km | Mit: {}, # km | By {}, # km
Skilijn voor de winter | Skiroute für den Winter | Winter ski route
Geen bekend pad | Kein bekannter Weg | No known path
geen pad | kein Weg | no path
Moeilijkheid onbekend | Schwierigkeit unbekannt | Difficulty unknown
moeilijkheid onbekend | Schwierigkeit unbekannt | difficulty unknown
na # km | nach # km | after # km
na # uur | nach # Std. | after # h
je loopt hier langs | du kommst hier vorbei | you pass by here

// ---- voorgestelde tochten ----
Klassieke rondtocht door de Stubaier Alpen. Veel klimmen en dalen, enkele beveiligde stukken. | Klassische Rundtour durch die Stubaier Alpen. Viel Auf und Ab, einige gesicherte Stellen. | Classic circuit through the Stubai Alps. Lots of ups and downs, a few secured sections.
Zillertal: hooggelegen panoramapad langs de gletsjers van de Zillertaler Alpen. | Zillertal: hoch gelegener Panoramaweg entlang der Gletscher der Zillertaler Alpen. | Zillertal: high panoramic trail along the glaciers of the Zillertal Alps.
Oost-Tirol: langs de zuidkant van de Großvenediger. | Osttirol: entlang der Südseite des Großvenedigers. | East Tyrol: along the south side of the Großvenediger.
Tirol: lange, ruige hoogteroute door de Lechtaler Alpen. | Tirol: langer, wilder Höhenweg durch die Lechtaler Alpen. | Tyrol: long, rugged high route through the Lechtal Alps.
Ötztal: van de Breslauer Hütte onder de Wildspitze naar de Similaunhütte op de grens met Zuid-Tirol. | Ötztal: von der Breslauer Hütte unter der Wildspitze zur Similaunhütte an der Grenze zu Südtirol. | Ötztal: from the Breslauer Hütte below the Wildspitze to the Similaunhütte on the border with South Tyrol.
Rondom de Grossglockner | Rund um den Großglockner | Around the Grossglockner
Hohe Tauern: van hut naar hut rond de hoogste berg van Oostenrijk. | Hohe Tauern: von Hütte zu Hütte rund um den höchsten Berg Österreichs. | Hohe Tauern: hut to hut around the highest mountain in Austria.
Dolomieten: de beroemdste huttentocht van de Dolomieten, van Braies naar het zuiden. | Dolomiten: die berühmteste Hüttentour der Dolomiten, von Prags nach Süden. | Dolomites: the most famous hut tour in the Dolomites, from Braies to the south.
Haute Route, wandelvariant | Haute Route, Wandervariante | Haute Route, hiking version
Wallis: het hutten-deel van de Walker's Haute Route, met de Lac des Dix en de ladders van de Pas de Chèvre. | Wallis: der Hüttenteil der Walker's Haute Route, mit dem Lac des Dix und den Leitern am Pas de Chèvre. | Valais: the hut section of the Walker's Haute Route, with the Lac des Dix and the ladders of the Pas de Chèvre.
Rondje {} | Runde {} | {} circuit
Van hut naar hut rond de Sulzfluh en de Drei Türme, op de grens van Zwitserland en Vorarlberg. | Von Hütte zu Hütte rund um die Sulzfluh und die Drei Türme, an der Grenze zwischen der Schweiz und Vorarlberg. | Hut to hut around the Sulzfluh and the Drei Türme, on the border of Switzerland and Vorarlberg.
Over de graatpaden tussen het Kleinwalsertal en de Allgäuer Alpen. | Über die Gratwege zwischen dem Kleinwalsertal und den Allgäuer Alpen. | Along the ridge paths between the Kleinwalsertal and the Allgäu Alps.
Drie dagen op de grens van Frankrijk en Italië, langs hoge meren en brede cols. | Drei Tage an der Grenze zwischen Frankreich und Italien, vorbei an Bergseen und über breite Pässe. | Three days on the border of France and Italy, past high lakes and over broad passes.
Korte dagen boven Vallorcine, met uitzicht op het Mont Blanc-massief. | Kurze Tage oberhalb von Vallorcine, mit Blick auf das Mont-Blanc-Massiv. | Short days above Vallorcine, with views of the Mont Blanc massif.
Zuidelijke Alpen op de grens van Frankrijk en Piëmont, rond het Argentera-massief. | Südalpen an der Grenze zwischen Frankreich und dem Piemont, rund um das Argentera-Massiv. | Southern Alps on the border of France and Piedmont, around the Argentera massif.
Salzburgerland: rustige bergpaden, met de start bij een groot bergmeer. | Salzburger Land: ruhige Bergwege, mit Start an einem großen Bergsee. | Salzburg region: quiet mountain paths, starting at a large mountain lake.
Piëmont: groene dalen en almen onder de Monte Rosa. | Piemont: grüne Täler und Almen unterhalb des Monte Rosa. | Piedmont: green valleys and alpine pastures below Monte Rosa.
Lombardije: van stuwmeer naar stuwmeer in de Bergamasker Alpen. | Lombardei: von Stausee zu Stausee in den Bergamasker Alpen. | Lombardy: from reservoir to reservoir in the Bergamo Alps.
Karinthië en Stiermarken: ronde, open bergruggen en korte dagen. | Kärnten und Steiermark: runde, offene Bergrücken und kurze Tage. | Carinthia and Styria: rounded, open ridges and short days.
Langs de dalen en de gletsjerranden achter de Krimmler watervallen. | Durch die Täler und entlang der Gletscherränder hinter den Krimmler Wasserfällen. | Through the valleys and along the glacier edges behind the Krimml waterfalls.

// ---- kaart: knoppen, lagen en pop-ups ----
© OpenStreetMap-bijdragers | © OpenStreetMap-Mitwirkende | © OpenStreetMap contributors
Hellingshoek | Hangneigung | Slope angle
Hulpmiddel, geen lawinebeoordeling. | Hilfsmittel, keine Lawinenbeurteilung. | An aid, not an avalanche assessment.
Noorden boven | Norden oben | North up
Kaartlagen | Kartenebenen | Map layers
Kaartlagen: luchtfoto, hellingen en 3D | Kartenebenen: Luftbild, Hangneigung und 3D | Map layers: aerial photo, slopes and 3D
Luchtfoto | Luftbild | Aerial photo
Hellingen | Hangneigung | Slopes
steil terrein, lawinegevaar | steiles Gelände, Lawinengefahr | steep terrain, avalanche danger
draaien en kantelen: sleep met de rechtermuisknop | drehen und neigen: mit der rechten Maustaste ziehen | rotate and tilt: drag with the right mouse button
draaien en kantelen: met twee vingers | drehen und neigen: mit zwei Fingern | rotate and tilt: with two fingers
Inzoomen | Vergrößern | Zoom in
Uitzoomen | Verkleinern | Zoom out
Hele Alpen tonen | Ganze Alpen zeigen | Show the whole Alps
Laatst bijgewerkt in OpenStreetMap: | Zuletzt aktualisiert in OpenStreetMap: | Last updated in OpenStreetMap:
klik om erheen te lopen | klicken, um dorthin zu gehen | click to walk there
# beklimming | # Aufstieg | # climb
# beklimmingen | # Aufstiege | # climbs
geen route bekend | keine Route bekannt | no route known
De laatste # km (blauwgroen) is een skilijn voor de winter, geen wandelroute. | Die letzten # km (blaugrün) sind eine Skiroute für den Winter, kein Wanderweg. | The last # km (teal) is a winter ski route, not a hiking route.
Dit is een skilijn voor de winter, geen wandelroute. | Das ist eine Skiroute für den Winter, kein Wanderweg. | This is a winter ski route, not a hiking route.
Tot daar volg je het gewone pad. | Bis dahin folgst du dem normalen Weg. | Up to there you follow the normal path.
In de zomer loopt de weg vaak anders. | Im Sommer verläuft der Weg oft anders. | In summer the way is often different.
Controleer lawinegevaar, spleten en omstandigheden, en reken op meer tijd. | Prüfe Lawinengefahr, Spalten und Verhältnisse und rechne mit mehr Zeit. | Check avalanche danger, crevasses and conditions, and allow more time.
Skischaal: | Skiskala: | Ski scale:
Bron: ©swisstopo, met de SAC. | Quelle: ©swisstopo, mit dem SAC. | Source: ©swisstopo, with the SAC.
Bekijk de skitour bij de SAC | Skitour beim SAC ansehen | View the ski tour at the SAC
{} bij de SAC | {} beim SAC | {} at the SAC
De blauwgroene lijn is een skilijn voor de winter, geen wandelroute. | Die blaugrüne Linie ist eine Skiroute für den Winter, kein Wanderweg. | The teal line is a winter ski route, not a hiking route.
Het bekende pad stopt # m voor de top. | Der bekannte Weg endet # m vor dem Gipfel. | The known path stops # m before the summit.
Het laatste stuk staat niet op de kaart: er kan een gletsjer of klimmen in zitten. Zoek het op in een gids of kaart. | Das letzte Stück ist nicht auf der Karte: Es kann über einen Gletscher oder durch Kletterstellen führen. Schau in einem Führer oder einer Karte nach. | The last part is not on the map: it may involve a glacier or climbing. Look it up in a guidebook or map.
Dat stuk staat niet op de kaart: er kan een gletsjer of klimmen in zitten. Zoek het op in een gids of kaart. | Dieses Stück ist nicht auf der Karte: Es kann über einen Gletscher oder durch Kletterstellen führen. Schau in einem Führer oder einer Karte nach. | That part is not on the map: it may involve a glacier or climbing. Look it up in a guidebook or map.
pad stopt # m voor de top | Weg endet # m vor dem Gipfel | path stops # m before the summit
Niet vanaf een hut | Nicht ab einer Hütte | Not from a hut
terug # uur | zurück # Std. | return # h
past niet bij je filters | passt nicht zu deinen Filtern | does not match your filters
Geen route bekend: er ligt in OpenStreetMap geen pad tot in de buurt van de top, en er is geen skitour bekend. | Keine Route bekannt: In OpenStreetMap führt kein Weg bis in die Nähe des Gipfels, und es ist keine Skitour bekannt. | No route known: OpenStreetMap has no path close to the summit, and no ski tour is known.
Tocht: {} → top | Tour: {} → Gipfel | Tour: {} → summit
Gegevens van de hut | Angaben zur Hütte | Hut details
Tijden enkele reis zonder pauzes, over de paden in OpenStreetMap tot vlak bij de top. Het laatste stuk kan zwaarder zijn dan de paden laten zien. | Zeiten für eine Richtung ohne Pausen, auf den Wegen in OpenStreetMap bis kurz vor den Gipfel. Das letzte Stück kann schwerer sein, als die Wege zeigen. | One-way times without breaks, on the paths in OpenStreetMap to just below the summit. The last part may be harder than the paths suggest.
Het laatste stuk is een skilijn voor de winter. Lees de waarschuwing bij de tocht. | Das letzte Stück ist eine Skiroute für den Winter. Lies die Warnung bei der Tour. | The last part is a winter ski route. Read the warning with the tour.
Het bekende pad stopt voor de top; het laatste stuk staat niet op de kaart. | Der bekannte Weg endet vor dem Gipfel; das letzte Stück ist nicht auf der Karte. | The known path stops before the summit; the last part is not on the map.
Naar de top van de {}. Klik daarna waar je heen loopt. | Zum Gipfel: {}. Klicke danach an, wohin du gehst. | To the summit of {}. Then click where you are walking to.
Sneller met de lift | Schneller mit dem Lift | Faster by lift
# uur in plaats van # | # Std. statt # | # h instead of #
naar {} | nach {} | to {}
Klik om de lift te nemen | Klicken, um den Lift zu nehmen | Click to take the lift
Klik om deze kant op te gaan | Klicken, um hierhin zu gehen | Click to go this way
via {} | über {} | via {}
met de lift, # sneller | mit dem Lift, # schneller | by lift, # faster
Uitstappen | Aussteigen | Get off
Uitstappen: {} | Aussteigen: {} | Get off: {}
Hier uitstappen: {} | Hier aussteigen: {} | Get off here: {}
Halte zonder naam | Haltestelle ohne Namen | Stop without a name
Ergens anders uitstappen? Klik op de kaart op een halte van de lijn. | Woanders aussteigen? Klicke auf der Karte auf eine Haltestelle der Linie. | Get off somewhere else? Click a stop of the line on the map.
# haltes | # Haltestellen | # stops
{} van je auto | {} von deinem Auto | {} from your car
{} van {} | {} von {} | {} from {}
voorgesteld | vorgeschlagen | suggested
(looproute uitrekenen…) | (Fußweg wird berechnet…) | (working out the walk…)

// ---- kaart: filters ----
Filters | Filter | Filters
Filters voor de kaart | Filter für die Karte | Map filters
# filters aan | # Filter aktiv | # filters on
Filters inklappen | Filter einklappen | Collapse filters
Wat niet past | Was nicht passt | What does not match
Rest grijs | Rest grau | Grey out rest
Rest verbergen | Rest ausblenden | Hide rest
Regio | Region | Region
# regio’s | # Regionen | # regions
overal | überall | everywhere
Hoogte van de hut | Höhe der Hütte | Altitude of the hut
Van en tot | Von und bis | From and to
Laagste hut | Niedrigste Hütte | Lowest hut
Hoogste hut | Höchste Hütte | Highest hut
alle hoogtes | alle Höhen | all altitudes
tot # m | bis # m | up to # m
vanaf # m | ab # m | from # m
# tot # m | # bis # m | # to # m
Routes | Routen | Routes
Routes tot en met | Routen bis | Routes up to
Etappes van hut tot hut die langer duren, vallen weg. | Etappen von Hütte zu Hütte, die länger dauern, fallen weg. | Hut-to-hut stages that take longer are left out.
Over een gletsjer | Über einen Gletscher | Across a glacier
Met klettersteig | Mit Klettersteig | With via ferrata
Richtprijs per nacht | Richtpreis pro Nacht | Guide price per night
Hoogstens | Höchstens | At most
als lid van een alpenvereniging | als Mitglied eines Alpenvereins | as a member of an alpine club
zonder lidmaatschap | ohne Mitgliedschaft | without membership
voor leden van een alpenvereniging. | für Mitglieder eines Alpenvereins. | for members of an alpine club.
zonder lidmaatschap van een alpenvereniging. | ohne Mitgliedschaft in einem Alpenverein. | without alpine club membership.
Te doen bij de hut | Aktivitäten bei der Hütte | Things to do near the hut
Gletsjer vlakbij | Gletscher in der Nähe | Glacier nearby
binnen # km, # hutten | im Umkreis von # km, # Hütten | within # km, # huts
Klettersteig vlakbij | Klettersteig in der Nähe | Via ferrata nearby
binnen # km of naar een top, # hutten | im Umkreis von # km oder zu einem Gipfel, # Hütten | within # km or to a summit, # huts
Een top beklimmen | Einen Gipfel besteigen | Climb a summit
vanaf de hut, # hutten | ab der Hütte, # Hütten | from the hut, # huts
Naar de top hoogstens | Zum Gipfel höchstens | To the summit at most
Looptijd van de hut naar de top, zonder terugweg. Ook de moeilijkheid bij Routes telt. | Gehzeit von der Hütte zum Gipfel, ohne Rückweg. Auch die Schwierigkeit unter Routen zählt. | Walking time from the hut to the summit, excluding the return. The difficulty under Routes also counts.
Looptijd van de hut naar de top, zonder terugweg. | Gehzeit von der Hütte zum Gipfel, ohne Rückweg. | Walking time from the hut to the summit, excluding the return.
Verder | Weiteres | More
Alleen met parkeerplek in de buurt | Nur mit Parkplatz in der Nähe | Only with parking nearby
Alleen met reserveerlink | Nur mit Reservierungslink | Only with booking link
Alleen hutten met foto | Nur Hütten mit Foto | Only huts with a photo
Op de kaart | Auf der Karte | On the map
Huttenroutes | Hüttenrouten | Hut routes
Bivakken (onbemand) | Biwaks (unbewirtschaftet) | Bivouacs (unstaffed)
Parkeerplaatsen | Parkplätze | Car parks
Bushaltes en stations | Bushaltestellen und Bahnhöfe | Bus stops and stations
Alle filters wissen | Alle Filter löschen | Clear all filters
van # hutten en | von # Hütten und | of # huts and
van # routes passen. | von # Routen passen. | of # routes match.
top tot # uur | Gipfel bis # Std. | summit up to # h
dag tot # uur | Tag bis # Std. | day up to # h
geen gletsjer | kein Gletscher | no glacier
geen klettersteig | kein Klettersteig | no via ferrata
alle | alle | all
met {} | mit {} | with {}
parkeerplek | Parkplatz | parking
reserveerlink | Reservierungslink | booking link
foto | Foto | photo

// ---- kaart: waarom een hut niet past ----
hij ligt in {}, en die regio staat niet aan in je filter | sie liegt in {}, und diese Region ist in deinem Filter nicht aktiv | it is in {}, and that region is not on in your filter
hij ligt op # m, buiten je filter op hoogte (# tot # m) | sie liegt auf # m, außerhalb deines Höhenfilters (# bis # m) | it is at # m, outside your altitude filter (# to # m)
een nacht kost € #, meer dan je maximum van € # | eine Nacht kostet € #, mehr als dein Maximum von € # | a night costs € #, more than your maximum of € #
er is geen parkeerplaats bekend | es ist kein Parkplatz bekannt | no car park is known
je kunt hem niet online reserveren | du kannst sie nicht online reservieren | you cannot book it online
er ligt geen gletsjer in de buurt | es gibt keinen Gletscher in der Nähe | there is no glacier nearby
er is geen klettersteig in de buurt | es gibt keinen Klettersteig in der Nähe | there is no via ferrata nearby
er is geen top in de buurt die bij je filters past | es gibt keinen Gipfel in der Nähe, der zu deinen Filtern passt | there is no summit nearby that matches your filters
het stuk naar {} is T#, zwaarder dan je filter (tot en met T#) | der Abschnitt nach {} ist T#, schwerer als dein Filter (bis T#) | the section to {} is T#, harder than your filter (up to T#)
het stuk naar {} gaat over een gletsjer | der Abschnitt nach {} führt über einen Gletscher | the section to {} crosses a glacier
het stuk naar {} is een klettersteig | der Abschnitt nach {} ist ein Klettersteig | the section to {} is a via ferrata
Er is in deze schets geen route van {} naar {}, ook niet met # hutten ertussen. | In diesem Entwurf gibt es keine Route von {} nach {}, auch nicht mit # Hütten dazwischen. | This draft has no route from {} to {}, not even with # huts in between.
De snelste weg vanaf {} is | Der schnellste Weg ab {} dauert | The fastest way from {} takes
lopen. Dat is langer dan je langste wandeldag van | zu Fuß. Das ist länger als dein längster Wandertag von | on foot. That is longer than your longest walking day of
lopen (via {}). Dat is langer dan je langste wandeldag van | zu Fuß (über {}). Das ist länger als dein längster Wandertag von | on foot (via {}). That is longer than your longest walking day of
(filter Langste wandeldag). | (Filter Längster Wandertag). | (filter Longest walking day).
lopen. Dat is langer dan 10 uur, het meeste voor één dag in deze schets. | zu Fuß. Das ist länger als 10 Std., das Maximum für einen Tag in diesem Entwurf. | on foot. That is longer than 10 h, the maximum for one day in this draft.
lopen (via {}). Dat is langer dan 10 uur, het meeste voor één dag in deze schets. | zu Fuß (über {}). Das ist länger als 10 Std., das Maximum für einen Tag in diesem Entwurf. | on foot (via {}). That is longer than 10 h, the maximum for one day in this draft.
{} past niet bij je filters | {} passt nicht zu deinen Filtern | {} does not match your filters
{} haal je niet in één dag | {} schaffst du nicht an einem Tag | {} is too far for one day
Daarnaast past dit niet bij je filters: | Außerdem passt das nicht zu deinen Filtern: | This does not match your filters either:
Waarom: | Warum: | Why:
Kies eerst een hut ertussen om te overnachten. | Wähle zuerst eine Hütte dazwischen zum Übernachten. | First choose a hut in between to stay overnight.
Kies eerst een hut ertussen om te overnachten, of zet je langste wandeldag hoger. | Wähle zuerst eine Hütte dazwischen zum Übernachten oder erhöhe deinen längsten Wandertag. | First choose a hut in between to stay overnight, or raise your longest walking day.
Toch toevoegen | Trotzdem hinzufügen | Add anyway
Over de paden | Über die Wege | Along the paths
Nieuwe tocht hier | Neue Tour hier | New tour here
Gegevens | Angaben | Details
Deze hut past niet bij je filters. | Diese Hütte passt nicht zu deinen Filtern. | This hut does not match your filters.
Deze hut past niet bij je filters, dus hij staat niet op de kaart. | Diese Hütte passt nicht zu deinen Filtern und steht deshalb nicht auf der Karte. | This hut does not match your filters, so it is not on the map.

// ---- kaart: meldingen ----
Naar deze top is geen wandelroute bekend: er ligt in OpenStreetMap geen pad tot in de buurt. Klik op de top om te zien of er wel een skitour (winter) is. | Zu diesem Gipfel ist keine Wanderroute bekannt: In OpenStreetMap führt kein Weg bis in die Nähe. Klicke auf den Gipfel, um zu sehen, ob es eine Skitour (Winter) gibt. | No hiking route to this summit is known: OpenStreetMap has no path close to it. Click the summit to see whether there is a ski tour (winter).
Dit punt ligt te ver van het vorige punt (meer dan 20 km hemelsbreed). Klik eerst een punt daartussen. | Dieser Punkt liegt zu weit vom vorigen entfernt (mehr als 20 km Luftlinie). Klicke zuerst einen Punkt dazwischen an. | This point is too far from the previous one (more than 20 km as the crow flies). First click a point in between.
Er ligt geen pad of weg in de buurt van dit punt. Klik dichter bij een pad. | In der Nähe dieses Punktes gibt es keinen Weg und keine Straße. Klicke näher an einem Weg. | There is no path or road near this point. Click closer to a path.
Ik vind geen verbinding over de paden tussen deze twee punten. | Ich finde keine Verbindung über die Wege zwischen diesen zwei Punkten. | I cannot find a connection along the paths between these two points.
Hier zijn geen paden gevonden. | Hier wurden keine Wege gefunden. | No paths found here.
Route over de paden berekenen… | Route über die Wege wird berechnet… | Calculating route along the paths…
De route kon niet berekend worden. | Die Route konnte nicht berechnet werden. | The route could not be calculated.
Punt bij {} | Punkt bei {} | Point near {}
Eigen punt | Eigener Punkt | Custom point
Op die plek ligt geen pad. Het punt staat nu op het dichtstbijzijnde pad, # m verderop. | An dieser Stelle gibt es keinen Weg. Der Punkt liegt jetzt auf dem nächsten Weg, # m entfernt. | There is no path at that spot. The point is now on the nearest path, # m away.
Naar bushalte {}: # uur. | Zur Bushaltestelle {}: # Std. | To bus stop {}: # h.
Naar bushalte {}: # uur, met een stuk door een tunnel. | Zur Bushaltestelle {}: # Std., mit einem Stück durch einen Tunnel. | To bus stop {}: # h, with a stretch through a tunnel.
Naar station {}: # uur. | Zum Bahnhof {}: # Std. | To station {}: # h.
Naar station {}: # uur, met een stuk door een tunnel. | Zum Bahnhof {}: # Std., mit einem Stück durch einen Tunnel. | To station {}: # h, with a stretch through a tunnel.
Ik vind geen bushalte of station binnen 8 km dat je over de paden of langs de weg bereikt. | Ich finde keine Bushaltestelle und keinen Bahnhof im Umkreis von 8 km, die du über die Wege oder entlang der Straße erreichst. | I cannot find a bus stop or station within 8 km that you can reach along the paths or the road.
Terug over de beklimming naar {}. | Zurück über den Aufstiegsweg nach {}. | Back down the climb to {}.
Hier is geen standaardroute, dus ik heb hem over de paden berekend. | Hier gibt es keine Standardroute, deshalb habe ich sie über die Wege berechnet. | There is no standard route here, so I calculated it along the paths.
Van deze lift ken ik de stations niet. | Von diesem Lift kenne ich die Stationen nicht. | I do not know the stations of this lift.
Met de {}. Klik nu waar je daarna heen loopt. | Mit: {}. Klicke jetzt an, wohin du danach gehst. | By {}. Now click where you walk to next.
Met de {} naar {}. | Mit: {} nach {}. | By {} to {}.
Terug naar {}: # uur. | Zurück nach {}: # Std. | Back to {}: # h.
Terug naar je auto: # uur. | Zurück zu deinem Auto: # Std. | Back to your car: # h.
Ik vind geen dorp binnen 8 km dat je over de paden bereikt. | Ich finde kein Dorf im Umkreis von 8 km, das du über die Wege erreichst. | I cannot find a village within 8 km that you can reach along the paths.
Parkeerplaats aangegeven. | Parkplatz angegeben. | Car park set.
Extra dag toegevoegd. | Zusätzlicher Tag hinzugefügt. | Extra day added.
Rustdag toegevoegd. | Ruhetag hinzugefügt. | Rest day added.
Klik op de kaart om hierheen te lopen. | Klicke auf die Karte, um hierher zu gehen. | Click the map to walk here.
Klik op de top om hem aan je tocht toe te voegen. | Klicke auf den Gipfel, um ihn zu deiner Tour hinzuzufügen. | Click the summit to add it to your tour.
"{}" is opgeslagen. Je vindt hem ook in het Tochtoverzicht. | „{}“ ist gespeichert. Du findest sie auch in der Tourübersicht. | "{}" has been saved. You can also find it in the Tour overview.
Deze tocht is nog niet opgeslagen. Weggooien? | Diese Tour ist noch nicht gespeichert. Verwerfen? | This tour has not been saved yet. Discard it?
"{}" verwijderen? | „{}“ löschen? | Delete "{}"?
"{}" is verwijderd. | „{}“ wurde gelöscht. | "{}" has been deleted.

// ---- kaart: Mijn tochten ----
Jouw tocht | Deine Tour | Your tour
Mijn tochten | Meine Touren | My tours
Mijn tochten (#) | Meine Touren (#) | My tours (#)
‹ Mijn tochten | ‹ Meine Touren | ‹ My tours
Terug naar mijn tochten | Zurück zu meinen Touren | Back to my tours
Mijn eigen tocht | Meine eigene Tour | My own tour
Paneel inklappen | Bereich einklappen | Collapse panel
Kies de volgende hut. | Wähle die nächste Hütte. | Choose the next hut.
Kies de eerste hut. | Wähle die erste Hütte. | Choose the first hut.
{} bekijken | {} ansehen | View {}
{} gekozen | {} ausgewählt | {} selected
Plek op de kaart gekozen | Ort auf der Karte ausgewählt | Spot on the map selected
Open een tocht, of klik op een hut voor een nieuwe. | Öffne eine Tour oder klicke auf eine Hütte für eine neue. | Open a tour, or click a hut to start a new one.
Nog leeg. Klik op een hut om te beginnen. | Noch leer. Klicke auf eine Hütte, um zu beginnen. | Still empty. Click a hut to begin.
Hoogte | Höhe | Altitude
Vlak bij de hut | Direkt bei der Hütte | Right by the hut
vlak bij de hut. | direkt bei der Hütte. | right by the hut.
# km lopen | # km zu Fuß | # km on foot
# uur lopen | # Std. zu Fuß | # h on foot
Geen parkeerplek gevonden | Kein Parkplatz gefunden | No car park found
Een plek op de kaart | Ein Ort auf der Karte | A spot on the map
Kom je met de bus of trein? Begin hier je tocht. | Kommst du mit Bus oder Bahn? Starte deine Tour hier. | Coming by bus or train? Start your tour here.
Parkeerplaats: {} | Parkplatz: {} | Car park: {}
Begin hier een tocht. Ik leg het begin op het dichtstbijzijnde pad; daarna klik je de hutten of plekken aan waar je heen loopt. | Starte hier eine Tour. Ich setze den Start auf den nächsten Weg; danach klickst du die Hütten oder Orte an, zu denen du gehst. | Start a tour here. I put the start on the nearest path; then you click the huts or spots you want to walk to.
Tocht vanaf hier | Tour ab hier | Tour from here
Begin hier een nieuwe tocht | Hier eine neue Tour starten | Start a new tour here
Alle gegevens | Alle Angaben | All details
niet opgeslagen | nicht gespeichert | not saved
nog geen etappes, vanaf {} | noch keine Etappen, ab {} | no stages yet, from {}
vanaf {} | ab {} | from {}
Nieuwe tocht? Klik op de kaart op de hut waar je wilt beginnen. | Neue Tour? Klicke auf der Karte auf die Hütte, bei der du starten willst. | New tour? Click the hut on the map where you want to start.
Nog geen tochten | Noch keine Touren | No tours yet
Hier komen de tochten die je zelf maakt. Het is leeg, omdat je nog geen hut hebt aangeklikt. | Hier erscheinen die Touren, die du selbst planst. Es ist leer, weil du noch keine Hütte angeklickt hast. | The tours you make will appear here. It is empty because you have not clicked a hut yet.
Klik op de kaart op de hut waar je wilt beginnen. | Klicke auf der Karte auf die Hütte, bei der du starten willst. | Click the hut on the map where you want to start.
Geef je tocht een naam. | Gib deiner Tour einen Namen. | Give your tour a name.
Klik steeds de volgende hut aan. Die hebben een rode ring. | Klicke jeweils die nächste Hütte an. Sie haben einen roten Ring. | Keep clicking the next hut. Those have a red ring.
Importeren | Importieren | Import
Exporteren | Exportieren | Export
Alle # exporteren | Alle # exportieren | Export all #
Een tochtbestand (.json) om te bewaren of aan iemand te sturen. Alleen opgeslagen tochten gaan mee. | Eine Tourdatei (.json) zum Aufbewahren oder Verschicken. Nur gespeicherte Touren sind dabei. | A tour file (.json) to keep or send to someone. Only saved tours are included.
met de lift | mit dem Lift | by lift
hoogste punt | höchster Punkt | highest point
hutten | Hütten | huts
uur | Std. | h
dag | Tag | day
dagen | Tage | days
Bewerken | Bearbeiten | Edit
Exporteren naar een bestand | In eine Datei exportieren | Export to a file
Tocht verwijderen | Tour löschen | Delete tour
Tocht vanaf {} | Tour ab {} | Tour from {}
Naamloze tocht | Tour ohne Namen | Unnamed tour
Zelf gemaakt op de kaart, vanaf {}. | Selbst auf der Karte geplant, ab {}. | Made on the map, starting from {}.

// ---- kaart: een tocht bewerken ----
Tocht bewerken | Tour bearbeiten | Edit tour
Nieuwe tocht | Neue Tour | New tour
Geef je tocht een naam | Gib deiner Tour einen Namen | Give your tour a name
Naam van je tocht | Name deiner Tour | Name of your tour
Start bij | Start bei | Start at
Volgende hut | Nächste Hütte | Next hut
Eerste hut | Erste Hütte | First hut
De laatste etappe van je tocht weghalen | Die letzte Etappe deiner Tour entfernen | Remove the last stage of your tour
Laatste etappe | Letzte Etappe | Last stage
Wijzigen | Ändern | Change
Met de bus terug | Mit dem Bus zurück | Back by bus
Met de trein terug | Mit dem Zug zurück | Back by train
{} terug naar je auto. | {} zurück zu deinem Auto. | {} back to your car.
{} terug naar {}. | {} zurück nach {}. | {} back to {}.
Bus of trein | Bus oder Zug | Bus or train
Vertrektijden in de reisplanner ↗ | Abfahrtszeiten im Reiseplaner ↗ | Departure times in the journey planner ↗
Je auto staat vlakbij de halte. | Dein Auto steht nahe der Haltestelle. | Your car is close to the stop.
Buslijn zoeken… | Buslinie suchen… | Looking for the bus line…
Geen lijn gevonden in OpenStreetMap. | Keine Linie in OpenStreetMap gefunden. | No line found in OpenStreetMap.
In | Ein | On
Uit | Aus | Off
{} naar je auto | {} zu deinem Auto | {} to your car
{} naar {} | {} nach {} | {} to {}
Andere halte? Klik hem aan op de kaart. | Andere Haltestelle? Klicke sie auf der Karte an. | Another stop? Click it on the map.
Vanaf {} | Ab {} | From {}
Je loopt door bij | Du gehst weiter bei | You keep walking at
Toch slapen in {} | Doch in {} übernachten | Stay at {} after all
Naar {} | Nach {} | To {}
Niet slapen, doorlopen | Nicht übernachten, weitergehen | Don't stay, keep walking
Je slaapt niet in {}, je loopt door | Du übernachtest nicht in {}, du gehst weiter | You don't stay at {}, you keep walking
Eind van je tocht verplaatst naar de parkeerplaats. | Ende deiner Tour zum Parkplatz verschoben. | End of your tour moved to the car park.
Begin en eind van je tocht verplaatst naar de parkeerplaats. | Start und Ende deiner Tour zum Parkplatz verschoben. | Start and end of your tour moved to the car park.
Dit kun je niet ongedaan maken. | Das lässt sich nicht rückgängig machen. | This cannot be undone.
Verwijderen | Löschen | Delete
Niet verwijderen | Nicht löschen | Keep it
Elke dag met hoogteprofiel en liften | Jeder Tag mit Höhenprofil und Liften | Every day with elevation profile and lifts
Per dag | Tag für Tag | Day by day
langs {} | vorbei an {} | past {}
Sneller met de {} naar {}: | Schneller mit: {} nach {}: | Faster by {} to {}:
in plaats van # | statt # | instead of #
Hoogteprofiel van dag # | Höhenprofil von Tag # | Elevation profile of day #
Lopen of met de lift | Zu Fuß oder mit dem Lift | On foot or by lift
Met de lift | Mit dem Lift | By lift
Te voet | Zu Fuß | On foot
Te voet naar {}. | Zu Fuß nach {}. | On foot to {}.
Bekijk de opties: lopen, bus of trein. | Sieh dir die Möglichkeiten an: zu Fuß, Bus oder Bahn. | See the options: walk, bus or train.
Zo teruglopen | So zurückgehen | Walk back this way
Je tocht | Deine Tour | Your tour
Terug naar je tocht | Zurück zu deiner Tour | Back to your tour
Lopen naar {} | Zu Fuß nach {} | Walk to {}
Vanaf {} naar {}. | Von {} nach {}. | From {} to {}.
Vanaf {}. | Von {}. | From {}.
Je tocht eindigt al bij je auto. | Deine Tour endet schon bei deinem Auto. | Your tour already ends at your car.
Je tocht eindigt al bij de start. | Deine Tour endet schon am Start. | Your tour already ends at the start.
Looproute uitrekenen… | Fußweg wird berechnet… | Working out the walk…
Lopen gaat niet goed: {} is # km hemelsbreed hiervandaan. | Zu Fuß geht es schlecht: {} ist # km Luftlinie von hier. | Walking doesn't work well: {} is # km from here as the crow flies.
Vandaag samen # uur. | Heute zusammen # Std. | Today # h in total.
Let op: {}. | Achtung: {}. | Note: {}.
Parkeerplaats verplaatst. | Parkplatz verschoben. | Car park moved.
Begin van je tocht verplaatst naar de parkeerplaats. | Start deiner Tour zum Parkplatz verschoben. | Start of your tour moved to the car park.
waar zet je de auto neer? | wo stellst du das Auto ab? | where do you leave the car?
Een andere hut of plek? Klik hem aan op de kaart. | Eine andere Hütte oder ein anderer Ort? Klicke auf der Karte darauf. | Another hut or place? Click it on the map.
Hoogteprofiel van de laatste etappe | Höhenprofil der letzten Etappe | Elevation profile of the last stage
↶ Etappe weghalen | ↶ Etappe entfernen | ↶ Remove stage
je slaapt hier niet, je loopt door | du übernachtest hier nicht, du gehst weiter | you don't stay here, you walk on
↶ {} weghalen | ↶ {} entfernen | ↶ Remove {}
je tocht | deine Tour | your tour
kan hierna (wijs aan of klik) | als Nächstes möglich (zeigen oder klicken) | possible next (point or click)
Toon nog # buurhut | # weitere Nachbarhütte zeigen | Show # more nearby hut
Toon nog # buurhutten | # weitere Nachbarhütten zeigen | Show # more nearby huts
Vanaf hier zijn er geen standaardroutes. Klik op een hut of een plek op de kaart: ik bereken de route over de paden. | Ab hier gibt es keine Standardrouten. Klicke auf eine Hütte oder einen Ort auf der Karte: Ich berechne die Route über die Wege. | There are no standard routes from here. Click a hut or a spot on the map and I will calculate the route along the paths.
# hut verder weg, langs een hut onderweg | # Hütte weiter weg, an einer Hütte vorbei | # hut further away, passing a hut on the way
# hutten verder weg, langs een hut onderweg | # Hütten weiter weg, an einer Hütte vorbei | # huts further away, passing a hut on the way
Je slaapt niet in de hut ertussen, maar loopt erlangs, bijvoorbeeld voor de lunch. Alleen hutten die je binnen je langste wandeldag haalt (# uur). | Du übernachtest nicht in der Hütte dazwischen, sondern gehst daran vorbei, zum Beispiel zum Mittagessen. Nur Hütten, die du innerhalb deines längsten Wandertags erreichst (# Std.). | You do not sleep at the hut in between but walk past it, for example for lunch. Only huts you can reach within your longest walking day (# h).
Staat je hut er niet bij? Klik hem aan op de kaart: ik reken over de paden. Andere weg? Sleep de lijn naar een ander pad. Met een lift mee? Klik op de lift. | Ist deine Hütte nicht dabei? Klicke sie auf der Karte an: Ich rechne über die Wege. Anderer Weg? Ziehe die Linie auf einen anderen Weg. Mit einem Lift fahren? Klicke auf den Lift. | Is your hut not listed? Click it on the map and I will calculate along the paths. Different way? Drag the line to another path. Taking a lift? Click the lift.
langer dan je langste wandeldag | länger als dein längster Wandertag | longer than your longest walking day
langer dan je langste wandeldag (#) | länger als dein längster Wandertag (#) | longer than your longest walking day (#)
{} (terug naar de start) | {} (zurück zum Start) | {} (back to the start)
Terug naar je auto | Zurück zu deinem Auto | Back to your car
Terug naar de start | Zurück zum Start | Back to the start
vandaag samen # uur | heute insgesamt # Std. | # h in total today
# km door het dal | # km durch das Tal | # km through the valley
Weer | Wetter | Weather
Dag voor dag | Tag für Tag | Day by day
Looptijden zonder pauzes, van hut tot hut. | Gehzeiten ohne Pausen, von Hütte zu Hütte. | Walking times without breaks, from hut to hut.
met de {} omhoog, ongeveer # uur met wachten | mit: {} bergauf, etwa # Std. mit Wartezeit | up by {}, about # h including waiting
met de {} omlaag, ongeveer # uur met wachten | mit: {} bergab, etwa # Std. mit Wartezeit | down by {}, about # h including waiting
over de paden | über die Wege | along the paths
# km langs de weg | # km entlang der Straße | # km along the road
# m door een tunnel | # m durch einen Tunnel | # m through a tunnel
Let op: # m door een tunnel van de weg. Vaak is er geen stoep; kijk of er een ander pad is of neem de bus. | Achtung: # m durch einen Straßentunnel. Oft gibt es keinen Gehweg; schau, ob es einen anderen Weg gibt, oder nimm den Bus. | Note: # m through a road tunnel. There is often no pavement; check for another path or take the bus.
Hier niet slapen, doorlopen | Hier nicht übernachten, weitergehen | Do not sleep here, walk on
Samen # uur lopen | Insgesamt # Std. zu Fuß | # h on foot in total
Extra dag bij {} | Zusätzlicher Tag: {} | Extra day at {}
+ Extra dag bij {} | + Zusätzlicher Tag: {} | + Extra day at {}
Weghalen | Entfernen | Remove
Rustdag | Ruhetag | Rest day
Activiteit | Aktivität | Activity
Heen en terug | Hin und zurück | Getting there and back
parkeerplaats aangegeven | Parkplatz angegeben | car park set
auto, bus of trein | Auto, Bus oder Bahn | car, bus or train
Klik op de kaart waar je de auto neerzet. | Klicke auf der Karte an, wo du das Auto abstellst. | Click on the map where you leave the car.
Zoom eerst in. | Zoome zuerst hinein. | Zoom in first.
De looproute naar de hut rekenen we in deze schets nog niet uit. | Den Fußweg zur Hütte berechnen wir in diesem Entwurf noch nicht. | This draft does not calculate the walk to the hut yet.
Verplaatsen | Verschieben | Move
Waar zet je de auto neer? Geef het aan op de kaart, als je wilt. | Wo stellst du das Auto ab? Gib es auf der Karte an, wenn du möchtest. | Where will you leave the car? Mark it on the map if you like.
Parkeerplaats aangeven | Parkplatz angeben | Set car park
Hier begint je tocht. | Hier beginnt deine Tour. | Your tour starts here.
# km hemelsbreed van {} | # km Luftlinie von {} | # km as the crow flies from {}
Terug naar het dal | Zurück ins Tal | Back to the valley
Opslaan | Speichern | Save
Weggooien | Verwerfen | Discard

// ---- kaart: bus, trein en haltes ----
Je tocht eindigt bij bushalte | Deine Tour endet an der Bushaltestelle | Your tour ends at bus stop
Je tocht eindigt bij station | Deine Tour endet am Bahnhof | Your tour ends at station
Eindigt bij bushalte | Endet an der Bushaltestelle | Ends at bus stop
Eindigt bij station | Endet am Bahnhof | Ends at station
Je auto staat vlakbij. | Dein Auto steht in der Nähe. | Your car is nearby.
Met de bus terug naar {} | Mit dem Bus zurück nach {} | By bus back to {}
Met de trein terug naar {} | Mit dem Zug zurück nach {} | By train back to {}
Met de bus terug naar je auto | Mit dem Bus zurück zu deinem Auto | By bus back to your car
Met de trein terug naar je auto | Mit dem Zug zurück zu deinem Auto | By train back to your car
Haltes in de buurt zoeken… | Haltestellen in der Nähe werden gesucht… | Looking for stops nearby…
Liever naar het dichtstbijzijnde dorp | Lieber ins nächste Dorf | To the nearest village instead
Je tocht eindigt al op een plek op de kaart. | Deine Tour endet bereits an einem Ort auf der Karte. | Your tour already ends at a spot on the map.
Naar een bushalte of station | Zu einer Bushaltestelle oder einem Bahnhof | To a bus stop or station
Naar het dorp | Ins Dorf | To the village
Je kunt ook op de kaart op een halte klikken ( | Du kannst auch auf der Karte auf eine Haltestelle klicken ( | You can also click a stop on the map (
vanaf zoom 13). | ab Zoom 13). | from zoom 13).
Met bus of trein | Mit Bus oder Bahn | By bus or train
Van {} terug naar {} | Von {} zurück nach {} | From {} back to {}
Van {} terug naar je auto | Von {} zurück zu deinem Auto | From {} back to your car
Terug van {} naar {} | Zurück von {} nach {} | Back from {} to {}
Terug van {} naar je auto | Zurück von {} zu deinem Auto | Back from {} to your car
Naar het begin: {} | Zum Start: {} | To the start: {}
Opent de reisplanner van Google Maps. Kijk ook of de liften en bussen rijden: veel rijden alleen in het seizoen. | Öffnet den Routenplaner von Google Maps. Prüfe auch, ob die Lifte und Busse fahren: Viele fahren nur in der Saison. | Opens the Google Maps journey planner. Also check that the lifts and buses are running: many only run in season.
Buslijn zoeken in OpenStreetMap… | Buslinie wird in OpenStreetMap gesucht… | Looking for the bus line in OpenStreetMap…
In OpenStreetMap vind ik geen lijn die van deze halte naar {} rijdt. | In OpenStreetMap finde ich keine Linie, die von dieser Haltestelle nach {} fährt. | I cannot find a line in OpenStreetMap that goes from this stop to {}.
In OpenStreetMap vind ik geen lijn die van deze halte naar je auto rijdt. | In OpenStreetMap finde ich keine Linie, die von dieser Haltestelle zu deinem Auto fährt. | I cannot find a line in OpenStreetMap that goes from this stop to your car.
De buslijn kon ik niet ophalen. | Die Buslinie konnte ich nicht abrufen. | I could not retrieve the bus line.
Kijk in de reisplanner. | Schau im Routenplaner nach. | Check the journey planner.
: instappen bij | : einsteigen bei | : get on at
{}: instappen bij | {}: einsteigen bei | {}: get on at
, uitstappen bij | , aussteigen bei | , get off at
de halte bij {} | der Haltestelle bei {} | the stop near {}
, dan {} lopen naar {} | , dann {} zu Fuß nach {} | , then walk {} to {}
, dan {} lopen naar je auto ({} | , dann {} zu Fuß zu deinem Auto ({} | , then walk {} to your car ({}
Lijn uit OpenStreetMap, zonder dienstregeling. | Linie aus OpenStreetMap, ohne Fahrplan. | Line from OpenStreetMap, without timetable.

// ---- extra dag bij een hut ----
‹ Terug naar je tocht | ‹ Zurück zu deiner Tour | ‹ Back to your tour
Je slaapt hier een nacht extra. Kies wat je die dag doet; op de kaart staan de toppen, de klettersteig en de gletsjer bij de hut. | Du übernachtest hier eine Nacht länger. Wähle, was du an dem Tag machst; auf der Karte siehst du die Gipfel, den Klettersteig und den Gletscher bei der Hütte. | You stay here an extra night. Choose what to do that day; the map shows the summits, via ferrata and glacier near the hut.
vanaf de hut en terug | ab der Hütte und zurück | from the hut and back
Klettersteig en gletsjer | Klettersteig und Gletscher | Via ferrata and glacier
hemelsbreed | Luftlinie | as the crow flies
Naam onbekend | Name unbekannt | Name unknown
Gletsjertocht of ijscursus, met touw en stijgijzers | Gletschertour oder Eiskurs, mit Seil und Steigeisen | Glacier tour or ice course, with rope and crampons
Bij deze hut kennen we geen toppen, klettersteig of gletsjer. | Bei dieser Hütte kennen wir keine Gipfel, keinen Klettersteig und keinen Gletscher. | We know of no summits, via ferrata or glacier near this hut.
Toppen tot 6 uur van de hut, hoogstens zes per hut, uit OpenStreetMap. Looptijden zonder pauzes. | Gipfel bis 6 Std. von der Hütte, höchstens sechs pro Hütte, aus OpenStreetMap. Gehzeiten ohne Pausen. | Summits up to 6 h from the hut, at most six per hut, from OpenStreetMap. Walking times without breaks.
# omhoog | # Aufstieg | # up
# uur omhoog | # Std. Aufstieg | # h up
# terug | # zurück | # back
met klettersteig | mit Klettersteig | with via ferrata
over een gletsjer | über einen Gletscher | across a glacier
moeilijker dan je filter (tot T#) | schwieriger als dein Filter (bis T#) | harder than your filter (up to T#)
Een dag bij de hut, zonder tocht. | Ein Tag bei der Hütte, ohne Tour. | A day at the hut, without a tour.
Deze top staat niet meer in de data. | Dieser Gipfel ist nicht mehr in den Daten. | This summit is no longer in the data.
Klettersteig: {} | Klettersteig: {} | Via ferrata: {}
Begint op {} van de hut (hemelsbreed). Neem een klettersteigset en helm mee. | Beginnt {} von der Hütte entfernt (Luftlinie). Nimm Klettersteigset und Helm mit. | Starts {} from the hut (as the crow flies). Bring a via ferrata kit and helmet.
Op {} van de hut (hemelsbreed). Alleen met touw, stijgijzers en ervaring of een gids. | {} von der Hütte entfernt (Luftlinie). Nur mit Seil, Steigeisen und Erfahrung oder mit Bergführer. | {} from the hut (as the crow flies). Only with rope, crampons and experience, or a guide.
op # m | in # m Entfernung | # m away
op # km | in # km Entfernung | # km away
op # m (wat verder weg) | in # m Entfernung (etwas weiter weg) | # m away (a bit further)
op # km (wat verder weg) | in # km Entfernung (etwas weiter weg) | # km away (a bit further)
{} op # m | {} in # m Entfernung | {}, # m away
{} op # km | {} in # km Entfernung | {}, # km away

// ---- hutgegevens ----
Foto van {} | Foto: {} | Photo of {}
Foto: | Foto: | Photo:
Slaapplaatsen | Schlafplätze | Beds
Winterruimte | Winterraum | Winter room
Open | Geöffnet | Open
Open: {} | Geöffnet: {} | Open: {}
Telefoon | Telefon | Phone
telefoon | Telefon | phone
E-mail | E-Mail | Email
e-mail | E-Mail | email
Reserveren | Reservieren | Book
Website | Website | Website
Zoek de website | Website suchen | Find the website
Prijzen van de hut | Preise der Hütte | Hut prices
We hebben nog geen directe reserveerlink voor deze hut. Reserveren gaat via {}. | Wir haben noch keinen direkten Reservierungslink für diese Hütte. Reservieren kannst du über: {}. | We do not have a direct booking link for this hut yet. Book via {}.
de website | die Website | the website
de hut zelf | die Hütte selbst | the hut itself
hoogste {} | höchste Stufe {} | highest grade {}
hoogste | höchste Stufe | highest grade
Prijslijst van de hut | Preisliste der Hütte | Hut price list
Slaapzaal of matrassenlager | Schlafsaal oder Matratzenlager | Dormitory or mattress room
Kamer | Zimmer | Room
Halfpension en maaltijden | Halbpension und Mahlzeiten | Half board and meals
Ontbijt | Frühstück | Breakfast
Overige prijzen | Weitere Preise | Other prices
lid | Mitglied | member
niet-lid | Nichtmitglied | non-member
kind/jeugd | Kind/Jugend | child/youth
Automatisch uitgelezen van | Automatisch ausgelesen von | Read automatically from
de website van de hut | der Website der Hütte | the hut's website
. Prijzen kunnen veranderd zijn en de indeling kan fouten bevatten: controleer altijd de site van de hut. | . Preise können sich geändert haben und die Einteilung kann Fehler enthalten: Prüfe immer die Website der Hütte. | . Prices may have changed and the categories may contain errors: always check the hut's website.
(#). Prijzen kunnen veranderd zijn en de indeling kan fouten bevatten: controleer altijd de site van de hut. | (#). Preise können sich geändert haben und die Einteilung kann Fehler enthalten: Prüfe immer die Website der Hütte. | (#). Prices may have changed and the categories may contain errors: always check the hut's website.

// ---- openingsmaanden (open.js) ----
Niet bekend, vraag het na bij de hut | Nicht bekannt, frag bei der Hütte nach | Not known, please ask the hut
open | geöffnet | open
deels open | teilweise geöffnet | partly open
dicht | geschlossen | closed
deels open (begin of eind seizoen) | teilweise geöffnet (Saisonbeginn oder -ende) | partly open (start or end of season)
Dicht in {}: | Geschlossen im {}: | Closed in {}:
Nu gesloten: | Derzeit geschlossen: | Currently closed:
. Vraag na of en wanneer de hut weer opengaat. | . Frag nach, ob und wann die Hütte wieder öffnet. | . Ask whether and when the hut will reopen.
Misschien nog dicht in {}: | Vielleicht noch geschlossen im {}: | May still be closed in {}:
is vaak maar een deel van de maand open. | ist oft nur einen Teil des Monats geöffnet. | is often open for only part of the month.
zijn vaak maar een deel van de maand open. | sind oft nur einen Teil des Monats geöffnet. | are often open for only part of the month.
van | von | for
weten we de openingsmaanden niet. | kennen wir die Öffnungsmonate nicht. | we do not know the opening months.
en | und | and

// ---- weer (weer.js) ----
Weer op de hut | Wetter auf der Hütte | Weather at the hut
Weerbericht laden… | Wetterbericht wird geladen… | Loading forecast…
Het weerbericht is nu niet beschikbaar. | Der Wetterbericht ist gerade nicht verfügbar. | The forecast is not available right now.
Opnieuw proberen | Erneut versuchen | Try again
Verwachting voor # m hoogte | Vorhersage für # m Höhe | Forecast for # m altitude
Weergegevens van Open-Meteo.com | Wetterdaten von Open-Meteo.com | Weather data by Open-Meteo.com
zonnig | sonnig | sunny
vrij zonnig | überwiegend sonnig | mostly sunny
half bewolkt | teils bewölkt | partly cloudy
bewolkt | bewölkt | cloudy
wisselend | wechselhaft | changeable
mist | Nebel | fog
mist met rijp | Nebel mit Reif | freezing fog
lichte motregen | leichter Nieselregen | light drizzle
motregen | Nieselregen | drizzle
veel motregen | starker Nieselregen | heavy drizzle
motregen met ijzel | gefrierender Nieselregen | freezing drizzle
lichte regen | leichter Regen | light rain
regen | Regen | rain
zware regen | starker Regen | heavy rain
ijzel | gefrierender Regen | freezing rain
zware ijzel | starker gefrierender Regen | heavy freezing rain
lichte sneeuw | leichter Schneefall | light snow
sneeuw | Schneefall | snow
zware sneeuwval | starker Schneefall | heavy snowfall
korrelsneeuw | Schneegriesel | snow grains
lichte buien | leichte Schauer | light showers
buien | Schauer | showers
zware buien | starke Schauer | heavy showers
sneeuwbuien | Schneeschauer | snow showers
zware sneeuwbuien | starke Schneeschauer | heavy snow showers
onweer | Gewitter | thunderstorm
onweer met hagel | Gewitter mit Hagel | thunderstorm with hail
onweer met zware hagel | Gewitter mit starkem Hagel | thunderstorm with heavy hail
droog | trocken | dry
# tot # graden | # bis # Grad | # to # degrees
de hele dag vorst | den ganzen Tag Frost | below freezing all day
nulgradengrens rond # m | Nullgradgrenze um # m | freezing level around # m
# cm verse sneeuw | # cm Neuschnee | # cm fresh snow
# mm neerslag | # mm Niederschlag | # mm precipitation
#% kans op neerslag | #% Niederschlagswahrscheinlichkeit | #% chance of precipitation
windstoten tot # km/u | Böen bis # km/h | gusts up to # km/h

// ---- tab Tochtoverzicht ----
Hoogste punt | Höchster Punkt | Highest point
Aanpassen op de kaart | Auf der Karte anpassen | Edit on the map
Opslaan in Mijn tochten | In Meine Touren speichern | Save to My tours
Link delen | Link teilen | Share link
Past bij je instellingen. | Passt zu deinen Einstellungen. | Matches your settings.
Past bijna bij je instellingen: {} | Passt fast zu deinen Einstellungen: {} | Almost matches your settings: {}
Past niet bij je instellingen: {} | Passt nicht zu deinen Einstellungen: {} | Does not match your settings: {}
Onderweg langs | Unterwegs vorbei an | On the way you pass
Met de {}, ongeveer # uur met wachten. Die tijd telt mee in de looptijd. | Mit: {}, etwa # Std. mit Wartezeit. Diese Zeit zählt zur Gehzeit. | By {}, about # h including waiting. That time counts towards the walking time.
Let op | Achtung | Please note
op {}: een stuk is niet ingedeeld in OpenStreetMap. Reken op zwaarder terrein. | {}: Ein Abschnitt ist in OpenStreetMap nicht eingestuft. Rechne mit schwererem Gelände. | {}: one section is not graded in OpenStreetMap. Expect harder terrain.
op {}: touw, stijgijzers en ervaring of een gids nodig. | {}: Seil, Steigeisen und Erfahrung oder ein Bergführer nötig. | {}: rope, crampons and experience, or a guide, needed.
op {}: neem een klettersteigset en helm mee. | {}: Nimm Klettersteigset und Helm mit. | {}: bring a via ferrata kit and helmet.
dagen {} | Tage {} | days {}
Zware dag | Schwerer Tag | Hard day
Zware dagen | Schwere Tage | Hard days
(meer dan 8 uur of 1.200 m omhoog) op {}. Vertrek vroeg. | (mehr als 8 Std. oder 1.200 m Aufstieg): {}. Brich früh auf. | (more than 8 h or 1,200 m of ascent): {}. Set off early.
Juni: | Juni: | June:
er kan nog sneeuw liggen op de hoge overgangen, en veel hutten gaan pas halverwege de maand open. | Auf den hohen Übergängen kann noch Schnee liegen, und viele Hütten öffnen erst Mitte des Monats. | there may still be snow on the high passes, and many huts only open halfway through the month.
Oktober: | Oktober: | October:
de meeste hutten zijn dan dicht. | Die meisten Hütten sind dann geschlossen. | most huts are closed by then.
Met hoeveel mensen? | Mit wie vielen Personen? | How many people?
Hoe kom je er? | Wie kommst du hin? | How will you get there?
Met de auto | Mit dem Auto | By car
Met trein en bus | Mit Bahn und Bus | By train and bus
Wat kost het? | Was kostet es? | What does it cost?
Totaal | Gesamt | Total
Totaal, # personen | Gesamt, # Personen | Total, # people
Per persoon | Pro Person | Per person
Hutten, # nacht | Hütten, # Nacht | Huts, # night
Hutten, # nachten | Hütten, # Nächte | Huts, # nights
Samen ongeveer | Zusammen etwa | Approximately in total
Trein en bus | Bahn und Bus | Train and bus
Je parkeerplaats | Dein Parkplatz | Your car park
De looproute ernaartoe rekenen we nog niet uit. | Den Fußweg dorthin berechnen wir noch nicht. | We do not calculate the walk there yet.
Route met de auto in Google Maps | Autoroute in Google Maps | Driving route in Google Maps
Je hebt nog geen parkeerplaats aangegeven. | Du hast noch keinen Parkplatz angegeben. | You have not set a car park yet.
Geef hem aan op de kaart | Auf der Karte angeben | Set it on the map
Vlak bij {} | Direkt bei {} | Right by {}
# km lopen naar {} | # km zu Fuß nach {} | # km walk to {}
# km lopen vanaf {} | # km zu Fuß ab {} | # km walk from {}
Bij {} vonden we geen parkeerplek op loopafstand. | Bei {} haben wir keinen Parkplatz in Gehweite gefunden. | We found no car park within walking distance of {}.
Je eindigt weer bij dezelfde parkeerplek. | Du endest wieder am selben Parkplatz. | You finish at the same car park.
Je eindigt bij een andere parkeerplek. Je moet dus nog terug naar de auto, bijvoorbeeld met de bus of een taxi. | Du endest an einem anderen Parkplatz. Du musst also noch zurück zum Auto, zum Beispiel mit dem Bus oder einem Taxi. | You finish at a different car park, so you still need to get back to the car, for example by bus or taxi.
De parkeerplekken komen uit OpenStreetMap. Controleer zelf of je er met de auto mag komen, of je er meerdere dagen mag staan en wat het kost. | Die Parkplätze stammen aus OpenStreetMap. Prüfe selbst, ob du mit dem Auto hinfahren darfst, ob du mehrere Tage stehen darfst und was es kostet. | The car parks come from OpenStreetMap. Check for yourself whether you may drive there, whether you may park for several days and what it costs.
Zoek haltes in de buurt | Haltestellen in der Nähe suchen | Find stops nearby
De meeste hutten zijn open van half juni tot eind september. Reserveer op tijd. | Die meisten Hütten sind von Mitte Juni bis Ende September geöffnet. Reserviere rechtzeitig. | Most huts are open from mid-June to the end of September. Book in time.

officiële paden | offizielle Wege | official paths
// ---- tab Tochtoverzicht: lijst, dagen en Nog te regelen ----
Kies een tocht om hem voor te bereiden: data, hutten, vervoer en wat je nog moet regelen. | Wähle eine Tour, um sie vorzubereiten: Termine, Hütten, Anreise und was noch zu erledigen ist. | Choose a tour to prepare it: dates, huts, transport and what you still need to arrange.
Bereid hier je tocht voor: data, hutten, vervoer en wat je nog moet regelen. | Bereite hier deine Tour vor: Termine, Hütten, Anreise und was noch zu erledigen ist. | Prepare your tour here: dates, huts, transport and what you still need to arrange.
Je hebt nog geen tochten | Du hast noch keine Touren | You have no tours yet
Kies een tocht die wij voorstellen, of maak er zelf een op de kaart. Sla je hem op, dan staat hij hier. | Wähle eine Tour aus unseren Vorschlägen oder erstelle selbst eine auf der Karte. Wenn du sie speicherst, steht sie hier. | Choose one of our suggested tours, or make your own on the map. Once you save it, it appears here.
Zelf een tocht maken | Selbst eine Tour erstellen | Make your own tour
Bekijk een voorbeeld | Beispiel ansehen | View an example
Laatst bekeken | Zuletzt angesehen | Last viewed
Deze tocht heb je nog niet opgeslagen. | Diese Tour hast du noch nicht gespeichert. | You have not saved this tour yet.
Nog # dag | Noch # Tag | # day to go
Nog # dagen | Noch # Tage | # days to go
Je bent onderweg | Du bist unterwegs | You are on your way
Geweest: {} | Vorbei: {} | Done: {}
Nog geen datum | Noch kein Datum | No date yet
# van # geregeld | # von # erledigt | # of # arranged
{}, voorgestelde tocht | {}, vorgeschlagene Tour | {}, suggested tour
Opgeslagen bij Mijn tochten. | Unter Meine Touren gespeichert. | Saved to My tours.
De tocht staat niet meer bij Mijn tochten. | Die Tour steht nicht mehr unter Meine Touren. | The tour is no longer in My tours.
Uit Mijn tochten halen | Aus Meine Touren entfernen | Remove from My tours
Wanneer vertrek je? | Wann brichst du auf? | When do you leave?
Terug op {}. | Zurück am {}. | Back on {}.
Datum wissen | Datum löschen | Clear date
Nog geen datum? Kies een maand: | Noch kein Datum? Wähle einen Monat: | No date yet? Choose a month:
Eén persoon minder | Eine Person weniger | One person fewer
Eén persoon meer | Eine Person mehr | One person more
Nog te regelen | Noch zu erledigen | Still to arrange
Alles is geregeld | Alles ist erledigt | Everything is arranged
Bekijk wat nog moet | Ansehen, was noch fehlt | See what is left
Kosten | Kosten | Costs
Heen en terug | Hin und zurück | Getting there and back
Meenemen en delen | Mitnehmen und teilen | Take along and share
Kaart verbergen | Karte ausblenden | Hide map
Kaart tonen | Karte anzeigen | Show map
Alles openklappen | Alles aufklappen | Expand all
Alles dichtklappen | Alles zuklappen | Collapse all
Looptijden zijn zonder pauzes. Controleer altijd bij de hut zelf of hij open is, en reserveer op tijd. | Gehzeiten sind ohne Pausen. Frag immer bei der Hütte selbst nach, ob sie geöffnet ist, und reserviere rechtzeitig. | Walking times exclude breaks. Always check with the hut itself that it is open, and book in time.
vandaag | heute | today
extra dag bij {} | zusätzlicher Tag bei {} | extra day at {}
met de lift | mit dem Lift | by lift
zware dag | schwerer Tag | hard day
bivak | Biwak | bivouac
openingstijd onbekend | Öffnungszeit unbekannt | opening times unknown
nu gesloten | derzeit geschlossen | currently closed
misschien dicht | vielleicht geschlossen | may be closed
dicht in {} | geschlossen im {} | closed in {}
✓ gereserveerd | ✓ reserviert | ✓ booked
Van | Von | From
naar | nach | to
de parkeerplaats | dem Parkplatz | the car park
naar de parkeerplaats | zum Parkplatz | to the car park
Van de parkeerplaats naar | Vom Parkplatz nach | From the car park to
naar de parkeerplaats. Hoogste stuk {}. | zum Parkplatz. Schwerster Abschnitt: {}. | to the car park. Hardest section: {}.
. Hoogste stuk {}. | . Schwerster Abschnitt: {}. | . Hardest section: {}.
Geschat T#: | Geschätzt T#: | Estimated T#:
een stuk is niet ingedeeld in OpenStreetMap. Reken op zwaarder terrein. | Ein Abschnitt ist in OpenStreetMap nicht eingestuft. Rechne mit schwererem Gelände. | one section is not graded in OpenStreetMap. Expect harder terrain.
touw, stijgijzers en ervaring of een gids nodig. | Seil, Steigeisen und Erfahrung oder ein Bergführer nötig. | rope, crampons and experience, or a guide, needed.
neem een klettersteigset en helm mee. | Nimm Klettersteigset und Helm mit. | bring a via ferrata kit and helmet.
Zware dag: | Schwerer Tag: | Hard day:
meer dan 8 uur of 1.200 m omhoog. Vertrek vroeg. | mehr als 8 Std. oder 1.200 m Aufstieg. Brich früh auf. | more than 8 h or 1,200 m of ascent. Set off early.
Hier eindigt je tocht. | Hier endet deine Tour. | Your tour ends here.
Je slaapt weer in | Du schläfst wieder in: | You sleep again at
Slapen in | Übernachten: | Sleeping at
per persoon | pro Person | per person
Dit is een bivak: er is geen beheerder en reserveren kan meestal niet. Neem zelf eten en een slaapzak mee. | Das ist ein Biwak: Es gibt keinen Hüttenwirt und reservieren geht meist nicht. Nimm Essen und einen Schlafsack mit. | This is a bivouac: there is no warden and booking is usually not possible. Bring your own food and a sleeping bag.
Vanaf {} zie je hier het weer voor deze dag. | Ab {} siehst du hier das Wetter für diesen Tag. | From {} you can see the weather for this day here.
Gereserveerd | Reserviert | Booked
# nacht | # Nacht | # night
# nachten | # Nächte | # nights
# persoon | # Person | # person
# personen | # Personen | # people
dag # | Tag # | day #
Kies bovenaan je vertrekdatum, dan staat bij elke hut de juiste dag. | Wähle oben dein Startdatum, dann steht bei jeder Hütte der richtige Tag. | Choose your departure date at the top, then each hut shows the right day.
{} reserveren | {} reservieren | Book {}
Bellen | Anrufen | Call
Parkeerplaats uitzoeken | Parkplatz heraussuchen | Find a car park
mag je er meerdere dagen staan, en wat kost het? | Darfst du dort mehrere Tage stehen, und was kostet es? | may you park there for several days, and what does it cost?
Terugreis naar de auto regelen | Rückfahrt zum Auto organisieren | Arrange the trip back to the car
je eindigt ergens anders dan je begint | du endest woanders, als du startest | you finish somewhere other than where you start
Trein en bus uitzoeken | Bahn und Bus heraussuchen | Look up trains and buses
heen en terug, let op de laatste bus | hin und zurück, achte auf den letzten Bus | there and back, mind the last bus
Gids of gletsjermateriaal regelen | Bergführer oder Gletscherausrüstung organisieren | Arrange a guide or glacier gear
deze tocht gaat over een gletsjer | diese Tour führt über einen Gletscher | this tour crosses a glacier
Klettersteigset en helm regelen | Klettersteigset und Helm besorgen | Arrange a via ferrata kit and helmet
deze tocht heeft een klettersteig | diese Tour hat einen Klettersteig | this tour has a via ferrata
Reisverzekering nakijken | Reiseversicherung prüfen | Check your travel insurance
zijn bergsport en redding met een helikopter gedekt? | Sind Bergsport und Hubschrauberrettung abgedeckt? | are mountain sports and helicopter rescue covered?
Rugzak inpakken | Rucksack packen | Pack your rucksack
# van # ingepakt | # von # eingepackt | # of # packed
Weghalen | Entfernen | Remove
Zelf iets toevoegen | Selbst etwas hinzufügen | Add your own item
Toevoegen | Hinzufügen | Add
Lakenzak | Hüttenschlafsack | Sleeping bag liner
in veel hutten verplicht | in vielen Hütten Pflicht | required in many huts
Contant geld | Bargeld | Cash
niet elke hut heeft pin | nicht jede Hütte nimmt Karten | not every hut takes cards
Identiteitsbewijs en zorgpas | Ausweis und Versichertenkarte | ID and health insurance card
Ingelopen bergschoenen | Eingelaufene Bergschuhe | Worn-in hiking boots
Regenjas en warme laag | Regenjacke und warme Schicht | Rain jacket and warm layer
Zonnebrand, zonnebril en pet | Sonnencreme, Sonnenbrille und Kappe | Sunscreen, sunglasses and cap
Waterfles en iets te eten | Wasserflasche und etwas zu essen | Water bottle and some food
Hoofdlamp | Stirnlampe | Head torch
EHBO-setje en blarenpleisters | Erste-Hilfe-Set und Blasenpflaster | First aid kit and blister plasters
Route op je telefoon en op papier | Route auf dem Handy und auf Papier | Route on your phone and on paper
Oplader en powerbank | Ladegerät und Powerbank | Charger and power bank
Oordopjes | Ohrstöpsel | Earplugs
Slippers voor in de hut | Hüttenschuhe | Slippers for the hut
Pas van de alpenvereniging | Alpenvereinsausweis | Alpine club card
Heen: | Hin: | Out:
Terug: | Zurück: | Back:
Vertrektijden kennen we nog niet. De knoppen hieronder openen Google Maps. | Abfahrtszeiten kennen wir noch nicht. Die Links unten öffnen Google Maps. | We do not know departure times yet. The links below open Google Maps.
De looptijden rekenen we vanaf de parkeerplaats. | Die Gehzeiten rechnen wir ab dem Parkplatz. | Walking times are calculated from the car park.
Voor je groep. De route, de datum en het aantal mensen gaan mee, je vinkjes niet. | Für deine Gruppe. Route, Datum und Personenzahl sind dabei, deine Häkchen nicht. | For your group. The route, date and number of people are included, your ticks are not.
GPX downloaden | GPX herunterladen | Download GPX
Voor je horloge of wandelapp. | Für deine Uhr oder Wander-App. | For your watch or hiking app.
Printen | Drucken | Print
Elke dag op papier, met telefoonnummers en wat je nog moet regelen. | Jeder Tag auf Papier, mit Telefonnummern und was noch zu erledigen ist. | Every day on paper, with phone numbers and what you still need to arrange.
Een bestand om te bewaren of op een ander apparaat te openen. | Eine Datei zum Aufbewahren oder zum Öffnen auf einem anderen Gerät. | A file to keep or to open on another device.
Dag | Tag | Day
Slapen | Übernachten | Sleeping
Parkeerplaats → {} | Parkplatz → {} | Car park → {}
{} → Parkeerplaats | {} → Parkplatz | {} → car park
☐ nog reserveren | ☐ noch reservieren | ☐ still to book
In je rugzak | In deinem Rucksack | In your rucksack
Noodgeval: | Notfall: | Emergency:
bel 112, dat werkt in alle Alpenlanden. De bergredding is in Oostenrijk ook 140 en in Zwitserland 1414. | Ruf 112 an, das funktioniert in allen Alpenländern. Die Bergrettung erreichst du in Österreich auch unter 140 und in der Schweiz unter 1414. | call 112, which works in all Alpine countries. Mountain rescue is also 140 in Austria and 1414 in Switzerland.
Huttenkaart Alpen. Looptijden zijn zonder pauzes. Controleer de gegevens bij de hut. | Hüttenkarte Alpen. Gehzeiten sind ohne Pausen. Prüfe die Angaben bei der Hütte. | Alpine Hut Map. Walking times exclude breaks. Check the details with the hut.

Alpenvereniging | Alpenverein | Alpine club
Wij zijn lid | Wir sind Mitglied | We are members
We rekenen met de ledenprijs. | Wir rechnen mit dem Mitgliederpreis. | We use the member price.
Leden slapen in veel hutten goedkoper. | Mitglieder übernachten in vielen Hütten günstiger. | Members sleep more cheaply in many huts.
Hoogteprofiel | Höhenprofil | Elevation profile
Weergave van het hoogteprofiel | Ansicht des Höhenprofils | Elevation profile view
Met moeilijkheid | Mit Schwierigkeit | With difficulty
Alleen hoogte en hutten | Nur Höhe und Hütten | Elevation and huts only
Dit zijn richtprijzen voor alleen slapen, voor leden van een alpenvereniging. | Das sind Richtpreise nur für die Übernachtung, für Mitglieder eines Alpenvereins. | These are guide prices for sleeping only, for alpine club members.
Dit zijn richtprijzen voor alleen slapen, zonder lidmaatschap. | Das sind Richtpreise nur für die Übernachtung, ohne Mitgliedschaft. | These are guide prices for sleeping only, without membership.
Bijvoorbeeld eten of benzine | Zum Beispiel Essen oder Benzin | For example food or petrol
€ totaal | € gesamt | € total
Zelf kosten toevoegen | Selbst Kosten hinzufügen | Add your own costs
Bedrag voor de hele groep | Betrag für die ganze Gruppe | Amount for the whole group
Vul in waarvoor het is en wat het kost. | Gib an, wofür es ist und was es kostet. | Enter what it is for and what it costs.
// ---- delen, bestanden en GPX ----
{} werkt nog niet in deze schets. | {} funktioniert in diesem Entwurf noch nicht. | {} does not work in this draft yet.
Deze link bevat geen tocht die de schets kent. | Dieser Link enthält keine Tour, die der Entwurf kennt. | This link does not contain a tour the draft knows.
Tocht ingelezen; # punt kon niet berekend worden. | Tour eingelesen; # Punkt konnte nicht berechnet werden. | Tour loaded; # point could not be calculated.
Tocht ingelezen; # punten konden niet berekend worden. | Tour eingelesen; # Punkte konnten nicht berechnet werden. | Tour loaded; # points could not be calculated.
De tocht staat nu bij Mijn tochten. | Die Tour ist jetzt unter Meine Touren. | The tour is now under My tours.
GPX gedownload: {} | GPX heruntergeladen: {} | GPX downloaded: {}
De link is gekopieerd. Wie hem opent, krijgt deze tocht in de schets. | Der Link ist kopiert. Wer ihn öffnet, bekommt diese Tour im Entwurf. | The link has been copied. Anyone who opens it gets this tour in the draft.
Kopieer de link: | Link kopieren: | Copy the link:
Er zijn nog geen opgeslagen tochten om te exporteren. | Es gibt noch keine gespeicherten Touren zum Exportieren. | There are no saved tours to export yet.
"{}" is geëxporteerd. | „{}“ wurde exportiert. | "{}" has been exported.
# tochten zijn geëxporteerd. | # Touren wurden exportiert. | # tours have been exported.
Dit bestand is te groot voor een tochtbestand. | Diese Datei ist zu groß für eine Tourdatei. | This file is too large to be a tour file.
Dit bestand kan ik niet lezen. Kies een tochtbestand van de Huttenkaart (.json). | Diese Datei kann ich nicht lesen. Wähle eine Tourdatei der Hüttenkarte (.json). | I cannot read this file. Choose a tour file from the Hut Map (.json).
Dit is geen tochtbestand van de Huttenkaart. | Das ist keine Tourdatei der Hüttenkarte. | This is not a tour file from the Hut Map.
Dit bestand is gemaakt met een nieuwere versie van de kaart. | Diese Datei wurde mit einer neueren Version der Karte erstellt. | This file was made with a newer version of the map.
# tocht ingelezen | # Tour eingelesen | # tour loaded
# tochten ingelezen | # Touren eingelesen | # tours loaded
Geen nieuwe tochten | Keine neuen Touren | No new tours
# stond er al | # war schon vorhanden | # was already there
# stonden er al | # waren schon vorhanden | # were already there
# kon ik niet lezen | # konnte ich nicht lesen | # could not be read
# konden ik niet lezen | # konnte ich nicht lesen | # could not be read
van een deel ontbreekt het laatste stuk | bei einem Teil fehlt das letzte Stück | some are missing the last part
Deze tocht staat al bij Mijn tochten. | Diese Tour ist schon unter Meine Touren. | This tour is already under My tours.
Deze tocht kan ik niet opslaan. | Diese Tour kann ich nicht speichern. | I cannot save this tour.
Dag #: {} – {} | Tag #: {} – {} | Day #: {} – {}
met een SKILIJN (WINTER), geen wandelroute | mit einer SKIROUTE (WINTER), kein Wanderweg | with a SKI ROUTE (WINTER), not a hiking route
bron ©swisstopo | Quelle ©swisstopo | source ©swisstopo
het laatste stuk bij de top heeft geen bekend pad en staat niet in deze lijn | das letzte Stück am Gipfel hat keinen bekannten Weg und fehlt in dieser Linie | the last part near the summit has no known path and is not in this line
met de {} | mit: {} | by {}
`;
