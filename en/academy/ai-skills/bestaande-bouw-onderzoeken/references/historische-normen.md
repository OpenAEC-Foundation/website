# Historical structural standards in the Netherlands

Source: https://open-aec.com/en/wiki/historische-normen/ (updated 2026-12-21)

## Why this matters

If you work on an existing building, that building was once designed with the rules of its time. Those rules differ from the Eurocodes you calculate with now. The loads were different, the materials had other names and strengths, and the way of calculating was sometimes very different.

If you know which standard applied at the time, you can:

- **read and understand** an old calculation from the archive, with the correct meaning of the numbers;
- estimate **where the building may be weaker or stronger** than a new building;
- **translate** old material designations, such as a concrete grade K 225 or a steel grade Qm 37, into something you can calculate with now;
- **state with justification** in your report, under ‘Bestaande situatie’ (existing situation), which standard the building was probably designed to.

Note: the old standard is not the assessment. You assess an existing building now with NEN 8700 (the Dutch standard for assessing existing structures) together with the Eurocodes. The old standard helps you to understand the building and to make good use of information from the archive.

## The timeline in one picture

Below are the main standards per subject. The years are the years of publication or introduction. In practice a standard was often still used for a few years after the new one had appeared.

## Three ways of calculating

The biggest difference between old and new standards is not in the numbers, but in the way safety is built in. Roughly, there are three stages.

### Permissible stresses

The oldest standards calculate with the load as it actually occurs, the service load. You calculate the stress in the material and compare it with a permissible stress. That permissible stress is well below the strength. In the GBV 1912 the permissible concrete compressive stress depended on the cube strength, divided by a number that differed per type of member. So in an old calculation you see no safety factors on the load. That does not mean there is no safety in it.

### Ultimate load method with one factor

The GBV 1962 offered for the first time the option of checking the failure state: the ultimate load method, with a safety factor of 1.8 and for bending only. The Voorschriften Beton 1974 (concrete regulations 1974) made the ultimate limit state the basis for strength, with an overall factor of 1.7 on the load for reinforced concrete.

### Partial factors and limit states

The TGB 1990 series brought the system you know now: separate factors on the permanent and the variable load and on the material. Those factors are derived with probability calculations. When it was introduced, NEN called this an approach based on probability theory, instead of the deterministic approach used before. The Eurocodes work in the same way.

#### What does this mean for you?

Never simply compare a number from an old calculation with a number from your own Eurocode calculation. A ‘permissible stress’ is not a ‘design value of the strength’. Translate first: which load, which factor, which strength.

## Concrete: from GBV 1912 to Eurocode 2

For concrete the history is best documented. The first national regulations came from the Koninklijk Instituut van Ingenieurs (KIVI, the Royal Institute of Engineers), adopted on 23 March 1912. A draft for ‘betonijzervoorschriften’ (regulations for concrete reinforcing iron) had already appeared in 1909.

| Standard | Year | Designation | What is special |
| --- | --- | --- | --- |
| GBV 1912 | 1912 | KIVI | First Dutch regulations for reinforced concrete. Permissible stresses. Small concrete cover. |
| GBV 1918 | 1918 | KIVI | Limited revision. Requirements for cover become clearer. |
| GBV 1930 | 1930 | N 1009 | Becomes a standard sheet. Other types of cement also permitted. Extra cover in an aggressive environment. |
| GBV 1940 | 1940 | N 1009 | Site supervision is introduced. Stricter supervision allows higher stresses. |
| GBV 1950 | 1950 | N 1009 | Greatly extended, including flat slabs with column heads (mushroom floors). Concrete grades such as K 200 and K 250. |
| GBV 1962 | 1962 | N 1009 | Last GBV. Strength classes such as K 225 and K 300, ribbed reinforcing steel. Alongside permissible stresses now also the ultimate load method (factor 1.8, bending only). |
| VB 1974 | 1974 onwards | series of parts | Voorschriften Beton (concrete regulations). Published in separate parts from 1974. Ultimate limit state for strength, factor 1.7 for reinforced concrete. Stricter rules for shear. |
| VB 1974/1984 | 1984 | NEN 3880 | The VB parts bundled in one edition. |
| VBC 1990 and VBC 1995 | 1990–1995 | NEN 6720 | Voorschriften Beton, constructieve eisen en rekenmethoden (concrete regulations, structural requirements and design methods). Fits within the TGB 1990: partial factors. The VBC 1995 is the last Dutch concrete standard. |
| Eurocode 2 | 2012 | NEN-EN 1992 | With the Dutch national annex. Mandatory from 1 April 2012. |

