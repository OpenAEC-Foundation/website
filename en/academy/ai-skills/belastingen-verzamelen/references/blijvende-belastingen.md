# Permanent loads

Source: https://open-aec.com/en/wiki/blijvende-belastingen/ (updated 2026-12-21)

## What are permanent loads?

A **permanent load** is always there and hardly changes. In the Eurocode it is called a *permanent action*, with the symbol **G**. The most important part is the **self-weight**: the weight of everything that is fixed in the building.

- the load-bearing structure: floors, beams, columns, walls, foundation;
- the finishes: screed, tiles, roof covering, insulation, ceilings;
- fixed non-load-bearing parts: facades, heavy internal masonry walls, balustrades;
- fixed services: pipes, ducts and equipment, without their contents;
- ballast on a roof, such as gravel or tiles, and soil on a roof (NEN-EN 1991-1-1, 2.1).

Light internal walls that can be moved later do **not** belong here. You calculate those as an allowance on the load from use. See [light partition walls](https://open-aec.com/en/wiki/veranderlijke-belastingen/#scheidingswanden).

## Why it matters

In masonry and concrete buildings the self-weight is often the largest part of the load. A hollow-core slab floor with screed easily weighs 4.5 kN/m², while the load from use in a dwelling is 1.75 kN/m². An error in the self-weight therefore has a big effect, all the way down to the foundation.

In light buildings of timber or steel it is the other way round. There the self-weight is small and holds the structure in place against wind that sucks the roof upwards. If you estimate the weight **too high** there, your calculation is unsafe. So you should not estimate the self-weight generously, but **correctly**.

That is why you record the **build-ups** at the start of the calculation: what is in the roof, the floors and the walls, layer by layer. At a general level, for the elements that occur often in the building. All calculations after that use those build-ups.

## The method: thickness times unit weight

Each layer in a build-up is a slab with a thickness. The weight per square metre is:

weight [kN/m²] = thickness [m] × unit weight [kN/m³]

Add up all the layers and you have the weight of the build-up in kN/m². Two things to watch:

- **Use the thickness in metres.** 70 mm of screed is 0.07 m. Enter 70 and you have a floor of 1400 kN/m².
- **Joists and studs are not a full layer.** A joisted floor consists of joists with air between them. Work out the timber per m²: width × depth divided by the centre-to-centre spacing, times the unit weight.

joisted floor [kN/m²] = b × h / spacing × unit weight 71x221 at 610 centres in C24: 0.071 × 0.221 / 0.61 × 4.2 = 0.11 kN/m²

For layers you do not specify by thickness, such as roof tiles or a prefabricated floor, take the weight per m² directly from the manufacturer's data.

#### A feel for the numbers

1 kN is about the weight of 100 kg. A unit weight of 20 kN/m³ therefore means about 2000 kg per cubic metre. Water weighs 1000 kg per m³, about 10 kN/m³. Concrete is about two and a half times heavier than water, timber about half as heavy as water. If you get a number that does not fit with that, check it.

## Commonly used unit weights

Annex A of NEN-EN 1991-1-1 gives tables with **nominal** unit weights of building materials. That annex is informative: you may use it, but manufacturer's data or measurements take precedence. For masonry units and calcium silicate the annex itself gives no number; it refers to the product standards. There you use manufacturer's data or common values.

| Material | kN/m³ | Explanation |
| --- | --- | --- |
| Concrete, unreinforced | 24 | Annex A: normal-weight concrete. |
| Reinforced concrete | 25 | Annex A: 1 kN/m³ added for a normal amount of reinforcement. |
| Sand-cement (screed, mortar) | 20 | Annex A gives 19 to 23 for cement mortar. In practice often 20 for a screed. |
| Clay brick masonry | 19–20 | No value in annex A. Depends on the brick and the joint; 20 is common and generous. |
| Calcium silicate | 18–20 | No value in annex A. Calcium silicate comes in different density classes; check the product sheet. |
| Softwood C24 | 4.2 | Annex A. Many engineers use 5.0 to account for moisture and fasteners. |
| Softwood plywood | 5.0 | Annex A. |
| OSB | 7.0 | Annex A. |
| Gypsum board | approx. 9 | Not in annex A. Plasterboard is lighter, gypsum fibreboard heavier; check the product sheet. |
| Steel | 77–78.5 | Annex A. For sections, use the weight per metre from the section table. |
| Glass | 25 | Annex A. |

Insulation materials are light. Mineral wool and EPS weigh so little per m² that a small fixed value, for example 0.05 kN/m², is more than enough. Heavy insulation such as cellular glass or high-density stone wool you calculate from the product sheet.

## Where the values come from

1. **The drawings.** The standard says you calculate with the nominal dimensions of the drawing (NEN-EN 1991-1-1, 5.2.1). Take the build-ups from the architect's drawings and details: which roof covering, how thick the screed, which ceiling.
2. **Manufacturer's data.** For prefabricated products such as hollow-core slabs, roof elements, facade panels and ceilings, you may use the manufacturer's data (5.2.2). A 200 mm hollow-core slab floor, for example, weighs about 3.1 kN/m² according to one manufacturer's product sheet, including the grouting of the joints.
3. **Annex A of the standard**, for common materials such as concrete, timber and steel.
4. **Common values** from earlier projects of your office. Fine as a starting point, but check them for every project. A template that always takes 0.15 kN/m² for roof covering and insulation is not right for a green roof or a roof with gravel.

### Ceilings and services

A plasterboard ceiling or suspended ceiling is part of the build-up. In dwellings the services are usually light: a few pipes and an extract duct. Many engineers do not include a separate item for them, or add a small allowance. In offices, schools and care buildings, heavy air ducts, cable trays and sometimes equipment hang from the floor. Ask the building services engineer for a statement and record it as a permanent load. Heavy equipment on a roof, such as a heat pump or air handling unit, you calculate separately, in its position.

## Worked build-ups

Below are a number of common build-ups in housing. The numbers are examples. For your own project, take the layers from the drawing and the weights of the products that will actually be used.

### Flat roof with timber joists

| Layer | d [m] | γ [kN/m³] | g_k [kN/m²] |
| --- | --- | --- | --- |
| Roof covering (bitumen) and insulation |  |  | 0.15 |
| Plywood roof boarding | 0.018 | 5.0 | 0.09 |
| Joists 71x221 at 610 centres, C24 |  | 4.2 | 0.11 |
| Plasterboard ceiling | 0.0125 | 9.0 | 0.11 |
| Total |  |  | 0.46 |

If gravel goes on the roof, add it: 50 mm of gravel easily weighs 0.8 to 0.9 kN/m², almost twice the whole roof. A green roof depends on the system and whether it retains water; ask for the weight in saturated condition.

### Hollow-core slab floor 200 mm with screed

| Layer | d [m] | γ [kN/m³] | g_k [kN/m²] |
| --- | --- | --- | --- |
| Sand-cement screed | 0.070 | 20 | 1.40 |
| Hollow-core slab 200 mm, including joint grouting (product sheet) |  |  | 3.08 |
| Ceiling: spray finish |  |  | – |
| Total |  |  | 4.48 |

The screed is almost a third of the total. A screed that becomes 20 mm thicker to hide pipes adds 0.4 kN/m². Ask about the thickness, because it often changes during the design.

### Timber upper floor

| Layer | d [m] | γ [kN/m³] | g_k [kN/m²] |
| --- | --- | --- | --- |
| Dry screed of gypsum fibreboards (product sheet) |  |  | 0.30 |
| Plywood floor boarding | 0.018 | 5.0 | 0.09 |
| Joists 71x196 at 610 centres, C24 |  | 4.2 | 0.10 |
| Plasterboard ceiling | 0.0125 | 9.0 | 0.11 |
| Total |  |  | 0.60 |

### Cavity wall with calcium silicate inner leaf

| Layer | d [m] | γ [kN/m³] | g_k [kN/m²] |
| --- | --- | --- | --- |
| Outer leaf, masonry | 0.100 | 20 | 2.00 |
| Insulation and wall ties |  |  | 0.05 |
| Inner leaf, calcium silicate | 0.100 | 18 | 1.80 |
| Total per m² of wall |  |  | 3.85 |

Note: the outer leaf often does not take part in the vertical load path. It stands on its own strip of the foundation or hangs from a facade support. In that case, split the build-up into an inner and outer leaf, so that you can take each leaf to its own support.

### Timber frame external wall

| Layer | d [m] | γ [kN/m³] | g_k [kN/m²] |
| --- | --- | --- | --- |
| Timber cladding and battens | 0.025 | 5.0 | 0.13 |
| Studs 184 mm, about 9% timber in the plane | 0.184 | 5.0 × 0.09 | 0.08 |
| Insulation |  |  | 0.05 |
| OSB | 0.012 | 7.0 | 0.08 |
| Gypsum board | 0.0125 | 9.0 | 0.11 |
| Total per m² of wall |  |  | 0.45 |

A timber frame wall is almost nine times lighter than a cavity wall. That is good for the foundation, but it also means the self-weight gives little counterweight against wind. See [stability of timber frame construction](https://open-aec.com/en/wiki/stabiliteit/#bouwsystemen).

## Pitched roofs: per m² of roof surface or per m² of plan?

For a pitched roof, you give the weight of the layers per m² of **roof surface**, because that is how they lie: on a slope. Snow and the load from use, on the other hand, are given per m² of **horizontal projection**, the plan. If you want to add them together or put them on a purlin, convert:

g per m² of plan = g per m² of roof surface / cos α

### Tiled roof on insulated roof panels

| Layer, per m² of roof surface | g_k [kN/m²] |
| --- | --- |
| Roof tiles (product sheet; concrete and clay tiles are usually around 0.40 to 0.55) | 0.48 |
| Tile battens and counter battens | 0.04 |
| Insulated roof panels (product sheet) | 0.10 |
| Total per m² of roof surface | 0.62 |
| Per m² of plan at 45°: 0.62 / 0.71 | 0.88 |

The purlins that carry the roof panels you calculate separately as a line load from the section table or the timber dimensions, or you spread them over the roof surface. Write down what you do, so that you do not include them twice or not at all.

## From wall to line load

A wall has a weight per m², but on a beam or foundation it acts as a **line load** in kN/m. Multiply the weight per m² by the height of the wall. If there are windows and doors in it, you may take that into account with a **solidity factor**: the part of the wall that is solid. Frames and glass weigh much less than masonry, but not nothing.

Be careful with the solidity factor for a beam under a facade. The weight of the wall next to a window reaches the beam through the piers, not uniformly. And if the wall above the beam is higher than the beam is long, the masonry spreads the load by arching action. You may sometimes use that, but only if you justify it.

## Uncertain build-ups in existing buildings

In a renovation you often do not know exactly what is in a floor or roof. Archive drawings show what was intended, not always what was built. And over the years, all sorts of things are added.

- **Go and look.** Lift a floor hatch, look in the attic, make a small hole in a ceiling or have a trial opening made. Measure thicknesses and centre-to-centre spacings.
- **Watch for what has been added**: a new roof covering over the old one, tiles in a screed, an extra screed for underfloor heating, a ceiling under an old ceiling. In old houses there is sometimes sand or rubble between the joists as sound insulation.
- **Estimate on the safe side**, meaning the side where the weight is unfavourable. If the weight actually contributes to safety, such as against wind uplift or overturning, estimate low.
- **Write down the uncertainty.** State what you have seen and what you have assumed, and ask the contractor to check it during demolition.

Existing structures are assessed with NEN 8700, the Dutch standard for assessing existing structures. See also [existing buildings](https://open-aec.com/en/wiki/bestaande-bouw/) and [historical standards](https://open-aec.com/en/wiki/historische-normen/).

## Worked example: the extension

The example project from the course: a single-storey extension to a terraced house from 1994. The flat roof has timber joists `71x221 hoh 610` (71 × 221 mm at 610 mm centres) in C24. The existing rear facade is a cavity wall with an outer leaf of masonry and an inner leaf of calcium silicate. A widened opening with a steel beam goes into it.

At a general level you record two build-ups:

1. **Extension roof**: the table under flat roof with timber joists gives 0.46 kN/m².
2. **Existing rear facade**: the cavity wall gives 3.85 kN/m² of wall.

#### Compare with the example report

The example report of the course uses 0.45 kN/m² for the roof. Here you get 0.46. The difference is in the assumptions for the boarding and the timber. If you take the joists at 5.0 kN/m³ and the plywood at 6.0 kN/m³, you get 0.50. All three are defensible. What matters: you write down per layer what you assume, so that the reviewer can follow it. And when in doubt, round up, unless the weight acts favourably.

What do you do with these numbers?

- **Per roof joist**: 0.46 × 0.61 = 0.28 kN/m. See the continuation in [variable loads](https://open-aec.com/en/wiki/veranderlijke-belastingen/#voorbeeld).
- **On the steel beam**: the roof gives half the span of the joists as the loaded width, 1.5 m: 0.46 × 1.5 = 0.7 kN/m. The facade above the opening, 2.8 m high and 80% solid: 3.85 × 2.8 × 0.8 = 8.6 kN/m. Plus the self-weight of the section from the section table, for an HEA 220 about 0.5 kN/m.
- **Note the difference with the example report**: there the HEA 220 carries only the masonry of the outer leaf above the opening (0.10 m × 20 kN/m³ = 2.0 kN/m², 2.6 m high: 5.2 kN/m); the inner leaf has its own lintel. If one beam carries the whole cavity wall, as above, you use 3.85 kN/m² and the load on the beam becomes 8.6 kN/m. Always state in the report which leaves the beam carries.

In this example the roof is small compared with the facade. An error in the roof build-up makes little difference for the beam. An error in the facade does: if you take the inner leaf as 120 mm instead of 100 mm, the load on the beam increases by about 0.8 kN/m. So measure it in the existing building.

## What do you write in the report?

Chapter 5 of the report has a small table for each build-up: layer, thickness, unit weight and weight per m², with a total. Give each build-up a clear name, so that the calculations can refer to it briefly: "dak aanbouw, zie 5.6" (extension roof, see 5.6).

#### Example text

5.6 Permanent loads The self-weights have been determined with the nominal dimensions of the drawings and the unit weights of NEN-EN 1991-1-1, annex A, unless a product sheet is mentioned below. The build-up of the existing rear facade has been checked on site. Light partition walls are included in the variable load (5.4).

| Extension roof | d [m] | γ [kN/m³] | g_k [kN/m²] | Source |
| --- | --- | --- | --- | --- |
| Roof covering and insulation |  |  | 0.15 | Assumption, specification |
| Plywood roof boarding | 0.018 | 5.0 | 0.09 | Annex A |
| Joists 71x221 at 610 centres |  | 4.2 | 0.11 | Annex A, C24 |
| Plasterboard ceiling | 0.0125 | 9.0 | 0.11 | Product sheet |
| Total |  |  | 0.46 |  |

The source column is not mandatory, but it is useful. A reviewer sees at a glance which numbers come from the standard and which are assumptions.

## Common mistakes

- **Mixing up millimetres and metres.** Check every number for its order of magnitude: a residential floor of 50 kN/m² does not exist.
- **Treating a joisted floor as a full layer of timber**, or forgetting the centre-to-centre spacing.
- **Using the weight per m² of roof surface as the weight per m² of plan** for a pitched roof.
- **Copying an old template value** without looking at the actual build-up: gravel, a green roof, a thicker screed, solar panels with ballast.
- **Counting layers twice**, for example a hollow-core slab with the joint grouting added separately while it is already in the product sheet, or purlins in the build-up and also as a separate load.
- **Estimating the self-weight generously where it acts favourably**, such as with wind uplift on a light roof. There, too heavy is unsafe.
- **Treating light partition walls as a permanent load**, or heavy internal masonry walls as an allowance.
- **Taking the outer leaf to the wrong support.** Know what each leaf of a cavity wall stands on.
- **Following the archive drawing blindly in an existing building.** Go and look.

## Sources and further reading

- NEN-EN 1991-1-1, Eurocode 1, actions on structures, part 1-1: densities, self-weight and imposed loads for buildings. Chapter 2 (classification), chapter 5 (self-weight) and annex A (unit weights of building materials), with the Dutch national annex.
- NEN-EN 1990, Eurocode 0, with the national annex: the factors for favourable and unfavourable permanent loads in the combinations.
- NEN 8700: assessment of the structural safety of an existing structure.
- Product sheets from the manufacturers of floors, roof elements, roof tiles, ceilings and screeds.
- [Variable loads](https://open-aec.com/en/wiki/veranderlijke-belastingen/) and [vertical load path](https://open-aec.com/en/wiki/verticale-belastingafdracht/).
- [Course Making a structural calculation report](https://open-aec.com/en/academy/rekenrapport/), lessons 6 and 7.

This page explains; it does not replace the standard or the product data. Check the values for your own project.
