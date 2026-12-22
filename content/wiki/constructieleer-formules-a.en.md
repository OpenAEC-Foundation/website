---
title: "Structural mechanics formula sheet: beams, sections and stresses"
description: Support reactions, moments, shear and deflection of common beams, with section properties, stresses, units and a worked example.
---

This sheet brings together the formulas you need in almost every hand calculation: the forces in a beam, its deflection, the properties of a section and the stress in the material. In Dutch the beam formulas are known as "vergeet-me-nietjes": forget-me-nots.

The sheet is a memory aid. To learn how to turn it into a complete report, take the course [Writing a structural calculation report](/en/academy/rekenrapport/). For a first estimate of a size, see the [rules of thumb for housing](/en/wiki/vuistregels-woningbouw/).

## How to use this sheet {#gebruik}

1. Draw the scheme of the beam: how is it supported, and where does the load act?
2. Find the scheme in the tables below.
3. Calculate in one system of units. N and mm is the safest choice, because the stress then comes out in N/mm².
4. Calculate strength with load factors and deflection without them.

The formulas are valid for straight beams with the same section over the full length, of linear elastic material, with small deformations. Shear deflection is not included. It is small in slender beams, but it matters in short, deep beams.

## Units and weights {#eenheden}

| Item | Value |
|---|---|
| 1 kN | 1000 N, about the weight of 100 kg |
| 10 kN | about the weight of 1 tonne (1000 kg) |
| 1 kN/m | 1 N/mm |
| 1 kN/m² | 0.001 N/mm² |
| 1 kNm | 1,000,000 Nmm (10<sup>6</sup> Nmm) |
| 1 N/mm² | 1 MPa |
| 1 m³ of water | 1 tonne, about 10 kN |
| 1 m³ of spruce | about 400 kg, about 4 kN |