Alongside the GBV there were separate guidelines from the 1950s, for example for prestressed concrete (RVB, from 1955) and precast concrete (RPB 1967). These were brought together in the VB 1974.

Up to and including the VBC, the strength of concrete was given as **cube compressive strength**. Eurocode 2 works with the **cylinder compressive strength**. So an old ‘B 25’ is not the same as a C25/30. Look up the conversion before you use an old grade in your calculation.

## Steel and timber

For a long time there was no separate national standard for steel and timber. The first one we found is the standard sheet **N 1055, the Technische Grondslagen voor Bouwvoorschriften (TGB, technical principles for building regulations)**. It appeared in 1949 and was reissued in an amended edition in June 1955: the TGB 1955. This single standard sheet covered the loads as well as the design rules for steel and timber, with permissible stresses.

| Period | Steel | Timber |
| --- | --- | --- |
| until 1949 | No national design standard found. Municipal regulations and the handbooks of the time. |  |
| 1949–1972 | N 1055: TGB 1949, from 1955 the TGB 1955. Loads, steel and timber in one standard sheet. |  |
| 1972–1991 | NEN 3851, TGB 1972 Staal (steel, 1973) | NEN 3852, TGB 1972 Hout (timber, 1973) |
| 1991–2012 | NEN 6770 and NEN 6771, TGB 1990 Staal | NEN 6760, TGB 1990 Hout |
| from 2012 | NEN-EN 1993, Eurocode 3 | NEN-EN 1995, Eurocode 5 |

Steel grades used to have different names. In old calculations you will come across, for example, Qm 37, or later Fe 360. These are close to what is now called S235, but check this in a reliable conversion table or have the steel tested if it matters. Timber was divided into quality classes that do not correspond one to one with today’s strength classes C18 or C24.

## Masonry

Masonry got its own design standard only late. The first edition of **NEN 6790, TGB 1990 Steenconstructies (masonry structures)**, dates from December 1991. At the same time a practice guideline appeared with tables for the minimum thickness of loadbearing walls in dwellings (NPR 6791). Since 2012 Eurocode 6, NEN-EN 1996, applies.

For the period before 1991 we found no national design standard for masonry. Loadbearing walls were then often sized with fixed thicknesses based on experience and the municipal regulations. We have not been able to confirm this picture with a reliable source; see what is not certain. In any case, do not assume that a strength calculation was ever made for an old masonry wall.

## Loads

The loads themselves have also changed over time. That matters: a floor designed for a lower load than is usual now may fall short when it gets a different use.

| Period | Standard | Remark |
| --- | --- | --- |
| until 1949 | municipal building bylaw | Regulated per municipality. |
| 1949–1972 | N 1055 (TGB 1949, TGB 1955) | Loads and design rules in one standard sheet. Withdrawn on 1 December 1972. |
| 1972–1991 | NEN 3850, TGB 1972 Algemeen (general, December 1972) | General part with the loads. |
| 1991–2012 | NEN 6700 and NEN 6702, TGB 1990 | NEN 6700 the basis of design, NEN 6702 the loads and deformations. |
| from 2012 | NEN-EN 1990 and NEN-EN 1991 | With the national annexes. |

Two examples show that old is not always lighter:

- **Office floors.** The TNO background report to NEN 6702 (1989) gives 2.0 kN/m² for office floors in NEN 3850 and 2.5 kN/m² in the new NEN 6702. So an office from the 1970s may have been designed for a lower floor load than is usual now.
- **Snow on industrial buildings.** A report by the VROM-Inspectie (the Dutch housing and environment inspectorate) on damage caused by snowfall notes that N 1055 and NEN 3850 actually prescribed a higher design load for industrial buildings than NEN 6702.

