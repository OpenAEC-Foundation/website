# Vertical load transfer

Source: https://open-aec.com/en/wiki/verticale-belastingafdracht/ (updated 2026-12-21)

## What is vertical load transfer?

Everything in a building weighs something: the floors, the walls, the roof, the people and the furniture, the snow on the roof. That weight has to go somewhere. **Vertical load transfer** is the path the weight takes, from the point where it acts down into the ground.

You distinguish two kinds of load:

- **Permanent load** (g): the self-weight of the structure, plus everything that is always there, such as screeds, ceilings, building services, roofing and light partition walls.
- **Variable load** (q): what comes and goes, such as people and furnishings, snow, rainwater on the roof and maintenance.

Keep these two separate throughout your calculation. They get different load factors, and the foundation is often assessed for a different combination than a floor.

The basic rule is simple: **follow the load**. Each element passes its load on to the element it rests on. If you can follow that chain without a break down into the ground, the vertical load transfer is correct. If there is a gap somewhere, you have found a problem.

## The path from roof to ground

1. **Roof and floors** carry the load on their surface. They span between their supports.
2. **Beams and lintels** support floors where there is no wall, and bridge openings.
3. **Walls and columns** carry the load vertically down, storey by storey. The force is largest at the bottom.
4. **The foundation** distributes the force: a strip or raft spreads it over the ground, a ground beam carries it to the piles.
5. **The ground** finally takes it, directly under a shallow foundation or through the piles into a bearing layer.

Note that the middle wall gets the most load. It carries the floors on both sides. The outer walls carry on one side only. You can read that directly too when you follow the load.

## One-way and two-way spanning floors

How a floor passes on its load depends on how it is supported and on the floor type.

### One-way spanning

A one-way spanning floor spans in one direction, from support to support. Hollow-core slabs, timber joist floors, composite steel-deck floors and most system floors work like this. They are made to span in one direction, even if there is a wall on all four sides.

You calculate what a wall gets with the **tributary width**: half the span on one side plus half on the other side. A middle wall with a 5.4 m floor on each side has a tributary width of 2.7 + 2.7 = 5.4 m. If the floor runs over the middle wall as one continuous whole, that middle wall gets more, about 1.25 times as much for two equal spans. Hollow-core slabs usually rest on the wall as separate spans and then behave as two separate spans.

