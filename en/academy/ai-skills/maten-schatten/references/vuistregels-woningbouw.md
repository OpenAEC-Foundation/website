# Rules of thumb for housing

Source: https://open-aec.com/en/wiki/vuistregels-woningbouw/ (updated 2026-12-22)

With a rule of thumb you can estimate in a minute how deep a beam or how thick a floor will be. That helps in a sketch design and when checking a result. This article lists the rules for homes. They come from Dutch practice.

## Read first: a rule of thumb is not a calculation

Use these rules for a first estimate only. They never replace a calculation. A permit, an order and construction need a calculation to the Eurocodes with the Dutch national annexes.

A rule of thumb does not know your loads, supports and requirements. A heavy wall on the floor, a large opening or drifting snow quickly makes a member too light. How to get from estimate to calculation is taught in the course [Writing a structural calculation report](https://open-aec.com/en/academy/rekenrapport/). The formulas are on the [formula sheet](https://open-aec.com/en/wiki/constructieleer-formules-a/).

Every rule states where it comes from:

- **Practice value from the source:** from the handbook of a structural engineering office on bouw.wiki. We found no standard or other public source for it.
- **Calculated:** worked out for this article, with the assumptions listed.
- The other rules have a link to the source.

## Depth from the span

These ratios are in the [structural pocket guide of Ghent University](https://www.ugent.be/ea/architectuur/nl/onderzoek/onderzoeksprojecten/overzicht/tijd-voor-een-traagheidsmoment/260427_structural-pocket-guide_v4-nl_tilke-devriese.pdf) (in Dutch), which takes them from a textbook for architects. L is the span.

| Member | Depth | Example at 5 m |
| --- | --- | --- |
| Beam or joist, light load | L/20 | 250 mm |
| Beam or joist, heavy load | L/18 | 280 mm |
| Floor slab on two supports | L/30 | 170 mm |
| Truss on two supports | L/14 | 360 mm |

For a cantilever you divide the length of the cantilever by 7. A cantilever of 1.5 m is then about 210 mm deep.

The rule covers all materials together, so it is rough. It says nothing about the width, the spacing or the section.

## Timber joists

### Span per joist depth

This table was calculated for spruce joists 71 mm wide in C24, at 610 mm centres, on two supports, in consequence class CC1 and service class 1.

| Joist | Floor in a home | Flat roof |
| --- | --- | --- |
| 71 × 171 mm | 3.3 m | 4.5 m |
| 71 × 196 mm | 3.8 m | 5.2 m |
| 71 × 221 mm | 4.2 m | 5.8 m |
| 71 × 246 mm | 4.7 m | 6.5 m |
| 71 × 271 mm | 5.2 m | 7.2 m |

The assumptions:

- **Floor:** permanent 0.60 kN/m², variable 1.75 + 0.8 kN/m² for [light partitions](https://open-aec.com/en/wiki/veranderlijke-belastingen/#scheidingswanden), and separately the point load of 3 kN on one joist.
- **Roof:** permanent 0.46 kN/m², maintenance load 1.0 kN/m², and separately the point load of 1.5 kN on one joist.
- **Checked:** bending and deflection, with the [deflection limits](https://open-aec.com/en/wiki/vervormingseisen/#grenswaarden) for ordinary floors and roofs.
- **Not checked:** vibrations, shear, bearing pressure, fire, masonry walls on the floor, drifting snow, wind, ponding, gravel or a green roof.

As a ratio this is about L/19 for the floor and L/26 for the roof. So L/20 is just too shallow for a residential floor with light partitions. For a floor, always check the [vibrations](https://open-aec.com/en/wiki/trillingen/) as well: they may require a deeper joist.

### Sizes and spacing

| Subject | Rule | Origin |
| --- | --- | --- |
| Spruce joists | Strength class C24 | Practice value from the source, the same as [the standard set](https://open-aec.com/en/wiki/materialen-in-de-constructie/#hout) |
| Joists or wall with sheathing | 610 or 407 mm centres | Follows from the sheet length of 2440 mm: 2440 / 4 = 610 and 2440 / 6 = 407 |
| Hardwood with boards | 500 or 600 mm centres is also possible | Practice value from the source: boards have no fixed sheet size |
| Azobé (ekki) | Strength class D70 | Practice value from the source; take the class from the supplier |
| Common azobé sizes | 80 × 200 and 40 × 140 mm | Practice value from the source |

## Steel beams and columns

- **First depth:** L/20, or L/18 with a heavy load. See the table above.
- **Beam:** prefer a larger HEA to an HEB. A deeper section is stiffer per kilo of steel, and in beams the deflection often governs the size. Practice value from the source.
- **Column:** prefer an HEB to an HEA of the same size. The HEB has thicker flanges and is therefore also stronger and stiffer in the weak direction. That matters in a column, because it can buckle in two directions. Practice value from the source.

An example shows how rough the rule is. In the article on [deflection limits](https://open-aec.com/en/wiki/vervormingseisen/#voorbeeld) an HEA 220 carries a facade over 5.3 m. That beam is 210 mm deep, so L/25. L/20 would have given 265 mm. A wide section can be shallower than the rule says, a narrow section cannot.

Stronger steel does not help against deflection: S355 is just as stiff as S235.

## Concrete floors

Hollow-core slabs on a building site Photo: [Elie Malti](https://commons.wikimedia.org/wiki/File:Hollow_core_slab.JPG), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0)

### Cast in situ slab

Start with a thickness of L/30 for a slab on two supports. At 5 m that is about 170 mm. Then check the slenderness to NEN-EN 1992-1-1, clause 7.4.2. That check looks at the effective depth, the amount of reinforcement and the scheme: a continuous slab may be more slender than a slab on two supports, a cantilever much less. [The Concrete Centre](https://concretecentre.com/Codes/Eurocode-2/Deflection.aspx) explains how it works.

In a home something else often determines the thickness: sound insulation between homes, pipes in the floor or fire resistance.

### Hollow-core floor

We do not give a ratio for hollow-core slabs. The span depends on the prestress, the load and the finish, and differs per supplier. Use the supplier's chart or table. Watch three things:

- The slab spans in one direction. See [floors](https://open-aec.com/en/wiki/verticale-belastingafdracht/#vloeren).
- A 200 mm slab with filled joints weighs about 3.1 kN/m². See [permanent loads](https://open-aec.com/en/wiki/blijvende-belastingen/#bronnen-waarden).
- The required bearing is below.

## Load-bearing walls

For single-family homes, the Dutch code of practice NPR 9096-1-1 gives simple rules. According to a [public calculation](https://repository.officiele-overheidspublicaties.nl/Bijlagen/TerInzageLegging/2024/til-2024-34358/1/bijlage/4.1_230282-b01_-_Stat_berek_bovenbouw_-_r0.pdf) (in Dutch) that cites clause 5.4 of the 2012 edition, the stability calculation may be left out if a series of conditions is met. These are among them:

| Subject | Condition |
| --- | --- |
| Depth of the home | at most 10 m |
| Storeys | at most two, plus a storey in the roof |
| Clear storey height | at most 2.7 m |
| Permanent floor load | at least 4.0 kN/m² |
| Thickness of the load-bearing wall | at least 120 mm |
| Thickness of the piers | at least 100 mm |
| Width of a pier | at least 300 mm |
| Foundation beams | at least 350 × 470 mm |

This is not the complete list. There are also requirements for tying the floors and for the total width of the piers. Read the document itself before you use it.

As a first estimate for a masonry load-bearing wall, 120 mm is therefore a lower limit. A wall between two homes is often thicker because of the sound requirement. How a building becomes stable is explained in [stability](https://open-aec.com/en/wiki/stabiliteit/).

## Lintels

We found no general rule for the depth of a concrete or steel lintel that we could check. Calculate it, or use the supplier's table. What is known:

- A brick-on-edge course (Dutch: rollaag) can hardly carry any force itself. According to the [Dutch brick industry](https://www.knb-keramiek.nl/media/266007/draagconstructies-boven-gevelopeningen.pdf) (in Dutch) it is only enough for small openings up to about 800 mm, without a point load or a movement joint just above the opening.
- A flat brick arch (Dutch: strek), with bricks laid as wedges, can span up to 1.50 m if it is one brick high and up to 1.80 m if it is one and a half bricks high, according to the same source. The masonry beside it must be able to take the sideways thrust, otherwise it gives way and the arch sags.
- The additional deflection of a beam that carries masonry may be only 0.002 times the span. That is 1/500. See [deflection limits](https://open-aec.com/en/wiki/vervormingseisen/#grenswaarden).
- The piers beside the opening receive the load of the lintel as well. Check them too.

## Bearing lengths

| Beam | On | Length | Origin |
| --- | --- | --- | --- |
| Timber | Masonry | 100 mm | Practice value from the source |
| Timber | Concrete | 100 mm | Practice value from the source |
| Steel beam | Masonry | 100 mm | Practice value from the source |
| Steel beam | Steel | 25 mm | Practice value from the source |
| Hollow-core slab | Masonry | 90 mm | [Requirement of one supplier](https://nbd-online.nl/download/35312-Waardo-betonnen-kanaalplaatvloeren-technische-specificaties) (in Dutch), in the design |
| Hollow-core slab | Concrete | 80 mm | The same supplier |
| Hollow-core slab | Steel | 70 mm | The same supplier |

For timber on timber, timber on a timber-frame wall, timber on steel, steel on concrete and a precast concrete lintel the source gives no length. Calculate those.

The pressure on the bearing area decides whether the length is enough. Timber is weak perpendicular to the grain. The source uses about 2 N/mm² for timber and 5 N/mm² for masonry. A joist 71 mm wide on 100 mm of bearing can then take 71 · 100 · 2 = 14,200 N, about 14 kN. For a steel beam on masonry, 100 mm is often not enough: you then need a bearing plate or a concrete padstone.

## Foundation

### Foundation beams

| Beam (b × h) | Reinforcement bottom and top | Calculated: minimum reinforcement |
| --- | --- | --- |
| 350 × 500 mm | 3 bars ø12 (339 mm²) | 203 mm² |
| 350 × 400 mm | 3 bars ø10 (236 mm²) | 158 mm² |

The sizes and the bars are practice values from the source. The last column is the minimum reinforcement according to the basic formula of NEN-EN 1992-1-1, clause 9.2.1.1, for C20/25 and B500, with 40 mm cover and ø8 links. The bars are well above that. Whether they are also enough for your load and pile spacing, you only know after a calculation.

| Subject | Practice value from the source |
| --- | --- |
| Concrete class | C20/25 |
| Reinforcing steel | B500 |
| Exposure classes | XC4 and XF1 |
| Cover at the bottom | 40 mm |
| Cover at the top and sides | 35 mm |
| Links | at least ø8 if the reinforcement is tied on site, so that you can walk on it |

Mind the exposure class. XC4 and XF1 are for concrete that is alternately wet and dry and can freeze, such as the part of the beam above the ground. A foundation that is completely in the ground, below the frost line, is XC2. See [materials in the structure](https://open-aec.com/en/wiki/materialen-in-de-constructie/#beton). A more severe class may need a higher concrete class than C20/25. Check that for each project.

### Shallow foundation

- **Depth:** foundation reports use about 0.8 m below the future ground level to stay below the frost.
- **Width:** the same type of report gives 0.3 m as the lower limit for a strip.

Both numbers are in [this public foundation report](https://www.ruimtelijkeplannen.nl/documents/NL.IMRO.0971.BPStationsstr172-VA01/b_NL.IMRO.0971.BPStationsstr172-VA01_tb8.pdf) (in Dutch). They apply to that project. The real width and depth follow from the load and the soil. Whether a shallow foundation is possible, you see from the [site investigation](https://open-aec.com/en/wiki/sonderingen-en-grondonderzoek/).

## Timber-frame construction

The 2.8 × 40 mm or 2.8 × 50 mm nail is widely used to fix sheets to studs and rails. The source uses a shear capacity of 0.42 kN per nail. That is a practice value. The source does not say whether it is a characteristic or a design value, or for which sheet it is valid. So calculate the capacity yourself to NEN-EN 1995-1-1.

## Letters on drawings and in calculations

Do not use the letters i and l as a label, not as capitals either. They look too much like each other and like the number 1. This is an agreement from the source, not a standard.

## Reading archive documents

- **Cone penetration tests:** a D with the number means the test was done without measuring sleeve friction. DKM means with sleeve friction. Old tests do not always have it. See [cone penetration tests and site investigation](https://open-aec.com/en/wiki/sonderingen-en-grondonderzoek/#lezen).
- **Screeds:** for an upper floor in an older home the source assumes 50 mm of screed, because underfloor heating was not common then. That is an assumption. Measure it if the weight matters.

More about this is in [archive research](https://open-aec.com/en/wiki/bestaande-bouw/#archief) and [existing buildings](https://open-aec.com/en/wiki/bestaande-bouw/).

## From estimate to calculation

1. Estimate the size with a rule of thumb and draw it.
2. Determine the loads: [permanent](https://open-aec.com/en/wiki/blijvende-belastingen/) and [variable](https://open-aec.com/en/wiki/veranderlijke-belastingen/).
3. Calculate strength and deflection with the [formula sheet](https://open-aec.com/en/wiki/constructieleer-formules-a/).
4. Is the result very different from the rule of thumb? Find out why. Often there is a mistake in the load or in the units.
5. Record the calculation in a report. You learn that in the course [Writing a structural calculation report](https://open-aec.com/en/academy/rekenrapport/).
