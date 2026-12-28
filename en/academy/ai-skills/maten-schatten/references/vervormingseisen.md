# Deformation requirements

Source: https://open-aec.com/en/wiki/vervormingseisen/ (updated 2026-12-21)

## Why deformation matters

Every structure deforms under load. A beam deflects, a building sways a little in the wind. That is fine, as long as it stays within limits. For strength you check whether something fails. For deformation you check whether the building **keeps working properly**. This is called the **serviceability limit state** (SLS; in Dutch reports BGT).

Too much deformation causes problems such as:

- **Damage to what sits on or under the structure.** Cracks in masonry and calcium silicate, loose tiles, cracked plaster ceilings.
- **Things that no longer work.** Doors and sliding doors that jam, glass that breaks because the frame is pushed in.
- **Water on the roof.** A flat roof that deflects collects water. That water makes the roof heavier, the roof deflects further, and so on. See also rainwater ponding in [lesson 6 of the course](https://open-aec.com/en/academy/rekenrapport/#les-6).
- **A bad feeling.** A floor that visibly sags, or a building that noticeably moves. People no longer trust it, even if it is safe.

A beam that is just strong enough is often too flexible. Especially for timber and steel, deflection is therefore regularly the check that decides the section. So always calculate both.

## Additional and final deflection

The deflection of a beam does not happen all at once. NEN-EN 1990 splits it into parts (annex A1, figure A1.1). In the Netherlands you use those parts to make two quantities: **u_bij** (additional deflection) and **u_eind** (final deflection). In the Eurocode the deflections are called w; in Dutch reports you often see u. It is the same thing.

- **w_c**: the precamber. A beam that you deliberately make slightly curved upwards, so that it hangs straight after loading. Usually there is no precamber and w_c = 0.
- **w_1**: the instantaneous deflection from the permanent load, such as self-weight and finishes.
- **w_2**: the part that is added over time by that permanent load. That is **creep**.
- **w_3**: the deflection from the variable load, such as people, furniture and snow.

### u_bij: what the finishes notice

The **additional deflection** u_bij is the deflection that occurs *after* the finishes have been installed: walls, tiles, ceilings, frames. The instantaneous part w_1 has already happened by then. The contractor builds or sets the finishes on a beam that has already deflected, and takes up that deflection. What comes after, w_2 and w_3, the finishes have to follow. That is why u_bij says something about **damage**.

### u_eind: what you see

The **final deflection** u_eind is the total deflection at the end of the design life, relative to the line between the supports. Any precamber is subtracted. It says something about **appearance** and about function, such as water that stays on a roof.

#### Watch out in renovation

‘After the finishes are in place’ depends on the construction sequence. In new build, you build a facade on a beam that has already deflected. In a renovation, you slide a beam under a facade that is already there and has hardened. When you then remove the props, the beam deflects under the weight of that existing masonry, and the masonry has to follow that movement. For a new opening in an existing wall you therefore count the **whole** deflection as additional: including w_1.

## Creep: deflection that keeps growing

Timber and concrete slowly deflect further under a permanent load, for years. This is called creep. Steel does not creep at normal temperatures. How you account for creep differs per material.

### Timber: k_def

NEN-EN 1995-1-1 works with the factor **k_def** (clause 2.2.3, values in table 3.2). You first calculate the instantaneous deflection u_inst, with the ordinary modulus of elasticity. The final deflection is then:

- for the permanent load: u_fin,G = u_inst,G · (1 + k_def);
- for the variable load: u_fin,Q = u_inst,Q · (1 + ψ_2 · k_def).

For the variable load, only the part that is present for a long time creeps, and that is ψ_2 times the load. For a residential floor ψ_2 = 0.3. For a roof that is not walked on and for snow, ψ_2 is 0 in the Netherlands, so there the variable load does not creep.

k_def depends on the **service class**: how moist the timber becomes. For solid timber k_def is 0.6 in service class 1 (indoors, heated), 0.8 in class 2 (covered, unheated) and 2.0 in class 3 (outdoors, wet). In service class 3 the creep therefore becomes larger than the instantaneous deflection itself. For panel products such as plywood and OSB, k_def is higher than for solid timber.

### Concrete: creep coefficient φ

For concrete you use the **creep coefficient φ**. A simple way is to calculate with a reduced modulus of elasticity: E_c,eff = E_cm / (1 + φ) (NEN-EN 1992-1-1, clause 7.4.3). For an internal floor that is loaded early, φ is often in the order of 2 to 3. The deflection from the permanent load then becomes, over time, three to four times as large as directly after striking the formwork. On top of that come **cracking**, which further reduces the stiffness, and **shrinkage**. Calculating the deflection of a concrete floor by hand is therefore laborious. For ordinary floors you may instead check the slenderness (span divided by effective depth) against the limits in clause 7.4.2.

### Steel and masonry

Steel does not creep: u_fin = u_inst. But watch what stands on the steel beam. Masonry, concrete and timber on top of it can themselves creep and shrink. And in a composite steel-concrete floor the concrete creeps, so creep does count there.

## The limit values and where they come from

NEN-EN 1990 itself gives no numbers. According to annex A1 (clause A1.4.2) you agree the requirements per project with the client, and a country may set them in its national annex. The Netherlands does so: the **Dutch national annex to NEN-EN 1990** gives, under clause A1.4.3, limit values for the deflection of floors and roofs and for the horizontal displacement of buildings. The numbers are largely taken from the old Dutch standard NEN 6702 (TGB 1990). The Eurocodes for concrete, steel and timber also mention limit values, but in the Netherlands you work from the national annex to NEN-EN 1990.

The values you see most often in Dutch reports, which are also in the example report:

| Element | u_bij | u_eind |
| --- | --- | --- |
| Roofs | 0.004 · l_rep | 0.004 · l_rep |
| Floors | 0.003 · l_rep | 0.004 · l_rep |
| Floors and beams carrying masonry-type (crack-sensitive) walls | 0.002 · l_rep | 0.004 · l_rep |

For comparison: 0.004 · l is l/250, 0.003 · l is about l/333 and 0.002 · l is l/500. For a span of 5 m, a floor with masonry-type walls may therefore have 10 mm of additional deflection.

For the **horizontal displacement** of the building, under wind, the same national annex gives these limits, with h the storey height and H the height of the whole building:

| Building | Limit |
| --- | --- |
| Single storey, industrial building (hall) | h/150 |
| Single storey, other buildings | h/300 |
| Several storeys, per storey | h/300 |
| Several storeys, the whole building | H/500 |

The example report also mentions a requirement for the horizontal displacement of a **barrier** (‘afscheiding’) of less than 20 mm. This usually means a floor edge barrier, such as a balustrade or railing, under the horizontal load on the handrail. In the example, that 20 mm is an office agreement. We have not found it in the national annex. If you use such a requirement, write down what you mean by ‘barrier’ and where the requirement comes from.

#### Check your own copy

Standards are revised. Check in the version of the national annex that applies to your project (the Bbl, the Dutch building regulations, and the project agreements decide which) exactly which values it contains, and whether a maximum in millimetres applies in addition to the ratio. Some offices, for example, use a maximum for floors with crack-sensitive walls. Do not copy numbers from an old template without checking them.

## Which load combination for which check?

For serviceability you use no load factors: all γ are 1.0. You do choose the combination that matches what you want to prevent (NEN-EN 1990, clauses 6.5.3 and A1.4.1):

- **Characteristic combination** (equation 6.14b): G + Q_1 + ψ_0 · Q_others. For consequences that are **irreversible**, such as a crack in a wall. You use this combination for the w_3 part in u_bij, and for the horizontal displacement.
- **Frequent combination** (6.15b): for consequences that are reversible, such as a door that jams for a while. In Dutch housing and non-residential construction you rarely see it.
- **Quasi-permanent combination** (6.16b): G + ψ_2 · Q. For **long-term effects** and appearance: you use it to calculate the creep, so the w_2 part.

In practice it comes down to this:

- u_bij = the creep from the quasi-permanent load G + ψ_2 · Q, plus the instantaneous deflection from the variable load Q (characteristic);
- u_eind = the instantaneous deflection from G, plus everything in u_bij, minus any precamber.

That is also how the course puts it: for deflection you use 6.14b or 6.16b, depending on what you are checking.

## Cantilevers: l_rep = 2 · l

The limit values are given as a factor times **l_rep**, the representative length. For a simply supported or continuous beam, that is the span between the supports. For a **cantilever**, such as a balcony or an overhang, l_rep is twice the length of the cantilever.

Why twice? A cantilever behaves like half of a simply supported beam that is twice as long: the fixed end is the middle of that beam. If you checked the cantilever with its own length, you would allow it far too much deflection.

Example: a balcony cantilevers 1.5 m and carries a masonry parapet. Then l_rep = 3.0 m and the tip may have 0.002 · 3000 = 6 mm of additional deflection.

## Agreeing stricter requirements

The limit values from the national annex are a lower bound for ordinary situations. They do not guarantee that every finish will hold. Sometimes a stricter requirement is needed. Agree it with the client and the architect, and put it in the design basis. Examples:

- **Sliding doors and large glazed screens** under a beam. A glazed screen can only take a few millimetres of movement before it jams. Ask the supplier how much, and check the beam against that.
- **Large tiles and natural stone** on a timber or steel floor.
- **Sensitive installations**, such as a lift, a crane runway or equipment that has to be level.
- **Glass balustrades and facades** with tight joints.
- **Flat roofs with little fall**, where deflection holds water.

It can also be the other way round: for a shed or a simple canopy you can agree a less strict requirement with the client. Then write in the report that it is an agreement, and with whom.

## How to check deformation

1. **Choose the requirement for each element.** Roof, floor or floor with masonry-type walls? Does it carry a glazed screen? Is it a cantilever (l_rep = 2 · l)? Are there agreements with the client?
2. **Determine the construction sequence.** What is already on the structure before the finishes arrive? In a renovation under existing masonry, everything counts.
3. **Calculate the instantaneous deflections** separately for the permanent load and for each variable load, with γ = 1.0.
4. **Add the creep**: k_def for timber, φ for concrete, nothing for steel.
5. **Put together u_bij and u_eind** and compare them with the requirements. The unity check is the deflection divided by the limit value.
6. **Check the horizontal displacement** of the building under wind, as part of the [stability](https://open-aec.com/en/wiki/stabiliteit/).

## Worked example: Aanbouw Lindelaan 14

The fictional project from the course: a single-storey extension (‘aanbouw’) to a terraced house from 1994. There are two elements with a deflection check: the timber joists of the flat roof and the steel beam above the new opening in the rear facade.

### Timber roof joists 71x221 at 610 centres, span 3.0 m

- Timber C24: E_0,mean = 11,000 N/mm². I = 71 · 221³ / 12 = 63.9 · 10^6 mm⁴.
- Load per joist (loaded width 0.61 m): permanent G = 0.50 kN/m² · 0.61 = 0.31 kN/m; variable: the snow drift against the facade, 1.61 kN/m² at the facade. For the deflection we conservatively take it over the whole joist: Q = 1.61 kN/m² · 0.61 = 0.98 kN/m. The roof load (1.0 kN/m²) and the snow do not add up; for the deflection the drift is larger here.
- Instantaneous deflection with 5 · q · l⁴ / (384 · E · I): per kN/m that is 1.50 mm. So u_inst,G = 0.46 mm and u_inst,Q = 1.47 mm. We leave out the shear deformation here; at this slenderness it is small.
- Creep: a warm roof (insulation above the roof boarding) falls in service class 1, so k_def = 0.6. For snow ψ_2 = 0.
- u_bij = 0.6 · 0.46 + 1.47 = **1.7 mm**. Roof requirement: 0.004 · 3000 = 12 mm. UC = 0.15.
- u_eind = 1.6 · 0.46 + 1.47 = **2.2 mm**. Requirement: 12 mm. UC = 0.18.

Amply sufficient. These joists were chosen for other reasons (a common size, room for insulation, the bearing). That is fine; just write it down.

### Steel beam HEA 220 in the rear facade, span 5.3 m

- HEA 220, S235: I_y = 5410 · 10⁴ mm⁴, E = 210,000 N/mm².
- Load (from the example report): permanent G = 6.4 kN/m (facade above the opening, extension roof, self-weight); variable Q = 2.2 kN/m (snow drift against the house).
- Instantaneous deflection per kN/m: 5 · 5300⁴ / (384 · 210,000 · 5410 · 10⁴) = 0.90 mm. So u_G = 5.8 mm and u_Q = 2.0 mm. Steel does not creep.
- The beam carries **existing masonry**. Following the warning above, the whole deflection is additional: u_bij = 5.8 + 2.0 = **7.8 mm**.
- Requirement for a beam under a masonry-type wall: 0.002 · 5300 = 10.6 mm. UC = 0.73.
- u_eind = 7.8 mm. Requirement: 0.004 · 5300 = 21.2 mm. UC = 0.37.

Here deflection is the deciding check (strength gives UC = 0.26). An HEA 200 (I_y = 3692 · 10⁴ mm⁴, 1.33 mm per kN/m) would just have passed with only the roof load of 1.5 kN/m: 10.3 mm, UC = 0.98. With the snow drift of 2.2 kN/m it becomes 11.3 mm, UC ≈ 1.06: that fails. That is why it became an HEA 220. Lesson: a drift against a higher facade can push a tight beam just over the limit. If a sliding door goes under the beam, even 7.8 mm may be too much and you need a heavier section (an HEB 220 or an HEA 260). Consult the architect and the glazing supplier before you fix the beam. And see how big the difference is with new build: there only the 2.0 mm from the variable load would be additional.

### Horizontal displacement

The extension has a single storey of 3.0 m and is not an industrial building. The limit is h/300 = 10 mm. The side walls and the roof boarding provide the stability and are stiff in their own plane. In an extension like this the displacement therefore stays small. Check it if the side walls have many openings.

## What do you write in the report?

In chapter 4, the design basis, you put a table with the requirements you use in this project, with the source. For each element in the calculations you state the requirement, the calculated deflection and the unity check.

#### Example text · 4.8 Deformations and horizontal displacements

The deformation requirements are taken from the Dutch national annex to NEN-EN 1990, clause A1.4.3. Roofs: u_bij ≤ 0.004 l_rep and u_eind ≤ 0.004 l_rep. Floors: u_bij ≤ 0.003 l_rep and u_eind ≤ 0.004 l_rep. Floors and beams carrying masonry-type walls: u_bij ≤ 0.002 l_rep. For cantilevers, l_rep is twice the length of the cantilever. The beam above the new opening in the existing rear facade is checked with the full deflection as additional deflection, because the masonry is already present. Horizontal displacement of the structure: h/300. Stricter requirements from suppliers of glazed screens are not known; these will be supplied to the structural engineer before construction.

#### Example of a conclusion for an element

Deflection (characteristic, full deflection additional): u_bij = 7.8 mm ≤ 0.002 · 5300 = 10.6 mm. UC = 0.73.

## Common mistakes

- **Only checking strength.** For timber and steel, deflection often governs.
- **Using load factors in the deflection.** In the serviceability limit state all γ are equal to 1.0.
- **Forgetting creep** for timber and concrete, or choosing the wrong service class for timber outdoors or in a cold crawl space.
- **In a renovation, only counting the variable load as additional.** Under existing masonry everything counts.
- **Checking a cantilever with its own length** instead of 2 · l.
- **Using the requirement for an ordinary floor** for a beam that carries masonry or calcium silicate.
- **Not taking into account the glazed screen** that goes under a beam. The standard is then not strict enough.
- **Forgetting the weight of the wall** that will later stand on a timber floor.

## Sources and further reading

- NEN-EN 1990 with the Dutch national annex: annex A1, clause A1.4 (serviceability limit states, figure A1.1 for the division of the deflection) and section 6.5 (combinations 6.14b, 6.15b and 6.16b).
- NEN-EN 1995-1-1 (timber): clause 2.2.3 and table 3.2 for k_def, chapter 7 for serviceability.
- NEN-EN 1992-1-1 (concrete): clause 7.4 for deflection, creep and slenderness.
- NEN-EN 1993-1-1 (steel): chapter 7, serviceability.
- TU Delft, Vademecum Constructieleer, [Bruikbaarheidscriteria](https://teachbooks.io/vademecum/main/basis_gegevens/belastingen/bruikbaarheidscriteria.html) (serviceability criteria, in Dutch): an overview of the deflection and displacement requirements.
- Cement, [Doorbuiging in de GTB](https://www.cementonline.nl/artikelen/doorbuiging-in-de-gtb) (in Dutch): background on the deflection of concrete floors and its origin in NEN 6702.
- [Stability of buildings](https://open-aec.com/en/wiki/stabiliteit/): the horizontal displacement is part of the stability calculation.
- [Course Making a structural calculation report](https://open-aec.com/en/academy/rekenrapport/).

This page is an explanation, not a replacement for the standard. Check the numbers in the version of the standard and the national annex that applies to your project.
