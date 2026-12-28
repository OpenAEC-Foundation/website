# Stability of buildings

Source: https://open-aec.com/en/wiki/stabiliteit/ (updated 2026-12-21)

## What is stability?

A building is not only loaded from above. It is also pushed from the side. Stability means that the building takes these lateral forces and carries them to the foundation, without:

- **falling over** (tipping about a corner of the foundation),
- **sliding** over the foundation or the ground,
- **leaning too much**, so that facades crack, windows jam or people feel it move.

The lateral, horizontal forces come from several sources:

- **Wind.** The largest and best known. Wind pushes against the facade on the windward side and sucks on the other side.
- **Imperfection (out-of-plumbness).** No column or wall is exactly vertical. Because of that small deviation, the vertical load also has a horizontal component. You include it as a small horizontal force per storey. In heavy buildings with little wind this can matter more than you think.
- **Earthquake.** In the Netherlands this only matters in the area with induced earthquakes in and around Groningen. Separate rules apply there.
- **Impact and other accidental loads.** A lorry hitting a column in a car park or hall, or an explosion. These fall under accidental loads and the robustness of the building.

Stability belongs to the building as a whole. You can design every beam and every column correctly and still design a building that falls over. That is why it is a fixed part of the main calculation, and why the lead structural engineer should keep the overview.

## Why columns and beams alone are not enough

Imagine a frame of two columns and a beam. The connections are hinges: they can rotate. In practice that is very common. A timber beam on a column, a steel beam with a simple bolted connection, a hollow-core slab resting on a wall: these are all hinges.

Such a frame carries vertical load perfectly well. But push it from the side and it collapses, like a table with loose legs. It is a **mechanism**: it can move without anything having to bend or break. A stack of such frames on top of each other is also a mechanism.

So the core of stability is: make sure the rectangles in your structure cannot be pulled out of square. There are three ways to do that.

## Three ways to make a building stable

### 1. Shear walls

A shear wall is a flat element that is very stiff in its own plane. Think of a calcium silicate wall laid in mortar or glue, a concrete wall, a wall of cross-laminated timber (CLT) or a timber-frame wall with sheathing. A shear wall cannot be pulled out of square: the whole wall works as one large brace.

Shear walls are stiff and cheap if the wall is there anyway. The drawback: you cannot simply make large openings in them. A facade full of windows is not a good shear wall.

### 2. Bracing

Bracing turns a rectangle into triangles with members. You know it as **wind bracing** or **cross bracing** (two diagonals, often flats or rods that only work in tension) or as a **brace** (one diagonal that works in tension and compression). In a steel hall you see them in the walls and in the roof. In a cross of thin rods, only the diagonal that is pulled works at any time; the other buckles away and does not contribute.

Bracing is light and efficient. It does get in the way, though: it cannot go in a door or window opening, and the bracing must connect to stiff nodes and to the foundation.

### 3. Portal frames

In a portal frame, the corners between column and beam are **moment-resisting**: they cannot rotate. Or the columns are **fixed** in the foundation, like a flagpole in the ground. The portal frame resists the horizontal force by bending.

Portal frames keep the space open, and that is their big advantage. On the other hand, they are more flexible than shear walls and bracing. So they deform more, and you have to check that. Moment-resisting connections are more expensive, and a fixed base needs a foundation that can take that moment.

#### Rule of thumb for the choice

Use shear walls where the walls are there anyway. Use bracing where you want openness but one bay may be closed. Use portal frames where everything has to stay open. In practice you combine them: a steel hall with portal frames in one direction and bracing in the other is very common.

## Floor and roof as a horizontal diaphragm

The stability walls, bracing and portal frames are usually not everywhere. There are a few of them, spread over the building. The wind, however, acts on the whole facade. Something has to carry the force from the facade to those few stability elements. The floors and the roof do that.

A floor that can do this works as a **horizontal diaphragm**. This is called **diaphragm action**. You can think of the floor as a deep beam lying flat: the walls are the supports, the wind is the load. Just like a beam, the floor then gets:

- **shear force**, which has to pass through the floor itself and through the joints between floor units;
- **a bending moment**, which acts as a tensile and compressive force in the edges of the floor. On the tension side you need a **tie beam** (ring anchor): reinforcement or a steel or timber edge that holds the floor together all round;
- **connections to the stability elements**, because the force really has to get from the floor into the wall.

A cast-in-situ concrete floor is a good diaphragm by itself. A floor of separate elements is not. You have to make hollow-core slabs, timber joists with loose boards or a steel roof with thin profiled sheets into a diaphragm on purpose: with grouted joints, tie beams, a structural topping, properly fixed sheathing, or roof bracing.

