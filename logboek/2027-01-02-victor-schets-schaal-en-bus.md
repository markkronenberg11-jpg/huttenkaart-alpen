# Schets: schaalbalk, zoomniveau, rustiger overzicht en zelf kiezen waar je uit de bus stapt

**Wie:** Victor (met Claude) · **Datum:** 2027-01-02 · **Branch:** `feature/schets-ux-2`

## Gedaan
- **Schaalbalk** rechtsonder, onder de kaartknoppen. Hij schuift met de knoppen mee als er een paneel opengaat.
- **Zoomniveau** naast de schaalbalk ("zoom 12,3"), zodat je makkelijk kunt doorgeven wat je ziet. Het getal volgt de taal (12.3 in het Engels).
- **Uitgezoomd (onder z8,8) geen hutten meer:** alleen de hutten van je eigen tocht blijven staan. Klikken zoomt nog steeds in.
- **Met de bus terug: zelf kiezen waar je uitstapt.** Waar je instapt kies je zoals eerst. Daarna staan alle haltes van de lijn na de jouwe:
  - op de kaart als bolletjes. Aanwijzen laat de halte oplichten ("Hier uitstappen: …"), klikken kiest hem. De rit tot je halte is vol getekend, de rest van de lijn licht.
  - in het paneel onder "Terug naar het dal", in de lijst "Waar stap je uit?", met de afstand tot je auto. De halte met de kortste wandeling heet "voorgesteld".
  - Na het kiezen wordt de wandeling naar je auto opnieuw uitgerekend. De keuze blijft bij je tocht (`S.own.bu`).
  - De haltenamen komen nu mee uit Overpass (`node(r.r);out tags;`).
- Nieuwe teksten staan in `schets/teksten.js`.
- Getest in headless Firefox: Neustift → bushalte Falbeson gaf bus 592 met 37 haltes; kiezen in de lijst (Krößbach Lift) en op de kaart (Innerauten) werkt, ook in het Engels.

## Voorstellen en open vragen
- Stoppen er meer lijnen bij je halte, dan bieden we alleen de lijn met de kortste wandeling aan. Een andere lijn kiezen kan nog niet.
- In Ranalt vond de schets geen lijn: de halte staat daar niet als `highway=bus_stop` in OpenStreetMap.
- `taaltest.js` niet gedraaid (geen Node op deze computer).

## Besloten
- Victor: hutten pas vanaf ongeveer z8,7 tonen; uitgezoomd alleen je tocht.

## Voor de volgende keer
- Eventueel een andere buslijn kunnen kiezen.
