---
title: Cone penetration tests and site investigation
description: What a cone penetration test measures, how to read the graph, how many tests you need in the Netherlands, how deep they go and what else you may need.
---

A building stands on the ground, and you cannot see that ground. Site investigation tells you which layers there are, how strong they are and how high the groundwater is. In the Netherlands it almost always starts with a cone penetration test, a "sondering" in Dutch.

This article explains how to plan the investigation and how to read a test. The foundation report itself is made by a geotechnical engineer.

## What is a cone penetration test? {#sondering}

In a cone penetration test a heavy truck pushes a steel rod with a cone at the tip into the ground. It does so at a constant speed of about 20 mm per second. On the way down the cone measures how much force that takes. This gives you a number for every depth, without bringing any soil up. The international abbreviation is CPT. The standard for electrical cone penetration testing is NEN-EN-ISO 22476-1.

| Measurement | Symbol | Unit | What it says |
|---|---|---|---|
| Cone resistance | q<sub>c</sub> | MPa (N/mm²) | The resistance at the tip. High in dense sand, low in clay and peat |
| Sleeve friction | f<sub>s</sub> | MPa | The friction along a sleeve just above the tip. In Dutch also called "kleef" |
| Friction ratio | R<sub>f</sub> | % | f<sub>s</sub> divided by q<sub>c</sub>. Helps to recognise the soil type |
| Pore pressure | u<sub>2</sub> | MPa | The pressure of the water just behind the tip. Only with a cone that measures pore pressure |

The letters with the number tell you the type on Dutch documents. **D** is a test without sleeve friction, **DKM** a test with sleeve friction. In old archive documents not every test has sleeve friction. Without it, the soil type is much harder to determine.

![A cone penetration test truck of the US Geological Survey](/shared/assets/wiki-fotos/sondeerwagen.jpg)

## Reading a cone penetration test {#lezen}

The graph runs from top to bottom, like the ground itself. The depth is on the vertical axis, usually in metres relative to NAP, the Dutch reference level. The cone resistance and the friction ratio are on the horizontal axis.

Read in this order:

1. **The ground level.** At what height relative to NAP does the test start? Compare that with the floor level of your building.
2. **The top metres.** These are often pre-drilled or disturbed. The measurement says little there.
3. **The soft layers.** A low cone resistance with a high friction ratio points to clay or peat. Those layers settle when you load them.
4. **The bearing layer.** Look for the depth where the cone resistance rises sharply and the friction ratio is low. That is usually sand.
5. **The thickness of that layer.** A thin sand layer with clay below carries less than the peak in the graph suggests.
6. **All tests side by side.** Does the sand start at the same depth everywhere? Differences matter more than the average.

### Soil type from the friction ratio

| Soil type | Friction ratio R<sub>f</sub> |
|---|---|
| Gravel and coarse sand | 0.2 – 0.6 % |
| Sand | 0.6 – 1.2 % |
| Silt, loam and loess | 1.2 – 4.0 % |
| Clay | 3.0 – 5.0 % |
| Pot clay (stiff glacial clay) | 5.0 – 7.0 % |
| Peat | 5.0 – 10.0 % |

