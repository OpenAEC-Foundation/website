# The design working life

Source: https://open-aec.com/en/wiki/ontwerplevensduur/ (updated 2026-12-21)

## What is the design working life?

The **design working life** is the period during which the structure must do what it is intended for, with normal maintenance, but without major repairs. You agree that period before you start calculating. Then you design so that the structure stays safe and usable for that whole period.

That sentence contains three things:

- **An agreed period.** It is a design choice, not a prediction. A dwelling with a design working life of 50 years does not collapse after 51 years. Many buildings stand much longer, and that is fine as long as they are maintained and assessed.
- **With maintenance.** You may assume that paint is touched up, gutters are cleaned and leaks are repaired. You do have to state that maintenance.
- **Without major repair.** The load-bearing parts do not need to be replaced or strengthened in that period.

The Besluit bouwwerken leefomgeving (Bbl), the Dutch building regulations, requires that a structure does not collapse during the design working life from NEN-EN 1990 (Eurocode 0 with the Dutch national annex) (article 4.12). So the design working life is a legal anchor point of your whole calculation.

## Why it matters

The design working life looks like a number you just fill in. But a lot depends on it:

- **The loads.** The longer a structure stands, the greater the chance that it experiences a severe storm or heavy snow.
- **Durability.** Concrete must protect its reinforcement for longer, steel must not rust for longer, timber must not rot for longer. That determines the concrete cover, the corrosion protection and the timber species.
- **Fatigue.** For structures that are often loaded back and forth, the number of cycles over the whole working life counts.
- **Creep and shrinkage.** Concrete and timber deform over the years. You calculate the final value, at the end of the working life.
- **Cost and sustainability in a broader sense.** A longer working life costs more material now, but can mean less demolition and new construction later.

If you choose it too short, the structure is too light for the real period of use. If you choose it too long without reason, the client pays for something they do not need.

## The design working life classes

NEN-EN 1990 divides the design working life into classes. The **Dutch national annex** has its own table for this, which differs from the European one. In the Netherlands you use this classification:

| Class (NL) | Design working life | For |
| --- | --- | --- |
| 1 | 5 years | Temporary structures, such as a temporary unit or a structure with a temporary permit. |
| 2 | 15 years | Agricultural and horticultural buildings and industrial buildings of one or two storeys, for production only, with few people inside. |
| 3 | 50 years | Buildings and other common structures: dwellings, offices, schools, care buildings, halls for other purposes. |
| 4 | 100 years | Monumental buildings. The client decides whether a building is monumental. |

For temporary structures, the Bbl explicitly names two options in article 4.15: **5 years** or **15 years**. That is why, under the Bouwbesluit 2012 (the former Dutch building decree), class 1 was split in the Regeling Bouwbesluit (its ministerial regulation) into 1A (5 years) and 1B (15 years). If you work on a temporary structure, look up the current rules.

#### Watch the numbering

The European table in NEN-EN 1990 has five classes with different numbers: 1 is about 10 years, 2 is 10 to 25 years, 3 is 15 to 30 years, **4 is 50 years** and 5 is 100 years. In the Dutch table, **50 years is class 3**. So if you read a foreign book or a European worked example, ‘class 4’ can mean the same as our ‘class 3’. That is why you always write the number of years in your report, not just the class number.

Bridges, tunnels and other large civil engineering works often get 100 years or more. That is then in the requirements of the client, such as a road authority. In residential and non-residential building you rarely come across it.

## Loads and time: the reference period

The characteristic value of wind and snow in the Eurocodes is chosen as the value that is exceeded **on average once in 50 years**. The probability of that per year is 2%. That does not mean the value occurs exactly once in 50 years. The probability that it is exceeded at least once in a given period grows with the length of that period:

The period with which you determine the loads is called the **reference period**. For buildings it is normally equal to the design working life of 50 years, and then you use the values from the load standards as they are. For a shorter period you may reduce wind and snow. NEN-EN 1991-1-4 (wind) and NEN-EN 1991-1-3 (snow) give a method for this. For a longer period they become higher.

