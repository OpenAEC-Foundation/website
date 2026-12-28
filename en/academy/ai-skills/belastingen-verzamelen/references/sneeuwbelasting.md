# Snow load

Source: https://open-aec.com/en/wiki/sneeuwbelasting/ (updated 2026-12-21)

## Why snow matters

On a flat roof in the Netherlands you work with just over half a kilonewton of snow per square metre. That is less than the imposed load on a roof. That is why many beginners think snow is never governing. For a free-standing flat roof that is often true.

But snow does not stay neatly spread out. Wind blows it off a higher roof and drops it in the sheltered zone, against a higher wall or behind a roof edge. Snow can slide off a pitched roof onto a lower roof. In those places the load can become three to four times as large as on a free flat roof. And that is exactly where the beams and joist ends that carry the roof often are.

With an extension built against an existing house, that is precisely the case. The low roof lies against a high wall. The drift against that wall is then often the largest variable load on the beam in that wall.

## The basic formula

The snow load on a roof in a normal situation is:

s = μ_i × C_e × C_t × s_k

- **s_k** is the characteristic snow load on the ground. For the whole of the Netherlands it is **0.7 kN/m²**. There are no snow zones and you do not need to correct for the altitude above sea level.
- **C_e** is the exposure coefficient. How much of the snow blows away? In the Netherlands it is **1.0**.
- **C_t** is the thermal coefficient. A poorly insulated glass roof melts snow faster. In the Netherlands you normally use **1.0**.
- **μ_i** is the shape coefficient. It converts the snow on the ground into snow on the roof. This is where all the work is: it depends on the roof pitch and on what stands around the roof.

Because C_e and C_t are both 1.0, in the Netherlands the formula simply becomes **s = μ × 0.7 kN/m²**.

#### Exceptional snow

The Eurocode also covers exceptional snowfall and exceptional drifting, as accidental loads. They are meant for countries with heavy snowstorms. According to the Dutch national annex you do not need to consider them in the Netherlands. You only work with the normal situation. Drifting by wind and sliding snow you do calculate, but as an ordinary variable load.

The snow load acts vertically, per square metre of **horizontal plan area** of the roof. For a pitched roof you therefore use the horizontal projection, not the length along the roof slope.

## The shape coefficient per roof shape

### Flat roof and shallow pitched roof

For a roof with a pitch up to 30° the shape coefficient is **μ_1 = 0.8**. A flat roof therefore gets s = 0.8 × 0.7 = **0.56 kN/m²**. That 0.8 is lower than 1.0 because on average a little less snow stays on a roof than on the ground.

### Steeper roof

The steeper the roof, the more snow slides off. Between 30° and 60° the shape coefficient drops linearly from 0.8 to 0. From 60° no snow stays on the roof. At 45°, μ_1 = 0.8 × (60 − 45) / 30 = 0.4. This only applies if the snow can really slide off freely. If there is a snow guard, an upstand or a gutter with a high edge at the bottom, use at least 0.8.

### Duopitch roof: also half loaded

On a duopitch roof the wind blows the snow from one half to the other. That is why, besides the fully loaded roof, you also use a half-loaded roof: the full value on one side and half on the other side. For a roof structure or a purlin roof this can be less favourable than snow everywhere, because the roof is then loaded unevenly.

### Several roof slopes side by side

On a sawtooth roof or a roof with several pitched sections, snow piles up in the valley gutter between two roof slopes. The standard gives a separate shape coefficient μ_2 for this, which depends on the mean pitch of the two slopes. Here too: where the gutter is, there is usually a beam.

## Drifting: where it goes wrong

### Against a higher wall

If a low roof lies against a higher building, the low roof gets extra snow. That happens in two ways:

- **By the wind**: wind blows snow off the high roof and drops it in the sheltered zone against the wall. That is the coefficient **μ_w**.
- **By sliding**: snow slides down from a higher pitched roof onto the low roof. That is the coefficient **μ_s**. For a high roof with a pitch up to 15° it is zero. For a steeper high roof you add half of the snow on the adjoining roof slope.

Against the wall the shape coefficient is then **μ_2 = μ_s + μ_w**. That value drops linearly over a length l_s to the ordinary value μ_1 = 0.8.

- μ_w = (b_1 + b_2) / (2h). Here b_1 and b_2 are the widths of the high and the low building and h is the height difference between the two roofs. The wider the high roof, the more snow can blow off it.
- μ_w may not be larger than γh / s_k, with γ = 2 kN/m³ the weight of snow. There cannot be more snow than fits up to the top of the wall.
- The Eurocode recommends that μ_w stays between 0.8 and 4.0.
- The length of the drift is l_s = 2h, with a recommended minimum of 5 m and maximum of 15 m.