For residential floors NEN 6702 introduced a value of 1.75 kN/m². That value is now found in the Dutch national annex to NEN-EN 1991-1-1. We could not obtain from a reliable source which value applied to residential floors in N 1055 and NEN 3850. Look it up in the standard itself or in the archive calculation.

## From building bylaw to Bbl

A standard only applies when the law refers to it. That has changed too:

- **Until 1 October 1992** the technical requirements were in the **gemeentelijke bouwverordening** (municipal building bylaw). Municipalities worked with a model building bylaw and referred to the standards of the time. The exact link differed per municipality.
- **1 October 1992**: the first national **Bouwbesluit** (Building Decree) and the revised Woningwet (Housing Act). The technical regulations became the same nationwide, with direct references to NEN standards, including the TGB 1990.
- **Bouwbesluit 2003**: successor, still with the TGB 1990.
- **1 April 2012**: **Bouwbesluit 2012**. From then on the regulations refer to the Eurocodes with the national annexes. For existing structures they refer to NEN 8700. NEN had already withdrawn the TGB standards in 2010; for applications from 1 April 2012 the Eurocodes were mandatory. According to the sources there was no period in which you could choose between the two. Anyone who still wants to use a different standard must show that it is at least as safe (equivalence).
- **1 January 2024**: the **Besluit bouwwerken leefomgeving (Bbl)**, the Dutch building regulations under the Omgevingswet (Environment and Planning Act), replaces the Bouwbesluit 2012. It continues to refer to the Eurocodes and to NEN 8700.

## From year of construction to likely standard