A kilogram is a mass, a newton is a force. To be precise, 100 kg weighs 0.981 kN. In hand calculations you round that to 1 kN. The weights of other materials are in [permanent loads](/en/wiki/blijvende-belastingen/#gewichten).

## Quantities {#grootheden}

| Quantity | Symbol | Unit |
|---|---|---|
| Span or length | L or l | m or mm |
| Point load | F | kN |
| Line load | q | kN/m |
| Area load | q | kN/m² |
| Permanent load | G or g | kN, kN/m or kN/m² |
| Variable load | Q or q | kN, kN/m or kN/m² |
| Support reaction | R | kN |
| Shear force | V | kN |
| Axial force | N | kN |
| Bending moment | M, M<sub>y</sub>, M<sub>z</sub> | kNm |
| Torsional moment | T (in Dutch also M<sub>wr</sub>) | kNm |
| Deflection | w (in Dutch reports also u) | mm |
| Width, depth | b, h | mm |
| Area of the section | A | mm² |
| First moment of area | S | mm³ |
| Section modulus | W | mm³ |
| Second moment of area | I | mm⁴ |
| Modulus of elasticity | E | N/mm² |
| Bending stress, normal stress | σ | N/mm² |
| Shear stress | τ | N/mm² |
| Eccentricity | e | mm |
| Area of reinforcement | A<sub>s</sub> | mm² |
| Number, for example of bars | n | – |
| Sum of | Σ | – |
| Unity check | UC | – |

The letters after a symbol tell you what it is about:

- **Ed**: the design value of the effect, with load factors. M<sub>y,Ed</sub> is the design moment about the y-axis.
- **Rd**: the design resistance. M<sub>y,Rd</sub> is the moment the section can resist.
- **k**: characteristic, so before the safety factors.
- **rep**: representative, the value you use to build the combination.

The unity check is the effect divided by the resistance: UC = E<sub>d</sub> / R<sub>d</sub>. With UC ≤ 1.0 the member passes.

## Beams on two supports {#twee-steunpunten}

L is the span and EI the bending stiffness. V is the largest shear force, M the largest moment and w the largest deflection, unless stated otherwise.

| Load | Support reactions | V | M | w |
|---|---|---|---|---|
| Uniform line load q | R<sub>A</sub> = R<sub>B</sub> = qL/2 | qL/2 | qL²/8, at midspan | 5qL⁴/(384EI) |
| Point load F at midspan | R<sub>A</sub> = R<sub>B</sub> = F/2 | F/2 | FL/4, under the load | FL³/(48EI) |
| Point load F at distance a from A and b from B | R<sub>A</sub> = Fb/L and R<sub>B</sub> = Fa/L | the larger of the two | Fab/L, under the load | at midspan, for a ≤ b: Fa(3L² − 4a²)/(48EI) |
| Two point loads F, each at distance a from a support | R<sub>A</sub> = R<sub>B</sub> = F | F | Fa, everywhere between the loads | Fa(3L² − 4a²)/(24EI) |
| Triangular load, 0 at A and q at B | R<sub>A</sub> = qL/6 and R<sub>B</sub> = qL/3 | qL/3 | qL²/(9√3) ≈ 0.064qL², at 0.577L from A | ≈ 0.00652qL⁴/(EI) |
| Moment M<sub>0</sub> at support A | equal and opposite: M<sub>0</sub>/L | M<sub>0</sub>/L | M<sub>0</sub>, at A | M<sub>0</sub>L²/(9√3EI) ≈ 0.064M<sub>0</sub>L²/(EI) |

With a point load away from midspan, the largest deflection is just beside the middle. The value at midspan is then a good approximation.

The rotation at the support is qL³/(24EI) for a line load and FL²/(16EI) for a point load at midspan.

## Cantilevers {#uitkraging}

L is the length of the cantilever. The largest moment and the shear force are at the fixed end, the largest deflection is at the free end. The moment causes tension at the top.

| Load | R and V | M | w at the end |
|---|---|---|---|
| Uniform line load q | qL | qL²/2 | qL⁴/(8EI) |
| Point load F at the free end | F | FL | FL³/(3EI) |
| Moment M<sub>0</sub> at the free end | 0 | M<sub>0</sub> | M<sub>0</sub>L²/(2EI) |

These formulas assume a completely rigid fixed end. If the fixed end can rotate a little, extra deflection is added: the rotation times L. A moment from a point load is always force times lever arm: M = F · a.

## Fixed and continuous beams {#ingeklemd}

These beams are statically indeterminate: the distribution of the moment depends on the stiffness.

| Scheme and load | Support reactions | Moment at the fixed end | Largest span moment | w |
|---|---|---|---|---|
| One end fixed (A), one end pinned (B), line load q | R<sub>A</sub> = 5qL/8 and R<sub>B</sub> = 3qL/8 | qL²/8 | 9qL²/128 | ≈ qL⁴/(185EI) |
| One end fixed (A), one end pinned (B), point load F at midspan | R<sub>A</sub> = 11F/16 and R<sub>B</sub> = 5F/16 | 3FL/16 | 5FL/32 | FL³/(48√5EI) ≈ FL³/(107EI) |
| Both ends fixed, line load q | R<sub>A</sub> = R<sub>B</sub> = qL/2 | qL²/12 | qL²/24 | qL⁴/(384EI) |
| Both ends fixed, point load F at midspan | R<sub>A</sub> = R<sub>B</sub> = F/2 | FL/8 | FL/8 | FL³/(192EI) |

**Continuous beam over two equal spans, with line load q on both spans.** Because of symmetry the beam does not rotate over the middle support. Each span therefore behaves like the first row of the table. The support moment is qL²/8, the end supports each take 3qL/8 and the middle support takes 10qL/8 = 1.25qL. That is a quarter more than you would find with separate beams. If the variable load is on one span only, the span moment is larger. Calculate that case separately.

## Adding loads {#optellen}

As long as the material stays elastic, you may calculate load cases separately and add the results. This is called superposition. Watch two things:

- Only add moments that occur at the same place. The largest value of case 1 and that of case 2 do not always coincide.
- Keep permanent and variable loads apart. They get different factors, and creep counts differently in the deflection.

## Section properties {#doorsnede}

| Quantity | Rectangle b × h | Solid round bar, diameter d | Round tube, outside D and inside d |
|---|---|---|---|
| A | bh | πd²/4 | π(D² − d²)/4 |
| I | bh³/12 | πd⁴/64 | π(D⁴ − d⁴)/64 |
| W, elastic | bh²/6 | πd³/32 | π(D⁴ − d⁴)/(32D) |
| W<sub>pl</sub>, plastic | bh²/4 | d³/6 | (D³ − d³)/6 |

Here h is the depth in the direction of the load. A joist on edge is therefore much stiffer than a joist lying flat: double the depth and I becomes eight times as large.

For every section:

- **Section modulus:** W = I / z. Here z is the distance from the neutral axis to the outermost fibre.
- **Parallel axis theorem (Steiner):** I = I<sub>own</sub> + A · a². Here a is the distance between the centroid of the part and that of the whole section.
- **Centroid:** z<sub>s</sub> = Σ(A · z) / ΣA.
- **First moment of area:** S = A · a, for the part of the section that tends to slide. For a rectangle the largest value is bh²/8.
- **Radius of gyration:** i = √(I / A).

For steel sections, take the values from the supplier's section table.

## Stresses and deformation {#spanningen}

| Description | Formula |
|---|---|
| Tension or compression | σ = N / A |
| Bending | σ = M / W |
| Bending with axial force | σ = N / A ± M / W |
| Eccentric axial force | M = N · e |
| Shear stress | τ = V · S / (b · I) |
| Largest shear stress in a rectangle | τ = 1.5 · V / A |
| Hooke's law | σ = E · ε |
| Lengthening or shortening | ΔL = N · L / (E · A) |
| Euler buckling load | N<sub>cr</sub> = π² · E · I / L<sub>cr</sub>² |
| Required section modulus | W = M<sub>Ed</sub> / f<sub>d</sub> |

- In a rectangle the whole section stays in compression as long as e ≤ h/6. That area is called the core.
- L<sub>cr</sub> is the buckling length. It is L with two hinges, 2L for a column fixed at the bottom and free at the top, and in theory 0.5L with two fully fixed ends.
- The Euler load is not a check. The Eurocodes also account for imperfections and residual stresses, and therefore give a lower value.

**Required reinforcement, as a first estimate:** A<sub>s</sub> ≈ M<sub>Ed</sub> / (0.9 · d · f<sub>yd</sub>). Here d is the effective depth: from the compressed edge to the centre of the tension reinforcement. The factor 0.9 is an assumption for the internal lever arm. Afterwards check the concrete compression zone, the minimum reinforcement, the shear force and the crack width to NEN-EN 1992-1-1.

## Load factors {#belastingfactoren}

These rounded factors apply in the Netherlands to unfavourable loads on new buildings. The permanent load has a different factor in 6.10a and 6.10b. You calculate both; the most unfavourable one counts.

| Consequence class | 6.10a (strength) | 6.10b (strength) | 6.14b (serviceability) |
|---|---|---|---|
| CC1 | 1.22G + 1.35ψ<sub>0</sub>Q | 1.08G + 1.35Q | 1.0G + 1.0Q |
| CC2 | 1.35G + 1.5ψ<sub>0</sub>Q | 1.2G + 1.5Q | 1.0G + 1.0Q |
| CC3 | 1.5G + 1.65ψ<sub>0</sub>Q | 1.3G + 1.65Q | 1.0G + 1.0Q |

The table assumes one variable load. If there are more, the others get their ψ<sub>0</sub>. For CC3, 1.5 and 1.3 are rounded. For your report, take the values from the national annex. Where the factors come from is explained in [consequence class and reliability](/en/wiki/gevolgklasse-en-betrouwbaarheid/#kfi).

## Common variable loads {#belastingen}

These are the Dutch values.

| Use | q<sub>k</sub> [kN/m²] | Q<sub>k</sub> [kN] |
|---|---|---|
| A: home, floor | 1.75 | 3 |
| A: home, stairs | 2.0 | 3 |
| A: home, balcony | 2.5 | 3 |
| B: office | 2.5 | 3 |
| C1: assembly, with tables | 4.0 | 7 |
| C5: assembly, large crowds | 5.0 | 7 |
| D1: shop | 4.0 | 7 |
| H: flat roof, maintenance only | 1.0 on at most 10 m² | 1.5 |
| Snow on a flat roof, without drifting | 0.56 | – |

Add an allowance for movable light partitions. How much, and what the ψ factors are, is in [variable loads](/en/wiki/veranderlijke-belastingen/). Drifting is covered in [snow load](/en/wiki/sneeuwbelasting/). Always check the value in the national annex that applies to your project.

## Material values for a preliminary calculation {#materialen}

| Material | Strength for the calculation | Stiffness E |
|---|---|---|
| Steel S235, S275, S355 | f<sub>y</sub> = 235, 275, 355 N/mm² (thickness up to 40 mm) | 210,000 N/mm² |
| Reinforcing steel B500 | f<sub>yd</sub> = 500 / 1.15 = 435 N/mm² | 200,000 N/mm² |
| Timber C18 | f<sub>m,d</sub> = 18 · 0.8 / 1.3 = 11.1 N/mm² | 9,000 N/mm² |
| Timber C24 | f<sub>m,d</sub> = 24 · 0.8 / 1.3 = 14.8 N/mm² | 11,000 N/mm² |
| Concrete C25/30 | f<sub>cd</sub> = 25 / 1.5 = 16.7 N/mm² | see below |

- **Timber.** The values are for solid timber with k<sub>mod</sub> = 0.8: indoors (service class 1) and medium-term load, such as a residential floor. Another duration or a damp environment needs another k<sub>mod</sub>.
- **Concrete.** The source of this sheet uses an E of 6,000 N/mm² for C25/30. That is not a material property. It is a strongly reduced value, of the kind you choose to cover cracking and creep in one number. The source gives no justification. Use it for a first estimate only and then calculate to NEN-EN 1992-1-1, clause 7.4.
- **Cover.** The source assumes 35 mm of concrete cover. The real cover follows from the exposure class and the design life.
- **Reinforcing steel** used to be called FeB 500 in the Netherlands. You still find that name in old documents.

What the codes mean and which class to choose is in [materials in the structure](/en/wiki/materialen-in-de-constructie/).

## Worked example: a timber floor joist {#voorbeeld}

A timber floor joist of 71 × 221 mm in C24, at 610 mm centres, spans 4.0 m in a home in consequence class CC1. The permanent load is 0.60 kN/m². The variable load is 1.75 + 0.8 = 2.55 kN/m², including an allowance for light partitions.

| Step | Calculation | Result |
|---|---|---|
| Load per joist | 0.60 · 0.61 and 2.55 · 0.61 | g = 0.37 and q = 1.56 kN/m |
| Design load (6.10b) | 1.08 · 0.37 + 1.35 · 1.56 | 2.50 kN/m |
| Shear force | 2.50 · 4.0 / 2 | 5.0 kN |
| Moment | 2.50 · 4.0² / 8 | 5.0 kNm |
| Section modulus | 71 · 221² / 6 | 578 · 10<sup>3</sup> mm³ |
| Bending stress | 5.0 · 10<sup>6</sup> / 578 · 10<sup>3</sup> | 8.6 N/mm², UC = 8.6 / 14.8 = 0.58 |
| Second moment of area | 71 · 221³ / 12 | 63.9 · 10<sup>6</sup> mm⁴ |
| Instantaneous deflection | 5qL⁴/(384EI), separately for g and q | 1.7 mm and 7.4 mm |
| Additional deflection | 0.6 · 1.7 + 7.4 · (1 + 0.3 · 0.6) | 9.8 mm |
| Limit | 0.003 · 4000 | 12 mm, UC = 0.81 |

Deflection governs the size here, not strength. That is common with timber. A full calculation also covers 6.10a, the point load of 3 kN, the shear stress, the bearing pressure, the final deflection and [vibrations](/en/wiki/trillingen/). How the deflection is built up is explained in [deflection limits](/en/wiki/vervormingseisen/).

## Where the formulas come from {#herkomst}

The beam, section and stress formulas are general mechanics. You find them in every textbook on structural mechanics. For this sheet the beam formulas were checked with a numerical beam model. The [Library](/en/academy/bibliotheek/) has [Berekening van Constructies, volume I](/en/academy/bibliotheek/vandepitte-1/) if you want to read the background.
