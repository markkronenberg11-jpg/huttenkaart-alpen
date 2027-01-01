# Schets: tochten exporteren en importeren

**Wie:** Victor (met Claude) · **Datum:** 2027-01-01 · **Branch/PR:** `feature/schets-tochten-exporteren-importeren`

## Gedaan
- **Tochtbestand (.json)** voor de tochten in de schets:
  - In het paneel Mijn tochten staan onder de lijst **Importeren** en **Exporteren** ("Alle n exporteren" als er meer zijn). Dat geldt ook als de lijst nog leeg is.
  - Bij het bekijken van een tocht staat **Exporteren naar een bestand**, voor die ene tocht.
  - Alleen opgeslagen tochten gaan mee.
- **Inhoud van het bestand:** `{bestand: "Huttenkaart Alpen: tochten", versie: 1, gemaakt, tochten: [...], punten: {...}}`. Per tocht staan erin: naam, start, parkeerplaats (`park`, `pkn`), extra dagen (`x`) en de etappes:
  - `["r", van, naar, doorlopen]` voor een standaardroute. Die wordt opgeslagen met de hut-id's van begin en eind, niet met het volgnummer in `routes.json`, omdat dat kan veranderen als de data opnieuw wordt gemaakt.
  - `["l", etappe, doorlopen]` voor een stuk over de paden of met de lift. Daar staat de hele lijn met profiel in, zodat hij precies zo terugkomt zonder opnieuw te rekenen.
  - Plekken, stations en toppen staan in `punten`.
- **Importeren:**
  - Een ingelezen tocht is meteen opgeslagen. Is het er één, dan staat hij meteen in de bekijkstand.
  - Staat een standaardroute niet meer in de data, dan rekent de schets dat stuk over de paden uit. Hutten die intussen zijn samengevoegd (dubbele hutten), worden omgezet.
  - Een tocht die er al precies zo staat, wordt niet nog eens toegevoegd.
  - Een verkeerd of onbekend bestand geeft een duidelijke melding. Bestanden groter dan 5 MB worden geweigerd.
- **Getest** in headless Firefox, breed en smal:
  - Een tocht met twee standaardroutes, een stuk over de paden en een parkeerplaats exporteren, weggooien en weer inlezen geeft precies dezelfde tocht.
  - Dubbel inlezen voegt niets toe, en een verkeerd bestand geeft een melding.
  - Inlezen via de echte bestandskiezer werkt.

## Voorstellen en open vragen
- Later eventueel een GPX uit een andere app (Komoot, Outdooractive) inlezen en daar hutten bij zoeken. Victor koos nu voor alleen het eigen tochtbestand.
- Dit staat alleen in de schets. Moet de echte kaart het ook krijgen?

## Voor de volgende keer
- Kijken of het bestand ook handig is om tochten tussen Mark en Victor uit te wisselen.