If the floor is not a diaphragm, every grid line or every bay has to be stable by itself. That is possible, but you then need many more stability elements.

## The path from the wind to the foundation

Follow the wind force step by step. If you can tell this story for every building, you understand its stability.

1. **Facade.** The wind presses on the facade. The facade spans vertically from floor to floor and passes the force to the floors above and below it.
2. **Floor and roof.** The floors work as diaphragms and carry the force horizontally to the stability elements.
3. **Stability elements.** Walls, bracing and portal frames carry the force down from storey to storey. The shear force is largest at the bottom: all storeys above add up. The overturning moment also grows towards the bottom.
4. **Foundation.** Under each stability element there is a horizontal force and a couple: compression on one side, tension on the other. The foundation has to take both. Tension means: the self-weight must be large enough to hold the element in place, or tension piles or anchors are needed.

Note the last point of the figure: **a wall is only stiff in its own plane**. Wind parallel to a wall is taken by that wall. Wind perpendicular to a wall only pushes it over, and it has little resistance to that. So you have to provide stability for each wind direction separately, at least for the two main directions of the building.

## At least three stability lines per storey

A floor can move in its own plane in three ways: sliding in one direction, sliding in the other direction and rotating. Each stability element resists only one thing: movement along its own line. That is why you need **at least three stability lines** per storey, and they must:

- **not all be parallel**, otherwise the floor can slide away at right angles to those lines;
- **not all pass through one point**, otherwise the floor can rotate about that point.

Three is the minimum. With exactly three elements, the distribution of forces is easy to calculate from equilibrium, but nothing can be lost. In practice you prefer to add more, so that the building does not collapse if one wall is later broken through or a connection turns out weaker than expected.

Also check that the stability elements **continue down to the foundation**. A wall that stands on the first floor but is missing on the ground floor has to pass its force through the floor to another element. That is possible, but then you have to calculate it that way too.

## Torsion: when the stability is off-centre

The wind acts at the middle of the facade. The **centre of stiffness** is the point where the stability elements together ‘push back’. If these two points do not coincide, the building rotates. This is called **torsion**.

Torsion is not forbidden, but it comes at a cost. The torsional moment is the wind force times the distance e. That moment has to be taken by stability elements far from the centre of stiffness, often those in the other direction. They then get extra force. In addition, the corners far from the core rotate the most, and that is where the largest displacements occur.

A common case: a core with stairs and lift against one end wall, and an otherwise open building. If possible, add a wall or bracing on the other side as well. If that is not possible, calculate the torsion explicitly and check the displacement of the furthest corner.

## Second-order effects in brief

When a building leans a little under wind, the vertical load is also slightly out of plumb. The weight then pushes the building further out of plumb. That is the **second-order effect**, also called P-delta: the load P times the displacement delta gives an extra moment.

In a stiff building with shear walls, that extra moment is small and you can usually neglect it. In a flexible building, such as a tall steel structure with portal frames or a building with slender columns, it can grow considerably. In the extreme case the building becomes unstable: the extra moment grows faster than the resistance.

The Eurocodes give a measure of how sensitive a structure is to this. For steel that is the factor α_cr: how many times you would have to increase the load before the structure buckles as a whole. If it is large enough (for steel with an elastic analysis, 10 or more), you may use a first-order analysis. If it is smaller, you include the second-order effects, by calculating them or by increasing the horizontal forces. Concrete and timber have similar criteria in their own Eurocode.

For the starting structural engineer this is enough: know that it exists, check it for slender and flexible structures and write in the report how you deal with it.

## Examples by building system

### Houses with calcium silicate or masonry

In a row of terraced houses, the **party walls** are the stability walls in the transverse direction. They stand every few metres, continue down to the foundation and are almost solid. The floors, often hollow-core slabs or lattice-girder slabs with a structural topping, work as diaphragms.

The **longitudinal direction** is harder. The front and rear facades are full of windows and doors. There you look for a few pieces of solid facade or inner wall in the longitudinal direction, for example the end wall of the block, a wall by the stairs or the piers between the window frames. If that does not work, a steel portal frame or a fixed column goes into the facade. In a detached house you often have enough facade in both directions.

Pay attention to gluing and connections: a stability wall of calcium silicate elements only works if the elements are properly glued and the wall is connected to the floor. With a large tensile force at the end of the wall, an anchor to the foundation may be needed.

### Steel hall

A classic steel hall has **portal frames in the transverse direction**: frames with moment-resisting corners or fixed columns. This keeps the hall open inside. In the **longitudinal direction** there is **wind bracing** in the facades, often in one or two bays. The **roof bracing** in the end bays carries the wind on the gable wall to that facade bracing. Purlins and a stiff edge member connect the frames to the roof bracing.

