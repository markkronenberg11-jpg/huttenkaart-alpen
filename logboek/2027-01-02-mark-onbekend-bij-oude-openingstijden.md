# Onbekend bij openingstijden die we niet hebben nagekeken

**Wie:** Mark (met Claude) · **Datum:** 2027-01-02 · **Branch:** `fix/onbekend-bij-oude-openingstijden`

## Gedaan
- Bij 357 hutten zonder nagekeken maanden stond nog de ruwe tekst uit OpenStreetMap ("Jun 15-Sep 30"), op de kaart en in de schets. In onze steekproef klopte die vaak niet, dus daar staat nu "onbekend". De tekst blijft in `huts.json` staan.
- Schets: in het Duits en Engels stond bij de prijs half Nederlands ("een alpenvereniging"). Dat kwam door de nieuwe algemene regel "{} van {}"; de vaste zinnen gaan nu voor.