If the low roof is shorter than l_s, the triangle is cut off at the edge of the roof. The snow that would lie beyond it falls off.

### Behind a roof edge, parapet or rooftop structure

An upstand roof edge, a parapet, a plant enclosure or a rooftop structure also catches snow. A small drift then lies in front of it. For such an obstruction with height h, μ_2 = γh / s_k, but at least 0.8 and at most 2.0, over a length l_s = 2h, with a recommended minimum of 5 m and a maximum of 15 m. For a low roof edge of 0.3 m, μ_2 = 2 × 0.3 / 0.7 = 0.86. That is hardly more than 0.8. For a parapet of 1.0 m it already becomes 2.0 and then it does count.

## Step-by-step plan

1. **Fix the basis.** s_k = 0.7 kN/m², C_e = 1.0, C_t = 1.0. This is the same for every Dutch project.
2. **Determine the pitch of each roof slope** and read off μ_1. Flat roof: 0.8.
3. **Find the places where snow piles up.** Walk around the roof on the drawing. Does it adjoin a higher roof or a higher wall? Is there a roof edge, parapet, rooftop structure or plant on it? Are there valley gutters? Can snow slide off a higher pitched roof?
4. **Calculate the drift for each place**: μ_2, the length l_s and whether the triangle is cut off.
5. **Set up the load cases.** Uniformly loaded, half loaded for a duopitch roof, and with drift. Each case is a separate snow load; you do not add them together. The drift replaces the uniform layer on that part of the roof.
6. **Translate them to the members** you calculate: the joists, the beam, the support. A triangular load on a joist gives different reactions from a uniform one.
7. **Combine** with the other loads, using the ψ factors for snow (see further on).

## Worked example: the extension at Lindelaan 14

The extension is 3.0 m deep and 5.4 m wide and has a flat roof. The timber joists (71×221 at 610 centres) span 3.0 m, from the new steel beam in the rear wall of the house to the new rear wall. For the house we assume it is 9.0 m deep, with a 45° roof and the ridge parallel to the wall. The gutter of the house is 3.0 m above the roof of the extension. In a real project you take these dimensions from the archive drawing and check them on site.

### 1. The free flat roof

s = μ₁ × s_k = 0.8 × 0.7 = 0.56 kN/m²

### 2. Drift by wind against the house

μ_w = (b₁ + b₂) / (2h) = (9.0 + 3.0) / (2 × 3.0) = 2.0 limit: γh / s_k = 2 × 3.0 / 0.7 = 8.6 → no restriction recommended limits 0.8 to 4.0 → 2.0 stays l_s = 2h = 6.0 m (between 5 and 15 m)

### 3. Sliding snow from the roof of the house

The roof of the house is 45°, so steeper than 15°. Snow can slide from the rear roof slope onto the extension. You add half of the snow on that roof slope.

snow on the rear roof slope: μ₁(45°) × s_k = 0.4 × 0.7 = 0.28 kN/m² over 4.5 m horizontally: 0.28 × 4.5 = 1.26 kN/m half slides off: 0.63 kN/m, distributed as a triangle over l_s = 6.0 m peak against the wall: 2 × 0.63 / 6.0 = 0.21 kN/m² → μ_s = 0.21 / 0.7 = 0.30

### 4. Together

μ₂ = μ_s + μ_w = 0.30 + 2.0 = 2.3 against the wall: s = 2.3 × 0.7 = 1.61 kN/m² at 3.0 m (rear wall): μ = 2.3 − (2.3 − 0.8) × 3.0 / 6.0 = 1.55 → s = 1.09 kN/m²

So against the wall there is almost three times as much snow as on a free flat roof.

### 5. To the joists and the beam

Along the joist the snow drops from 1.61 to 1.09 kN/m². The joist rests with its heavy end on the steel beam. A trapezoidal load p₀ (at the beam) to p₁ (at the rear wall) over a span L gives a support reaction at the beam of L × (2p₀ + p₁) / 6:

on the beam: 3.0 × (2 × 1.61 + 1.09) / 6 = 2.15 kN/m (snow, characteristic) on the joist (at 0.61 m centres): 1.61 × 0.61 = 0.98 kN/m at the beam, 1.09 × 0.61 = 0.66 kN/m at the rear wall

For comparison: without drift the beam would get 0.56 × 3.0 / 2 = 0.84 kN/m. The drift therefore makes the snow on the beam more than twice as large. The course's example report writes it as an average of 1.43 kN/m² over half the roof depth of 1.5 m: 1.43 × 1.5 = 2.15, rounded 2.2 kN/m. That is the same support reaction. If you leave out the sliding snow, you get 1.40 kN/m² against the wall and about 1.9 kN/m on the beam. Show in your report which parts you include.