The roof of steel profiled sheets is usually not counted as a diaphragm here. The roof bracing takes over that role. If you do want to use the profiled sheets as a diaphragm, that requires a deliberate calculation of the fixings.

### Timber frame

A timber-frame wall is a frame of studs and rails. On its own it would fall over. The **sheathing**, for example OSB, plywood or gypsum fibreboard, turns it into a shear wall, provided it is properly nailed or stapled. The spacing and the type of fasteners determine how much force the wall can take.

Timber frame construction is light. So the self-weight hardly holds the wall in place. As a result, there is often a large upward force at the end of a stability wall. You take it with **hold-down anchors** to the floor below or to the foundation. Do not forget them in the calculation and on the drawing.

### Solid timber (CLT)

Walls and floors of cross-laminated timber are stiff diaphragms in themselves. Here stability depends mainly on the **connections**: angle brackets and hold-downs between wall and floor, and screws in the joints between floor panels so that the floor works as one diaphragm. As with timber frame, the building is light, so uplift from wind can govern. Much of the calculation work is in those connections.

### Precast concrete with hollow-core slab floors

Precast walls of concrete or calcium silicate work as shear walls, but only if the joints and connections can transfer the forces. The hollow-core floor is a row of separate slabs. They only become a diaphragm when:

- the **joints** between the slabs are grouted, so that they can transfer shear;
- there is a **tie beam** all round, usually reinforcement in a cast edge or in the in-situ strip on the walls, which forms the tension and compression edge of the diaphragm;
- the floor is tied to the stability walls with **coupling reinforcement** or starter bars;
- for large forces or large openings, a reinforced concrete **structural topping** is added if needed.

The same tie beams and couplings also serve **robustness**: they hold the building together if one element fails. The Eurocode for concrete sets requirements for ties for this. So calculating diaphragm action and robustness go hand in hand here.

## What do you write in the report and on the drawing?

A reader of your calculation report must understand in a few paragraphs how the building is stable. In the chapter on the structure, write:

- **For each direction** which elements provide stability. For example: ‘In the transverse direction, the party walls are the stability walls. In the longitudinal direction, these are the end walls and the wall along the stairs.’
- **How the floors work**: as a diaphragm or not, and what that requires (grouted joints, tie beam, structural topping, sheathing, roof bracing).
- **How the forces go to the foundation**, including tension at the ends of walls and how it is taken.
- **Special points**: torsion, walls that do not continue down, second-order effects, temporary stability during construction.
- In the calculations: the horizontal loads (wind, imperfection), the distribution over the elements, the verification of the elements and connections, and the check of the horizontal displacement.

#### Example text

Stability in the transverse direction is provided by the calcium silicate party walls (grid lines 1 to 6). In the longitudinal direction, the end walls on grid lines 1 and 6 and the inner wall on grid line B provide stability. The hollow-core slab floors work as diaphragms. For this, the joints are grouted and there is a tie beam in the in-situ strip all round. The floors are connected to the stability walls with coupling reinforcement. The tensile force at the ends of the walls on grid lines 1 and 6 is taken by the self-weight; see the calculation in chapter 7.

On the **drawing**, mark the stability elements so they are easy to recognise, for example with a hatch or a label ‘stability wall’, so that nobody later cuts a door into one. Draw bracing and tie beams, and the coupling reinforcement and hold-downs in the details. State which elements are only stable once they are complete, so that the contractor knows what has to be temporarily propped during construction. See also the course [Structural drawings](https://open-aec.com/en/academy/constructietekeningen/).

## Common mistakes

- **Only one direction provided for.** The transverse direction is neatly stable, the longitudinal direction is forgotten.
- **Counting a wall perpendicular to the wind.** A wall is only stiff in its own plane.
- **Assuming the floor is a diaphragm without providing for it.** Loose hollow-core slabs, timber floorboards or a steel roof do not work as a diaphragm by themselves.
- **Too few or wrongly placed lines.** Three parallel walls, or three lines through one point.
- **Forgetting torsion** with a core or walls on one side of the building.
- **Forgetting the tensile force at the bottom.** Especially in light buildings of timber or steel, a stability wall or bracing can be pulled upwards.
- **Openings in stability walls.** A door or opening added later makes the wall much more flexible. After every change by the architect, check that the stability walls still work.
- **Leaving out imperfection.** Even without wind, the building must be able to take the horizontal force from out-of-plumbness.
- **Forgetting the construction stage.** A building that is only stable once the floors are cast is not yet stable during construction.