The walls parallel to the span get almost nothing from the floor. They only carry their own weight and whatever stands on them. These are often exactly the facades with many openings, and the end walls you need for [stability](https://open-aec.com/en/wiki/stabiliteit/). Little vertical load is actually a disadvantage for a stability wall: there is less weight to resist tensile forces.

### Two-way spanning

A cast-in-situ concrete floor supported on four sides spans in two directions. The short direction is stiffer and gets the most. If the long side is more than about twice the short side, in practice it behaves as one-way spanning in the short direction.

For the load transfer to the walls, use the distribution from the figure: triangles to the short sides, trapezoids to the long sides. A concrete floor on individual columns, without beams, is a special case: the floor bears on the columns and the punching shear check is added there.

## A load take-down per storey

To find the load on the foundation, you make a **load take-down**. You start at the top and add up going down. On each storey, the self-weight of the wall and the load of the floor resting on it are added.

An example: a load-bearing middle wall of calcium silicate in a three-storey house. On each side there is a 5.4 m floor, supported as separate spans. The values are assumed for this example; in a real project you take them from the loads chapter of your report.

- Floor: g = 4.0 kN/m², q = 1.75 kN/m². Roof: g = 4.5 kN/m², q = 1.0 kN/m² (assumed).
- Tributary width: 5.4 m.
- Wall: 150 mm calcium silicate, 2.7 m high per storey, about 7.7 kN/m per storey.

| level | what is added | g added | q added | Σ g | Σ q |
| --- | --- | --- | --- | --- | --- |
| roof | roof, 4.5 × 5.4 and 1.0 × 5.4 | 24.3 | 5.4 | 24.3 | 5.4 |
| 2nd floor | wall | 7.7 | – | 32.0 | 5.4 |
|  | floor, 4.0 × 5.4 and 1.75 × 5.4 | 21.6 | 9.45 | 53.6 | 14.85 |
| 1st floor | wall | 7.7 | – | 61.3 | 14.85 |
|  | floor | 21.6 | 9.45 | 82.9 | 24.3 |
| ground floor | wall | 7.7 | – | 90.6 | 24.3 |
| on the ground beam, characteristic (kN/m) |  |  |  | 90.6 | 24.3 |

You then combine g and q with the load factors from the design basis of your report. With the totals per metre of wall you verify the wall at the bottom and calculate the ground beam and the piles. The ground floor slab usually bears directly on the ground beams and is added there.

#### Tips for a correct load take-down

- Keep g and q separate until the last step.
- Give each wall, column and beam a code that is also on the drawing, so that the reader can follow the path.
- Write next to every number where it comes from: area times load, or the reaction from a calculation elsewhere in the report.
- For variable load over several storeys, the Eurocode allows a reduction under certain conditions. Only use it if you know when it is allowed, and state it.
- Do a check: the sum of all reactions on the foundation must equal the total weight of the building plus the total variable load.

## Examples by building system

### Hollow-core slab floor on masonry or calcium silicate

Hollow-core slabs span one way. They rest on the load-bearing walls, usually the party walls, with a bearing length as specified by the supplier. The walls carry the load to the ground beam. Pay attention to the **bearing**: the pressure directly under the slab is high, and a wall with an opening or a narrow pier just under the bearing deserves its own check. The floor supplier provides the calculation of the slabs themselves; you provide the load and check the bearings and the walls.

### Solid timber (CLT)

CLT floors can span in one or in two directions, depending on the layup of the layers and the support. They are usually designed as one-way spanning, on CLT walls or on timber or steel beams. In timber, **compression perpendicular to the grain** needs attention: where a wall stands on a floor, the timber of the floor is compressed. In multi-storey buildings this adds up, and the timber also shrinks and creeps over time. The self-weight is low, so the variable load and vibrations weigh relatively heavily.

### Cast-in-situ concrete

A cast floor is continuous over the supports and can span in two directions. That gives a more favourable distribution, but you do have to calculate it that way: with the distribution over the edges and the larger reaction on interior supports. Concrete walls and columns take large loads, and a floor on columns needs a punching shear check around the column.

### Timber joist floor

Timber floor joists are usually spaced 400 to 600 mm apart and span one way. They rest on walls, in joist hangers or on a steel or timber beam. For each joist the tributary width is the centre-to-centre spacing. At a trimmed opening, for example for a stair, a trimmer joist supports the interrupted joists and passes its load to the joists beside it. Those are therefore more heavily loaded.

### Steel beams on columns

In a steel frame, the floors bear on **secondary beams**, which bear on **main beams**, which bear on **columns**. Each step passes the reactions on as a point load to the next element. Follow the reactions carefully: a column in the middle of the grid gets four times as much floor as a corner column. At the bottom, the column stands on a base plate on a pile cap, which carries the point load to the piles.

## Transfer structures and point loads

Ideally, walls and columns stand directly above each other. Then the load goes straight down. In practice that does not always happen: on the ground floor people want an open space, or an upper wall stands just beside the wall below. Then you need a **transfer structure**.

A transfer structure is always a heavy and important element. Sometimes the load of several storeys rests on it. Pay attention to three things:

- **Strength**: the beam gets a large moment and a large shear force. The columns below it get a considerable point load added.
- **Deflection**: if the transfer beam deflects, everything above it deflects with it. Walls and facades above can crack. Set strict deflection limits.
- **Consequences of failure**: if the transfer beam fails, more is lost than just that beam. Think of robustness.

Even without a transfer beam you have **point loads** everywhere: a steel beam resting on a masonry wall, a column on a floor, a lintel above a window frame. Directly under such a bearing the pressure is high. Check the bearing pressure and, if needed, use a bearing plate or a concrete padstone to spread the load. A lintel above an opening passes its load to the piers beside the opening; those piers therefore get more than the rest of the wall.

## Into the ground

The last step is the foundation. In large parts of the Netherlands the upper soil is soft and a building stands on **piles**. The walls then stand on **ground beams** that carry the line load of the wall to the piles. Each pile gets the load of a length of beam; under heavily loaded places, such as the ends of a transfer beam, the piles are closer together.

Where the ground is strong enough, a **shallow foundation** is possible: a strip or raft directly on the ground. The foundation then spreads the load over a larger area of ground, so that the ground can carry it.

The foundation or geotechnical consultant needs the loads per pile or per running metre from you. Give them clearly: characteristic, with g and q separate, and say which combinations apply. That way the consultant can check the bearing capacity and the settlements.

## How do you describe it in the report?

In the chapter on the structure, describe the vertical load transfer in plain language. The reader must be able to picture the building. Mention:

- the **floor type** per storey and the span direction;
- which **walls, beams and columns are load-bearing**;
- special points such as **transfer structures**, trimmed openings and heavy point loads;
- the **foundation type** and who designs the foundation.

#### Example text

The upper floors and the roof consist of 200 mm hollow-core slabs, spanning from party wall to party wall. These calcium silicate walls carry the load to the ground beams. The facades parallel to the span carry only their own weight. Above the glazed screen in the rear facade there is a steel lintel (L1) that passes its load to the piers beside the screen. The ground beams rest on precast concrete piles. The pile loads are given in appendix B.

In the calculations in the report, the load take-down follows the same path as the description: from top to bottom, with a reference to the drawing for each element. The **drawing** shows the span arrows of the floors, the codes of the beams and columns and the load-bearing walls. See also the course [Structural drawings](https://open-aec.com/en/academy/constructietekeningen/).

## Common mistakes

- **A gap in the path.** A beam that rests on nothing, a column standing on a floor that cannot carry it, or a wall that is missing on the ground floor.
- **The wrong span direction.** The load of a hollow-core slab floor assigned to the facade that runs parallel to it.
- **Underestimating the middle wall.** Forgetting that a middle wall gets load from two sides, or that a continuous floor passes more load to it.
- **Forgetting the self-weight of walls**, especially with heavy materials and tall buildings.
- **Point loads not followed through.** The reaction of a beam lands as a point load on the wall below, but that wall is only verified for the uniform load.
- **Underestimating the deflection of transfer structures**, with cracks in the walls above as a result.
- **Not checking the existing path in a renovation.** A new load on an old floor or wall also has to go through the existing structure to the existing foundation. That has to be able to carry it.