Use this table to make a first estimate. It follows the same division as the lookup table in the [course’s example calculation sheet](https://open-aec.com/en/academy/rekenrapport/), which derives the concrete standard from the year of construction (1955 gives GBV 1950, 1992 gives TGB 1990). We have added the standards for steel, timber and loads alongside it.

| Year of construction | Concrete | Steel, timber and loads |
| --- | --- | --- |
| before 1912 | no national regulations | municipal building bylaw |
| 1912–1917 | GBV 1912 | municipal building bylaw |
| 1918–1929 | GBV 1918 | municipal building bylaw |
| 1930–1939 | GBV 1930 | municipal building bylaw |
| 1940–1949 | GBV 1940 | municipal building bylaw; from 1949 TGB 1949 (N 1055) |
| 1950–1961 | GBV 1950 | TGB 1949, from 1955 TGB 1955 (N 1055) |
| 1962–1973 | GBV 1962 | TGB 1955; from 1973 TGB 1972 |
| 1974–1983 | VB 1974 | TGB 1972 (NEN 3850, 3851, 3852) |
| 1984–1991 | VB 1974/1984 (NEN 3880) | TGB 1972 |
| 1992 – March 2012 | VBC 1990/1995 (NEN 6720) | TGB 1990 (NEN 6700, 6702, 6760, 6770, 6790) |
| from April 2012 | Eurocode 2 | Eurocodes with national annexes |

#### Take care near the boundaries

The year of construction in the BAG (the Dutch national register of addresses and buildings) is the year in which the building was completed. The design and the permit are often one or two years older. So a house completed in 1975 may still have been designed to the GBV 1962. Also, a new standard was not used everywhere on the same day. If the year of construction is close to a boundary, name both standards in your report until the archive settles it.

## What does the old standard mean for the assessment?

A few things you can expect per period. They are points of attention, not rules: the building itself and the archive tell you more.

#### Until about 1950

- Calculation with permissible stresses; no factors on the load.
- Small concrete cover. Risk of corrosion of the reinforcement and spalling of concrete.
- Often no calculation of masonry and timber joist floors.
- Timber foundation piles are common in the west of the Netherlands. Watch for pile rot where the groundwater level has dropped.

#### 1950–1974

- Concrete grades lower than today; design class at most around C20/25 according to an analysis of concrete bridges from that period. The actual strength is often higher.
- Shear rules that were more lenient than from the VB 1974 onwards. On paper such a member sometimes does not comply now.
- Plain reinforcement until ribbed bars came into use.

#### 1974–1991

- Ultimate load method with one factor (VB) and TGB 1972 for the loads.
- Office floors designed for 2.0 kN/m² instead of 2.5 kN/m².
- Cube strength instead of cylinder strength.

#### 1992–2012

- Partial factors, comparable to the Eurocodes. The difference in safety is usually small.
- Loads from NEN 6702 are similar to today’s.
- Watch for details that later became stricter, such as the connection of lattice girder floors (breedplaatvloeren).

## Step-by-step plan

1. **Look up the year of construction** in the BAG-viewer of the Kadaster (the Dutch land registry). Check whether it matches what you see: architectural style, materials, facade stones with a year.
2. **Read off the likely standard** in the table above. If you are close to a boundary, note both.
3. **Request the building file** from the municipality. If it contains a calculation, the standard is usually stated in the introduction. That takes precedence over your estimate.
4. **Translate the old data**: concrete grade, steel grade, timber class and the loads used. Look in particular at which floor load and which use the old calculation assumes.
5. **Compare with the new situation.** Will the use change, or will load be added? Then you know where you need to calculate.
6. **Write it down** in the report, with the source of each piece of data.

## Worked example: the terraced house from 1994

In the course, an extension is added at the back of a terraced house. The house has party walls of calcium silicate masonry, a hollow-core slab floor on the upper storey, a timber roof and a piled foundation.

1. **Year of construction.** The BAG-viewer gives 1994.
2. **Standard.** 1994 falls in the period of the TGB 1990. The first national Bouwbesluit had applied since 1 October 1992 and referred to the TGB 1990 standards. Even if the design is from 1993, it probably falls under them.
3. **Per element.** Hollow-core slab floor: VBC (NEN 6720). Calcium silicate walls: NEN 6790. Timber roof: NEN 6760. Loads: NEN 6702, with 1.75 kN/m² on the residential floor.
4. **Archive.** The archive drawings are available. They give you the dimensions of walls, floor and foundation beam. If there is also a calculation, check which loads and which pile bearing capacity were assumed.
5. **Conclusion.** Because the TGB 1990 already works with partial factors and the residential floor load is the same as today’s, you do not expect big surprises from the standard. The attention goes to what changes: the new opening in the rear facade and the extra load on the foundation beam and the piles.

## What do you write in the report?

Under ‘Bestaande situatie’ (existing situation) you state the year of construction, its source, the standard of the time and which data are available. Keep it short and always say where you got it from.

#### Example text

The house was built in 1994 (source: BAG-viewer Kadaster). Based on the year of construction, the structure was probably designed to the TGB 1990: NEN 6700 and NEN 6702 for the loads, NEN 6720 (VBC) for the hollow-core slab floor, NEN 6790 for the calcium silicate masonry and NEN 6760 for the timber roof. The building drawings are available from the municipal archive. A structural calculation was [found/not found]. The existing structure is assessed to NEN 8700 in combination with the Eurocodes.

## Common mistakes

- **Taking the BAG year as the design year** without checking whether it is close to a change of standard.
- **Copying old numbers directly.** Putting a permissible stress, a cube strength or an old steel grade into a Eurocode calculation without conversion.
- **Thinking that an old building is ‘therefore’ weaker.** Sometimes old loads are higher and the material is stronger than on the drawing.
- **Thinking that an old building is ‘therefore’ fine, because it has been standing for so long.** A building can stand for years without ever having carried the load you now have to design for.
- **Using the old standard as the assessment.** The assessment is NEN 8700 with the Eurocodes. The old standard only helps you to understand the building.
- **Not writing down where it comes from.** ‘Standard: TGB 1990’ without saying that you derived it from the year of construction gives the impression that you saw it in a calculation.

## What is not certain

We checked the years and names on this page in more than one source. A few points we could not confirm. They are listed here, so you know where to search further yourself.

- **Masonry before 1991.** We found no national design standard for masonry before NEN 6790. We do not know whether there was a guideline or standard that we did not find.
- **Steel and timber before 1949.** We could not establish whether a national standard for steel or timber existed before N 1055.
- **Residential floor load in N 1055 and NEN 3850.** We could not obtain the values for residential floors in these standards from a reliable source.
- **Wind on low-rise houses.** Old calculations of low-rise houses sometimes lack a separate wind calculation. We could not verify whether the standard of the time allowed this.
- **Standard numbers of the VB 1974 parts.** One source gives NEN 3861 up to and including 3867 for the separate parts, another gives only NEN 3880 for the 1984 bundle. We could not check this numbering in the standards ourselves.
- **Year of NEN 3851.** Most sources give December 1973, one catalogue gives an edition from 1977. This may be a reprint.
- **Concrete cover in the GBV 1912 and 1918.** The sources give different numbers. That is why we give no dimensions here.

## Sources

- **Concrete regulations (GBV 1912 up to and including Eurocode 2, safety factors 1.8 and 1.7, VBC, introduction on 1 April 2012):** Cement, ‘Van GBV naar Eurocode’ (cementonline.nl/artikelen/100-jaar-betonvoorschriften); Cement, ‘De Nederlandse betonvoorschriften sinds 1912’ (cementonline.nl); Betoniek 15/30, ‘100 jaar regelgeving’ (betoniek.nl).
- **Consequences for old concrete structures (shear, design class 1950–1974, NEN 8700):** Cement, ‘Constructies vaak sterker dan aanvankelijk gedacht’ (cementonline.nl/artikelen/beoordelingskader-bestaande-constructies).
- **N 1055 (TGB 1949 and 1955):** NEN catalogue N 1055:1955 (published 1 June 1955, replaces N 1055:1949, withdrawn 1 December 1972); library catalogue TGB 1955.
- **TGB 1972 (NEN 3850, 3851, 3852):** NEN catalogue NEN 3850:1972, NEN 3851:1973, NEN 3852:1973; Rijksdienst voor het Cultureel Erfgoed (Cultural Heritage Agency of the Netherlands), library catalogue TGB 1972 Staal and Hout (partly replace N 1055); Wageningen University, publication on a steel truss to NEN 3850 (Dec. 1972) and NEN 3851 (Dec. 1973).
- **TGB 1990 and its replacement by the Eurocodes:** NEN catalogue NEN 6700:1991, NEN 6770:1991, NEN 6790:1991; Stapelbouw, ‘Een tweede druk voor de TGB Steen’ (first edition December 1991); NPR 6791:1991 in the NEN catalogue; Wikipedia, ‘Lijst van NEN-normen’ (withdrawal dates); joostdevree.nl, overview of the Eurocodes and the TGB standards they replace.
- **Loads (office floor 2.0 and 2.5 kN/m², residential floor 1.75 kN/m²):** TNO-IBBC, report B-89-227, ‘Achtergronden van de belastingen volgens concept NEN 6702’, June 1989.
- **Snow load in older standards:** VROM-Inspectie, report on structural damage caused by snowfall (parliamentary paper 30300 XI no. 129, appendix).
- **Bouwbesluit 1992:** Staten-Generaal Digitaal, documents on the revised Woningwet and the Bouwbesluit (entry into force 1 October 1992, Stb. 1992, 292).
- **Bouwbesluit 2012, no transition period, equivalence:** Cement, ‘Van GBV naar Eurocode’; NEN, ‘Praktijkgids Bouwbesluit – Constructieve veiligheid’ (via betoniek.nl); municipal explanation via the Vereniging BWT.
- **Bbl since 1 January 2024:** Ministerie van VRO (Ministry of Housing and Spatial Planning), brochure ‘Het Besluit bouwwerken leefomgeving (Bbl) – Verbouw en gebruiksfunctiewijziging’ (2025).

This page is an aid to understanding an existing building. It does not replace the standards themselves. For numbers, always consult the standard of the time or the archive calculation.