### 6. Is snow governing here?

Not for the roof in general: the imposed load on a roof not accessible except for maintenance (category H) is 1.0 kN/m², more than 0.56. But snow and roof load do not act at the same time; you calculate them as separate cases. Against the wall, with 1.61 kN/m², the snow is in fact the largest. For the beam and the joist ends at the house, snow with drift is therefore the governing variable case. The rainwater up to the emergency overflow (0.80 kN/m², 1.2 kN/m on the beam) is smaller too. That is why the beam in the example report became an HEA 220: with this drift an HEA 200 no longer passes on deflection (UC ≈ 1.06), while with only the roof load of 1.5 kN/m it did (UC 0.98).

## ψ factors and combinations

Snow is a variable load. According to the Dutch national annex to NEN-EN 1990, these values apply to snow:

| Factor | Value | What it means |
| --- | --- | --- |
| ψ_0 | 0 | Snow does not count when it acts as an ‘accompanying’ load alongside another variable load. |
| ψ_1 | 0.2 | Frequent value, used for accidental loads such as fire. |
| ψ_2 | 0 | Quasi-permanent part: snow does not stay long, so no creep or permanent deflection from snow. |

Because ψ_0 = 0, in practice you do not combine snow with wind or with the imposed load in the Netherlands. You calculate one combination with snow as the leading load and one with wind as the leading load, and take the least favourable. In the ultimate limit state you multiply snow by the factor for variable loads of your consequence class. See the page on [consequence class and reliability](https://open-aec.com/en/wiki/gevolgklasse-en-betrouwbaarheid/).

For timber structures, snow is a short-term load. That determines the factor k_mod you use to calculate the strength of the timber.

## What do you write in the report?

In the loads chapter you list the snow once. State the standard, the value on the ground, the shape coefficients and the drift with the dimensions you used. In the calculation of the beam you refer to it.

#### Example text

5.1 Snow load (NEN-EN 1991-1-3 with national annex) s_k = 0.7 kN/m²; C_e = C_t = 1.0. Exceptional snow does not apply in the Netherlands. Flat roof of extension: μ₁ = 0.8 → s = 0.56 kN/m². Drift against the rear wall of the house: h = 3.0 m, b₁ = 9.0 m, b₂ = 3.0 m → μ_w = 2.0; sliding snow from the roof (45°) μ_s = 0.30; μ₂ = 2.3 → s = 1.61 kN/m² against the wall, decreasing linearly over l_s = 6.0 m (1.09 kN/m² at the rear wall). On beam HEA 220: q_k;snow = 2.15 kN/m (rounded 2.2 kN/m). ψ_0 = 0; ψ_1 = 0.2; ψ_2 = 0.

Add a small sketch of the section with the drift, like the figure above. A reviewer then sees at a glance which situation you mean. The example calculation sheet states for snow that drift is calculated per member where it applies. Then really do that, and refer to that calculation for each member.

## Common mistakes

- **Using only 0.56 kN/m²** for an extension against a higher house. There, the drift is precisely the most important case.
- **Forgetting sliding snow** when the higher roof is steeper than 15°.
- **Calculating the snow along the roof slope** instead of per square metre of horizontal projection.
- **Adding drift and uniform snow together.** The drift is a distribution of its own; the 0.8 is already in it.
- **Taking snow and wind or roof load fully into account at the same time.** With ψ_0 = 0 that is too heavy, and it muddies your calculation.
- **Setting a steep roof to μ = 0** while it has a snow guard or high gutter that holds the snow.
- **Forgetting rooftop structures**, such as a dormer, a lift overrun or a plant platform, behind which snow stays.
- **Not writing down the dimensions.** Without h, b₁ and b₂ nobody can check your drift.

## Sources and further reading

- NEN-EN 1991-1-3 (Eurocode 1, snow loads) with the Dutch national annex. Available from NEN, the Dutch standards body; many firms and educational institutions have a subscription.
- NEN-EN 1990 with the Dutch national annex: the ψ factors and the load combinations.
- Besluit bouwwerken leefomgeving (Bbl), the Dutch building regulations: the requirement that a structure is structurally safe, with reference to the Eurocodes.
- The example calculation sheet for the course: [Making a structural calculation report](https://open-aec.com/en/academy/rekenrapport/).
- [Wind load](https://open-aec.com/en/wiki/windbelasting/) and [rainwater ponding](https://open-aec.com/en/wiki/regenwateraccumulatie/): the other loads on a roof.

This page explains in its own words and does not replace the standard. Always check values and conditions in the current version of the standard and the national annex.
