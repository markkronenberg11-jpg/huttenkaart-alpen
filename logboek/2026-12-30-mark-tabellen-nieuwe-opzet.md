# 2026-12-30 · Mark · Nieuwe opzet van de tabellen

## Gedaan
- Alle tabellen omgezet naar de nieuwe kolommen: ID, Naam en Hoogtemeters vooraan, metadata en Bron achteraan. Nieuw zijn Slapen, Eten, Halfpension, Telefoon, Mail en drie kolommen met wat er dichtbij te doen is. Weg zijn Reserveren, Categorie, Foto goed genoeg, Ontbreekt en Opmerking.
- Nieuwe regels voor `compleet` (zie `tabellen/README.md`). Hutten waar je zeker niet kunt slapen tellen nu mee, met een streepje bij de prijs.
- Boekingslinks en opmerkingen bewaard in `tools/tabellen/kaart-extra.csv`, omdat de kaart ze gebruikt. `naar_kaart.py` geeft dezelfde gegevens als eerst, op wat extra telefoonnummers en mailadressen na.
- Activiteiten: `tools/tabellen/dichtbij.py` (toppen uit `climbs.json`, klettersteigen uit onze tegels, de rest uit OpenStreetMap).
- De scripts `maak.py` en `fouten.py` zijn weg: ze maakten de oude opzet en zijn niet meer nodig.

## Voorstellen en open vragen
- Type `onbemand` is gebleven naast berghut, alm en anders, zodat die hutten uit de telling kunnen blijven.
- "Andere activiteiten" is er alleen voor Oostenrijk. Voor andere landen eerst een OSM-extract inlezen met `activiteiten/osm.py`.

## Besluiten
- Kolommen en regels voor `compleet`: door Mark gevraagd op 30 december 2026.

## Volgende keer
- Type en Slapen invullen waar ze leeg zijn.
