# Variable loads

Source: https://open-aec.com/en/wiki/veranderlijke-belastingen/ (updated 2026-12-21)

## What are variable loads?

A load is **variable** if it comes and goes over time, or becomes larger and smaller. The opposite is a **permanent** load: the self-weight of floors, walls and roofs. That is always there and hardly changes.

Variable loads come in kinds. Snow, wind and rainwater each have their own part of the Eurocode and their own wiki page. This page is about the **load from use**, called the *imposed load* in the standard. That is everything that comes onto a floor or roof from the use of a space:

- people walking, sitting or gathering there;
- furniture, appliances, books and stock;
- light internal walls that can be moved later;
- on a roof: a maintenance worker with tools who maintains the roof.

The standard for this is **NEN-EN 1991-1-1**, with the **Dutch national annex**. For many numbers, the Eurocode leaves a choice open. The national annex fixes that choice for the Netherlands. So always calculate with the values from the national annex, not with the recommended values from the European text. Through the Besluit bouwwerken leefomgeving (Bbl), the Dutch building regulations, these standards are mandatory in the Netherlands.

## Why it matters

For floors, the load from use is often the largest variable load. If you choose a value that is too low, a floor may deflect too much, start to vibrate or, in the worst case, collapse. If you choose a value that is too high, everything becomes heavier and more expensive than necessary.

Moreover, a lot depends on it. The category also gives the **ψ factors** with which you combine the load with other loads, calculate the long-term deflection and determine the load in a fire. One choice in chapter 5 of your report therefore carries through into all calculations after it.

## Categories of use

The standard divides spaces by their use. Each category has a letter. You choose the category by the **function of the space**, not by the function of the whole building. An office building can have an archive, a residential building a bicycle store.

| Category | Use | Examples |
| --- | --- | --- |
| **A** | Residential and domestic use | House, apartment, rooms in a hotel or care building |
| **B** | Office | Office space, consulting room |
| **C** | Assembly | Classroom, restaurant, church, sports hall, theatre. Subdivided into C1 to C5, from tables and chairs to large crowds. |
| **D** | Shopping | Shop and department store (D1 and D2) |
| **E** | Storage and industry | Warehouse, archive, library, workshop |
| **F and G** | Traffic and parking | Car park for light vehicles (F), heavier vehicles (G) |
| **H** | Roofs, not accessible | Roofs you only go onto for maintenance and repair |
| **I** | Roofs, accessible | Roof terrace or roof garden: you use the category of the use (A to G) |
| **K** | Roofs for special use | Helicopter landing pad |

The values per category are in the tables of chapter 6 of NEN-EN 1991-1-1 and the corresponding tables in the national annex. They increase from residential, via office, to assembly, shopping and storage. An office floor, for example, gets q_k = 2.5 kN/m², against 1.75 kN/m² for a residential floor. Always look up the value for your own project in the national annex.

#### In doubt between two categories?

If a space is used in more than one way, you use the category that gives the largest load. That is also what the standard intends. An office with a meeting room for many people treats that room as an assembly space. An attic that could later become a bedroom is calculated as a residential floor, not as a lightly loaded storage attic.

## Two numbers: q_k and Q_k

Each category has two values. The subscript k stands for **characteristic**: the value before you apply a safety factor to it.

- **q_k** in kN/m² is a **uniformly distributed load**. You use it for the behaviour of the whole: the moment in a beam, the force on a column, the deflection.
- **Q_k** in kN is a **concentrated load** on a small square area. You use it for local effects: can a thin board, a stair tread or one joist carry a heavy cupboard or a piano? Q_k acts **alone**, so not at the same time as q_k.

So you check two cases and take the less favourable one. For a joisted floor with thin boarding, Q_k often governs the boarding. For the joists themselves q_k usually governs, but not always.

## Dwellings: floors, stairs and balconies

For most starting structural engineers, category A is where it begins. The national annex gives three situations for dwellings:

| Category A | q_k [kN/m²] | Q_k [kN] |
| --- | --- | --- |
| Floors | 1.75 | 3.0 |
| Stairs | 2.0 | 3.0 |
| Balconies | 2.5 | 3.0 |

Stairs and balconies get more than an ordinary floor. On a stair, people walk close together and carry heavy things, for example during a move. On a balcony, people sometimes stand close together, plus planters and furniture. Moreover, a balcony is often cantilevered: if it fails, there is no second path for the forces.

Watch out for **communal areas**. An access gallery, stairwell or corridor in an apartment building is an access route. For these, the national annex gives higher values than for the floor inside a dwelling. So do not treat an access gallery as a residential floor.

On a balcony or access gallery there is also a **horizontal load** on the balustrade, because people lean against it. It is in a separate clause on barriers and partition walls (section 6.4 of the standard). Do not forget it for the fixing of a railing.