These values come from the explanation by a testing company in a [public investigation report](https://repository.officiele-overheidspublicaties.nl/externebijlagen/exb-2016-8965/currentItem) (in Dutch). They are a guideline. They apply to an electrical cone, in undisturbed soil below the groundwater. The ranges overlap, and other reports draw the boundaries slightly differently. So check the soil type with a borehole or with local experience.

## Other site investigation {#ander-onderzoek}

A cone penetration test gives resistances, not soil in your hand. Sometimes more is needed.

| Investigation | What you get | When |
|---|---|---|
| Hand auger boring | Soil type of the top metres | For a shallow foundation, or to look at the top layer |
| Mechanical boring with samples | Soil from every layer, for laboratory testing | If settlement, raising the ground or an excavation matters |
| Laboratory tests | Weight, strength and compressibility | For a settlement or stability calculation |
| Standpipe (Dutch: peilbuis) | The groundwater level, over a longer time | For a basement, dewatering or a shallow foundation |

A groundwater level measured once in a borehole is a snapshot. The level changes with the season and the rainfall. If your calculation depends on water, for example for [uplift](/en/wiki/drijfvermogen-en-diepgang/), you need measurements over a longer period.

Site investigation for the foundation is not the same as an environmental soil survey. The latter is about contamination. A building project often needs both.

## How many tests? {#aantal}

The rules are in Eurocode 7: NEN-EN 1997-1 and NEN-EN 1997-2, with the Dutch national annex. Part 1 and the annex are combined in [NEN 9997-1](/en/wiki/normen/#eurocodes). Clause 3.2.3 is about the investigation points.

The essence: the distance depends on how much the ground varies. The [municipality of Almere](https://www.almere.nl/fileadmin/files/almere/wonen/Bouwen/Richtlijnen_Constructie_Gem._Almere_vanaf_01-01-2024__versie_3.21_.pdf) (in Dutch) summarises that clause as follows:

| Difference in pile capacity between the tests | Average distance |
|---|---|
| up to 30 % of the average | at most 25 m |
| up to 40 % of the average | at most 20 m |
| up to 50 % of the average | at most 15 m |

You only know that difference after the investigation. If you start with 25 m and the differences turn out larger, you have to add tests. That takes time, because the truck has to come back.

### Numbers from practice

These numbers come from the source article, by a structural engineering office. They are practice values for a first quotation, not a requirement of the standard.

| Building | Number of tests |
|---|---|
| Detached home | 2: in the middle in front of the front facade and in the middle behind the rear facade |
| Semi-detached or terraced homes | at least 4, around the building, at most 25 m apart |
| Building of 10 × 25 m | 4 |
| Building of 10 × 35 m | 6 |
| Building of 25 × 25 m | 4. That is tight: the middle of the building is not investigated |
| Building of 30 × 30 m | 9 |

![Example: a home ("woning") with test 1 at the front and test 2 at the rear. The triangle is the symbol for a cone penetration test.](Sondering_1.png)

### A municipality may ask for more

In Almere the ground varies strongly. The municipality advises a grid of 15 × 15 m there. For a home larger than 9 × 9 m you then soon need 4 tests. In areas with very variable ground the advice is 10 × 10 m. It is advice, not law. So ask your municipality beforehand whether there are local guidelines.

### Practical points

- **Distance to existing buildings:** allow about 2 m. The truck needs that space. This is a practice value from the source.
- **Access:** can the truck reach the site? There are smaller machines for a back garden.
- **Cables and pipes:** have them located before testing.
- **Recording:** note the RD coordinates (the Dutch grid) and the ground level in NAP for every point.

## How deep? {#diepte}

The test has to go deeper than the foundation, because the ground below the pile tip or the strip also carries load. NEN-EN 1997-2 gives guide values in annex B.3. For piles you continue below the pile tip level to at least the largest of these three:

- 5 m;
- 3 times the diameter of the pile base;
- the smaller side of the rectangle around the pile group.

So you can only choose the depth well once you know which layer you want to found on. Look at existing tests nearby first. We took these values from a public rendering of the annex, not from the standard itself. Decide on the final depth together with the geotechnical engineer and check the Dutch rules in NEN 9997-1.

## First look at what exists {#bestaande-gegevens}

Many tests are public. They are in the Dutch [Key Register of the Subsurface (BRO)](https://www.pdok.nl/introductie/-/article/bro-geotechnisch-sondeeronderzoek-cpt-) (in Dutch) and in the archive of DINOloket. For an existing building there may also be tests in the building file. See [archive research](/en/wiki/bestaande-bouw/#archief).

With [Open Geotechniek Studio](/en/open-geotechniek-studio/) you load the tests and boreholes in an area from the BRO. You put them side by side, draw a site plan to scale and make a report. The program is free and open source. Its pile calculations are drafts: they do not replace checked advice.

A test from the neighbours does not replace your own investigation. It does help to decide how deep and how close together you should test.

## From test to foundation report {#advies}

1. **Soil profile.** The engineer divides the ground into layers and determines the properties of each layer.
2. **Shallow foundation or piles?** If there is good bearing ground just below the building, a strip or raft may be enough. If there are soft layers, piles are needed.
3. **Pile tip level.** The level is in the bearing layer, with enough firm ground below it. It may differ per test.
4. **Capacity.** The pile gets its capacity from the tip and from the shaft. If a soft layer settles along the pile, that ground hangs on the pile instead. This is called negative skin friction, and it is added to the load.
5. **The number of tests counts.** The calculation contains correlation factors that depend on the number of tests and on the stiffness of the building. More tests can give a more favourable factor.
6. **Construction.** The report also covers the pile type, the risks for the neighbours and the checks during pile driving.

For that report the structural engineer supplies the loads: the force per strip or per pile. How to determine them is explained in [vertical load transfer](/en/wiki/verticale-belastingafdracht/#fundering). The result goes on the pile plan. What belongs on it is in the [pile plan checklist](/en/wiki/checklists-per-tekening/#palenplan).

## Common mistakes {#fouten}

- **Ordering too late.** Without tests the geotechnical engineer cannot start, and without the report the structural engineer cannot continue.
- **Looking at the average only.** The worst test often governs.
- **Not deep enough.** If the test stops just inside the sand, you do not know whether there is a soft layer below.
- **Mixing up depth and NAP.** A depth below ground level is not the same as a level in NAP.
- **Leaving the tests off the site plan.** Then nobody knows which graph belongs to which corner.
- **Forgetting the existing foundation in a [renovation](/en/wiki/bestaande-bouw/).** If it gets more load, you need ground data there too.

## Further reading {#verder}

- [Rules of thumb for housing](/en/wiki/vuistregels-woningbouw/#fundering): first sizes for foundation beams and strips.
- [The system of standards](/en/wiki/normen/): what NEN 9997-1 and NEN-EN 1997 are.
- [Structural drawings](/en/academy/constructietekeningen/): the course where you learn to draw a pile plan.