### Lower limit: 15 years if people can be put at risk

This is an important Dutch convention. Where human safety is concerned, you do not want the probability of an accident per year to increase just because the structure is temporary. That is why for **CC1b, CC2 and CC3** you calculate the loads with a reference period of **at least 15 years**, even if the structure stays for a shorter time. Only for **CC1a**, where almost no people can be put at risk, may the reference period be shorter, down to 1 year. See [consequence class and reliability](https://open-aec.com/en/wiki/gevolgklasse-en-betrouwbaarheid/) for those classes.

#### Example

A temporary school unit stands for 5 years. The design working life is 5 years, but a school is CC2. So you calculate the wind and snow with a reference period of 15 years, not 5. A temporary storage tent on a farmyard (CC1a) may be calculated with a shorter period.

When assessing existing buildings with NEN 8700 you also work with a reference period, usually 15 years. You can read about that on the page [existing buildings](https://open-aec.com/en/wiki/bestaande-bouw/).

## Durability: concrete and cover

In concrete you see the design working life very directly in the **concrete cover**: the layer of concrete between the outside surface and the reinforcement. That layer protects the steel against rusting. Carbon dioxide and, where there is salt, chloride slowly penetrate the concrete. As soon as they reach the reinforcement, it can start to rust. A thicker cover gives more years before that happens.

NEN-EN 1992-1-1 governs this with a **structural class**. For 50 years the basic class is **S4**. For 100 years, in the recommended table (4.3N), you go **two classes up**, to S6. You read the minimum cover for durability from table 4.4N, per exposure class and structural class. Always also check the Dutch national annex to Eurocode 2.

A few values from the recommended table as an illustration: inside a dry building (XC1) the minimum cover for durability is 15 mm for S4 and 25 mm for S6. In the ground or in a wet place (XC2) it is 25 mm for S4 and 35 mm for S6. This is only the durability part. The cover you put on the drawing is larger: an allowance for construction deviations is added, and sometimes a requirement for fire or bond.

The class may also go down, for example with a higher concrete strength or for a slab-shaped element. That is in the same table. You can read more about concrete and exposure classes on the page [materials in the structure](https://open-aec.com/en/wiki/materialen-in-de-constructie/).

## Timber, steel and fatigue

### Steel: the corrosion protection lasts less long than the building

A steel beam in a dwelling must last 50 years. A paint system rarely lasts 50 years. The standard for paint systems on steel, NEN-EN-ISO 12944, speaks of a **durability range**: low (up to 7 years), medium (7 to 15 years), high (15 to 25 years) and very high (more than 25 years). That is the time until the first major maintenance, not the working life of the beam.

So you have to choose: either the protection is so good that it lasts the whole design working life without maintenance, or maintenance becomes part of the agreement. Steel that can no longer be reached after construction, such as a beam in the cavity, cannot be repainted. That is why it is usually hot-dip galvanised. Read more on the page [corrosion protection of steel](https://open-aec.com/en/wiki/conservering-staal/).

### Timber: protection by design

Timber that stays dry lasts a very long time. Timber that gets wet again and again and cannot dry out can start to rot within a few years. With a long design working life, for outdoor applications you choose a durable timber species or treated timber, and you design so that water drains away quickly. Watch out for a common confusion: the **load-duration class** and the factor k_mod in Eurocode 5 are about how long a load acts (short, medium, permanent), not about the design working life of the building.

### Fatigue

A structure that is loaded with varying loads very often can fail under a load far below its strength. Think of a crane runway, a bridge, a machine foundation or a footbridge that many people walk over. You count the number of cycles over the whole design working life. So a crane runway for 50 years must withstand many more cycles than one for 15 years. In an ordinary dwelling, fatigue usually plays no role.

### Creep, shrinkage and the foundation

Concrete and timber keep deflecting slowly under a permanent load. In the calculation of long-term deflection you use the final value, at the end of the working life. Time also plays a role in foundations: steel sheet piles and piles lose thickness through corrosion, and the standard gives corrosion allowances for that which depend on the number of years.

## Choosing with the client

The design working life is an agreement with the client. For an ordinary dwelling or office, 50 years is so obvious that nobody asks about it. Still, it is good to choose it deliberately, and to record it.

1. **Ask about the plans for the building.** Will it stay, or is it temporary? Is there a temporary permit? Is it a monument, or will it become one?
2. **Choose the class** from the Dutch table. For buildings that is almost always class 3, 50 years. If the client wants longer, for example 100 years, record that explicitly.
3. **Check the lower limit of the reference period.** For a temporary structure that people enter: loads with at least 15 years.
4. **Record the maintenance assumptions.** Which parts must be maintained, and when? For example: inspect the paint system on indoor steel every so many years.
5. **Carry it through** into the concrete cover, the corrosion protection, the choice of timber and, where relevant, fatigue.
6. **Write it in your design basis**, with the class number *and* the number of years.

#### Special cases

- **A temporary building that stays after all.** If a temporary unit becomes permanent after five years, the original calculation is no longer correct. Then the structure must be reassessed.
- **Reusable structures**, such as demountable halls or temporary structures that are rebuilt elsewhere, are loaded and transported several times in their life. Do not calculate them as a one-off temporary structure.
- **An extension to an old building.** The new part simply gets its own design working life of 50 years. The old part does not get ‘another 50 years’; you assess that with NEN 8700.

## Worked example: extension Lindelaan 14

The extension to the 1994 terraced house is a permanent extension of a dwelling. There is no temporary permit and it is not a monument.

- **Class:** 3, design working life 50 years. The reference period for the loads is also 50 years. So you take wind and snow as they are in the load standards.
- **Consequence class:** CC1, see [consequence class and reliability](https://open-aec.com/en/wiki/gevolgklasse-en-betrouwbaarheid/). Together with 50 years, that gives β = 3.3.
- **Strip foundation** of the extension: in the ground, exposure class XC2. For 50 years and structural class S4, the minimum cover for durability is 25 mm. The allowance for construction is added on the drawing. Had the client asked for 100 years, it would have been 35 mm.
- **Steel beam** `HEA 220` above the opening: also carries the façade masonry. If part of it lies in the cavity, that part can no longer be reached for maintenance after construction. Then it is hot-dip galvanised, so that the protection lasts the design working life without repainting. Steel that lies entirely inside and is accessible may get a paint system.
- **Timber joists** of the flat roof: inside, dry and ventilated. No special measures needed, provided the roof covering is maintained.
- **Existing house:** is now just over 30 years old. There, ‘the clock does not start again’. Existing members that are loaded more heavily are assessed to NEN 8700, with the reference period that goes with it.

In the example calculation sheet you choose the design working life class in a blue input field; the design working life in years is shown next to it. In Open CalcSheet Studio the design working life is project data, just like the consequence class, and it applies to every calculation sheet.

## What do you write in the report?

Put the design working life in section 4.1, directly below the consequence class. State the class number, the number of years, the source and the maintenance assumptions that matter.

#### Example text

Design working life class 3, design working life 50 years, to NEN-EN 1990 with the Dutch national annex (buildings and other common structures). The reference period for the loads is 50 years. The assumption is normal maintenance according to the owner's maintenance plan. New steel members that can no longer be reached after construction are hot-dip galvanised. The concrete cover has been determined for structural class S4 (50 years); see the calculation of the concrete members and the drawing.

For a temporary structure, state the difference between design working life and reference period clearly, for example:

Temporary structure, design working life 5 years (Bbl article 4.15). The structure is in consequence class CC2; the loads have therefore been determined with a reference period of 15 years.

## Common mistakes

- **Mixing up the European and the Dutch numbering.** ‘Class 4, 50 years’ comes from the European table; in the Netherlands 50 years is class 3. Always write the years as well.
- **Thinking that the structure is ‘used up’ after 50 years.** The design working life is a calculation agreement. After that time the building must be reassessed, not demolished.
- **Choosing a shorter working life to save money** for a building that in reality will stay. The calculation then does not match the real use.
- **Calculating the loads with 5 years for a temporary building with people in it.** From CC1b upwards the reference period is at least 15 years.
- **Confusing the durability range of a paint system with the design working life.** A 15-year paint system on a 50-year beam needs maintenance, and that maintenance must be possible.
- **Seeing k_mod or the load-duration class for timber as the working life of the building.** That is about how long a load acts.
- **Agreeing a longer working life without working out the consequences.** 100 years also means a different concrete cover, corrosion protection and load.
- **Not writing down the maintenance assumptions.** Then the owner does not know what to do to achieve the working life.

## Sources and further reading

- NEN-EN 1990 with the Dutch national annex: the Dutch table with design working life classes. Available from NEN.
- Besluit bouwwerken leefomgeving (Bbl), article 4.12 (no collapse during the design working life) and 4.15 (temporary structure, 5 or 15 years): [wetten.overheid.nl](https://wetten.overheid.nl/BWBR0041297/) (in Dutch), also readable via [omgevingsweb.nl](https://omgevingsweb.nl/wetgeving/besluit-bouwwerken-leefomgeving/hoofdstuk-4-nieuwbouw/afdeling-4-2-veiligheid/%C2%A7-4-2-1-constructieve-veiligheid/artikel-4-15-tijdelijk-bouwwerk/).
- Staatscourant 2015, no. 17338, [amendment of the Regeling Bouwbesluit 2012](https://zoek.officielebekendmakingen.nl/stcrt-2015-17338.html) (in Dutch): the amended Dutch table with design working life classes, with the split of class 1 into 1A and 1B.
- Betonhuis, [Beton en de technische levensduur](https://betonhuis.nl/betonhuis/beton-en-de-technische-levensduur) (in Dutch: concrete and the technical service life): class 3 (50 years) and class 4 (100 years, at the client's discretion).
- TNO, [Veiligheidsbeoordeling bestaande bouw, achtergrondrapport bij NEN 8700](https://publications.tno.nl/publication/34614949/zAI60C/TNO-060-DTM-2011-03086.pdf) (in Dutch: safety assessment of existing buildings, background report to NEN 8700) (2011): the minimum reference period of 15 years and its background.
- Steenbergen, Vrouwenvelder and Scholten, [Veiligheidsfilosofie bestaande bouw](https://www.cementonline.nl/artikelen/veiligheidsfilosofie-bestaande-bouw) (in Dutch: safety philosophy for existing buildings), Cement (2012).
- Handboek Tunnelbouw, [Eurocode NEN-EN 1990](https://www.handboektunnelbouw.nl/ontwerpaspecten/eisen-en-beoordelingsaspecten/normen-en-richtlijnen-voor-het-constructieve-ontwerp/eurocode-nen-en-1990-grondslagen-van-het-constructief-ontwerp/) (in Dutch): the European classification into five classes and the reference period.
- European Commission (JRC), [Eurocode 2: background and applications, design of concrete buildings](https://law.resource.org/pub/eu/eurocode/guidance/1110_WS_EC2.pdf) (2014): structural classes and minimum cover (tables 4.3N and 4.4N).
- NEN-EN 1991-1-3 (snow) and NEN-EN 1991-1-4 (wind): loads for a different reference period. NEN-EN-ISO 12944: durability range of paint systems on steel.
- On this wiki: [consequence class and reliability](https://open-aec.com/en/wiki/gevolgklasse-en-betrouwbaarheid/), [corrosion protection of steel](https://open-aec.com/en/wiki/conservering-staal/), [existing buildings](https://open-aec.com/en/wiki/bestaande-bouw/).

This page explains things in its own words and does not replace the standard. For a real project, check the current standard and national annex, and the rules in the Bbl.