## Light partition walls

Light internal walls, such as metal stud or gypsum block walls, can be moved later. So at the design stage you do not know where they will go. The standard solves this with an **allowance on the load from use**: a uniformly distributed load that you add to q_k. How large that allowance is depends on the weight of the wall per metre of wall length (NEN-EN 1991-1-1, 6.3.1.2(8)):

| Self-weight of wall | Allowance q_k [kN/m²] |
| --- | --- |
| up to and including 1.0 kN/m of wall length | 0.5 |
| more than 1.0 up to and including 2.0 kN/m | 0.8 |
| more than 2.0 up to and including 3.0 kN/m | 1.2 |

Work out the weight per metre of wall: weight per m² of wall times the height. A metal stud wall with two layers of plasterboard on each side weighs about 0.5 kN/m². At a height of 2.6 m that is 1.3 kN/m. That falls in the middle class: 0.8 kN/m². This is why calculation reports for dwellings often show **1.75 + 0.8 = 2.55 kN/m²**.

Two conditions:

- The floor must be able to **distribute the load laterally**. A concrete floor or a joisted floor with stiff boarding can do that. A loose plank on two joists cannot.
- Heavier walls, such as calcium silicate or masonry, are not covered. You calculate those as a permanent load in their actual position. See [permanent loads](https://open-aec.com/en/wiki/blijvende-belastingen/).

On a roof that carries no internal walls, this allowance does not apply.

## Roofs: category H

A roof you only go onto for maintenance and repair falls in category H. The load represents a maintenance worker with their tools and materials. The national annex links the value to the **roof pitch** α:

- pitch less than 15°: q_k = 1.0 kN/m²;
- pitch from 15° to 20°: q_k decreases linearly from 1.0 to 0;
- pitch of 20° and more: q_k = 0.

The uniform load acts on an area of up to **10 m²**, in the least favourable place. So it is not a load on the whole roof at once. In addition there is a **point load** Q_k of **1.5 kN** on a square of 0.1 × 0.1 m. It often governs for thin roof panels and the boarding, and it can also govern for a single roof joist.

#### Why 1.0 kN/m² and no snow on top?

A maintenance worker does not go onto the roof when there is a layer of snow or a storm. So you do not have to combine the category H roof load with snow or wind (NEN-EN 1991-1-1, 3.3.2(1)). You calculate the roof load and the snow each as the leading load, and take the less favourable. On a flat roof in the Netherlands, 1.0 kN/m² is usually more than the snow load of 0.56 kN/m², except where snow drifts, such as against a higher facade.

If a roof **is used**, as a roof terrace, roof garden or escape route, it is no longer category H. Then you use the category of the use, for example A for a roof terrace of a dwelling, plus the weight of tiles, soil and planting as a permanent load.

#### Check the point load in your own annex

For the point load on a category H roof, you will find both 1.5 kN and 2.0 kN in calculation reports. Some clients prescribe a higher value themselves, and the example report of the course also uses 2.0 kN. A higher value is always safe. Check the version of the national annex you are working with, and write down which value you use and why.

## The ψ factors: how much is there at the same time?

It is unlikely that all loads reach their maximum at the same time. A full meeting room during a heavy storm with a layer of snow on the roof: that almost never happens. The **ψ factors** (pronounced: psi) say what part of a load you include in a given situation. They are in NEN-EN 1990, annex A1, table A1.1, with the Dutch values in the national annex.

#### ψ_0 · combination value

The part you include when the load **accompanies** another, leading load. For strength (ultimate limit state) and the characteristic deflection.

#### ψ_1 · frequent value

The part that is there **often**. For the load in a fire and for some serviceability checks, such as crack width and vibrations.

#### ψ_2 · quasi-permanent value

The part that is there **almost always**. For long-term effects: creep of concrete and timber, and the long-term deflection.

#### Leading

The load you build the case around is included **in full**. You try each variable load once as the leading load.

Some values from the Dutch annex that you will often need:

| Load | ψ_0 | ψ_1 | ψ_2 |
| --- | --- | --- | --- |
| Category A, residential | 0.4 | 0.5 | 0.3 |
| Category B, office | 0.5 | 0.5 | 0.3 |
| Category E, storage | 1.0 | 0.9 | 0.8 |
| Category H, roofs | 0 | 0 | 0 |
| Snow | 0 | 0.2 | 0 |
| Wind | 0 | 0.2 | 0 |

What does this tell you?

- **Storage** has ψ factors close to 1: a full rack stays full. There you almost always calculate with the full load.
- **Residential** has ψ_2 = 0.3: in the long term, on average only a small part of the 1.75 kN/m² is on the floor. For the creep of a timber joisted floor you therefore include 0.3 × q_k.
- **Category H roofs** have 0 everywhere. The maintenance worker is only there when they are the leading load. They never accompany snow or wind, and they cause no creep.
- The Netherlands sets ψ_0 for **snow and wind** to 0. In the combinations they therefore only appear as the leading load.

This is how you use them in the combinations for strength (ultimate limit state, equations 6.10a and 6.10b with the Dutch factors):

- **6.10a**: the permanent load with the high factor, and *all* variable loads with their ψ_0 part.
- **6.10b**: the permanent load with a lower factor, *one* variable load in full (the leading one), the others with their ψ_0 part.

The load factors themselves depend on the consequence class. In consequence class CC1, in 6.10b they are 1.08 for the permanent load and 1.35 for the variable load. See [consequence class and reliability](https://open-aec.com/en/wiki/gevolgklasse-en-betrouwbaarheid/).

## Reduction for several storeys

A column or wall at the bottom of a block of flats carries the floors of all the storeys above it. The chance that all those floors carry their full load from use at the same time is small. The standard therefore lets you reduce the load from use on columns and walls by a factor **α_n** (NEN-EN 1991-1-1, 6.3.1.2(11)). This applies to categories A to D, for floors of the same category:

α_n = (2 + (n − 2) · ψ_0) / n

Here n is the number of storeys above the element (more than 2) and ψ_0 the combination factor of the category. The idea behind it is simple: **two floors fully loaded, the rest with ψ_0**. That is also how the Dutch annex puts it: if there are more than two floors and the load from use is leading, you take the two floors with the largest effect in full and the others with ψ_0.

Three rules to remember:

- With **two storeys or fewer** there is no reduction. For a single-family house with a first floor and an attic, α_n therefore gains nothing.
- Do **not** use α_n **at the same time** as ψ_0 on the same load from use. If the load from use is an accompanying load, you choose one of the two (NEN-EN 1991-1-1, 3.3.2(2)).
- The reduction is for columns and walls. For the floor itself and the beam directly under it, you use the full q_k.

The standard also has a reduction for a large loaded area, α_A, for beams that carry a large floor bay (6.3.1.2(10)). The national annex may give its own method for this. Check in your annex whether and how you may apply it before you use it. In housing you usually do not: the gain is small.

## Step by step

1. **Make a list of all floors and roofs** in your project, including those of the existing building you connect to.
2. **Determine the use of each space** from the architect's drawings: living room, bathroom, storeroom, access gallery, flat roof, roof terrace. If in doubt, ask.
3. **Choose the category**, and for a roof the pitch. If there is more than one use, take the heaviest.
4. **Look up q_k and Q_k** in the national annex to NEN-EN 1991-1-1.
5. **Add the allowance for light partition walls** if the floor can carry movable internal walls.
6. **Look up ψ_0, ψ_1 and ψ_2** in the national annex to NEN-EN 1990.
7. **Consider whether α_n makes sense** for columns and walls below more than two storeys.
8. **Record it** in chapter 5 of the report, with the source. After that, use only these values in the calculations.

## Worked example: the extension

The example project from the course: a single-storey extension at the back of a terraced house from 1994. The extension is 3.0 m deep and 5.4 m wide. The roof is flat, with timber joists `71x221 hoh 610` (71 × 221 mm at 610 mm centres) in C24 and a span of 3.0 m.

### The roof of the extension

- Use: flat roof, for maintenance only. Pitch less than 15°. **Category H.**
- q_k = 1.0 kN/m², Q_k = 1.5 kN on 0.1 × 0.1 m.
- ψ_0 = ψ_1 = ψ_2 = 0.
- No allowance for partition walls: the roof carries no internal walls.

Per joist, with a centre-to-centre spacing of 0.61 m:

- Uniform: q = 1.0 × 0.61 = **0.61 kN/m**.
- Permanent, from the roof build-up: 0.45 kN/m² in the example report (see [permanent loads](https://open-aec.com/en/wiki/blijvende-belastingen/#voorbeeld)): g = 0.45 × 0.61 = **0.27 kN/m**.

Design values in consequence class CC1:

| Case | Calculation | Result |
| --- | --- | --- |
| 6.10a | 1.22 × 0.27 + 1.35 × 0 × 0.61 | 0.33 kN/m |
| 6.10b, q_k leading | 1.08 × 0.27 + 1.35 × 0.61 | 1.12 kN/m |
| Moment from q | 1.12 × 3.0² / 8 | 1.26 kNm |
| Moment from Q_k at midspan | 1.08 × 0.27 × 3.0² / 8 + 1.35 × 1.5 × 3.0 / 4 | 1.85 kNm |

Look at the last row. If you assume that one joist takes the whole point load, Q_k gives a larger moment here than q_k. In reality the roof boarding spreads the load over more joists, but you then have to justify that. That is why you always check both. The check of the joist (lesson 7 of the course) shows that the joisted roof passes comfortably.

For the long-term deflection the roof load does not count, because ψ_2 = 0. Only the self-weight creeps.

Watch the joist ends against the house: there the [snow drift](https://open-aec.com/en/wiki/sneeuwbelasting/) gives 1.61 kN/m², more than q_k. In the example report the point load governs the strength (UC 0.25) and the snow drift governs the deflection (UC 0.18).

### The floor of the existing house

The upper floor of the house is a hollow-core slab floor. If you want to include that floor, for example because you change a wall that supports it, it is category A: q_k = 1.75 + 0.8 = **2.55 kN/m²** with light partition walls, Q_k = 3.0 kN, and ψ_0 = 0.4, ψ_1 = 0.5, ψ_2 = 0.3.

For the new steel beam in the rear facade, that floor is not needed. The hollow-core slabs span from party wall to party wall, parallel to the facade. So they do not bear on the beam. You get that from the archive drawing; see [vertical load path](https://open-aec.com/en/wiki/verticale-belastingafdracht/).

### Reduction over storeys

The house has two floors above the ground floor: the first floor and the attic floor. Two or fewer, so α_n = 1.0. Here the reduction gains nothing.

## What do you write in the report?

In chapter 5 of the report you list the variable loads once, with their source. For each floor and roof you state the category, q_k, Q_k, any allowance and the ψ factors. The calculations in chapter 6 refer to it.

#### Example text

5.4 Other variable loads The imposed loads have been determined in accordance with NEN-EN 1991-1-1 with the Dutch national annex. The ψ factors follow from NEN-EN 1990, table A1.1, with the national annex. Extension roof: category H, not accessible, pitch less than 15°. q_k = 1.0 kN/m² on an area of up to 10 m²; Q_k = 1.5 kN on 0.1 × 0.1 m, not simultaneous with q_k. The roof load is not combined with snow or wind. Upper floor of existing house: category A, floors. q_k = 1.75 kN/m² plus 0.8 kN/m² for movable partition walls, total 2.55 kN/m²; Q_k = 3.0 kN.

| Element | Category | q_k [kN/m²] | Q_k [kN] | ψ_0 | ψ_1 | ψ_2 |
| --- | --- | --- | --- | --- | --- | --- |
| Extension roof | H, < 15° | 1.0 | 1.5 | 0 | 0 | 0 |
| Upper floor of house | A, floor + partition walls | 1.75 + 0.8 | 3.0 | 0.4 | 0.5 | 0.3 |

If you deliberately depart from the table, for example because the client wants a higher load for an archive cabinet or a heavy wall of books, write that down with the reason. A value without a source is a question mark for a reviewer.

## Common mistakes

- **Using the European value instead of the Dutch one.** The European text often gives a range or a recommended value. In the Netherlands the national annex applies, including for the ψ factors.
- **Taking the category of the building instead of that of the space.** An access gallery, archive or plant room in a residential building is not a residential floor.
- **Forgetting Q_k.** Thin boarding, a stair tread or a single joist can fail under the point load while easily carrying the distributed load.
- **Adding q_k and Q_k together.** They are two separate cases.
- **Forgetting the allowance for partition walls**, or applying it to heavy masonry walls. You calculate those as a permanent load in their position.
- **Adding roof load and snow together.** For category H you do not have to. Calculate each as the leading load.
- **Treating a roof terrace as category H.** A roof that people go onto gets the load of its use.
- **Applying α_n and ψ_0 at the same time**, or using α_n for two storeys or fewer.
- **The load cannot be traced in the report.** A number that turns up in chapter 6 without a source in chapter 5 costs the reviewer time and you a question.

## Sources and further reading

- NEN-EN 1991-1-1, Eurocode 1, actions on structures, part 1-1: densities, self-weight and imposed loads for buildings. Chapter 6 and clauses 3.3.2, 6.3.1.2(8), (10) and (11).
- The Dutch national annex to NEN-EN 1991-1-1: the values of q_k and Q_k per category, the roof load and the rule for several storeys.
- NEN-EN 1990, Eurocode 0, basis of structural design, annex A1 with the national annex: the ψ factors (table A1.1) and the load combinations.
- Besluit bouwwerken leefomgeving (Bbl): the legal basis for the use of the Eurocodes in the Netherlands.
- [Permanent loads](https://open-aec.com/en/wiki/blijvende-belastingen/): the self-weight of roofs, floors and walls per build-up.
- [Consequence class and reliability](https://open-aec.com/en/wiki/gevolgklasse-en-betrouwbaarheid/): where the load factors 1.08 and 1.35 come from.
- [Course Making a structural calculation report](https://open-aec.com/en/academy/rekenrapport/), lessons 6 and 7.

This page explains; it does not replace the standard. Check the values in the version of the standard and the national annex that applies to your project.
