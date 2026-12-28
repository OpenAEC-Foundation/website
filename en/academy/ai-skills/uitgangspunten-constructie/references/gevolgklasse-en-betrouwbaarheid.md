# Consequence class and reliability

Source: https://open-aec.com/en/wiki/gevolgklasse-en-betrouwbaarheid/ (updated 2026-12-21)

## Why this matters

A structure is never one hundred percent safe. Loads can turn out higher than expected, and materials can be weaker than on paper. The Eurocodes therefore accept a very small chance that things go wrong. How small that chance must be depends on what happens if things go wrong.

If a shed where hardly anyone ever stands collapses, that is annoying and costs money. If a block of flats or a stand full of people collapses, many people may die. It makes sense to ask for more safety in the second case than in the first.

You record that trade-off with the **consequence class**. It is the first choice in your design basis, and almost everything after it depends on it: the load factors in every calculation, the way your calculation has to be checked and how strictly the work is inspected on site. Choose wrongly here, and not a single calculation in your report is correct.

## One choice, a whole chain

You really choose only one thing: **what kind of structure** it is and how it is used. The rest follows from the standard. The figure shows the chain.

Below we go through the links one by one.

## The consequence class: what happens if it collapses?

NEN-EN 1990 divides structures into three **consequence classes**, abbreviated CC (in Dutch: *gevolgklassen*). You look at three kinds of consequences if the structure collapses:

- **Human lives.** How many people are normally in or near the structure? Can they get to safety on their own, or are they, for example, patients or small children?
- **Economic damage.** What does it cost to replace the structure and its contents, and what does the downtime cost?
- **Social and societal consequences, and consequences for the surroundings.** If a hospital, a power station or a bridge is lost, it affects many more people than just its users.

| Class | Consequences | In short |
| --- | --- | --- |
| **CC1** | Low risk to human life, small economic and social damage | Few people at the same time, or the structure is small and low. |
| **CC2** | Medium risk to human life, considerable damage | Ordinary non-residential buildings and residential buildings. |
| **CC3** | High risk to human life, very great damage | Many people at the same time, or very tall, or essential to society. |

The European standard only gives this in general terms, in annex B. Each country fills it in in its national annex. The **Dutch national annex** gives its own list of example structures per class. In the Netherlands that list is your guide. You buy the standard itself from NEN, the Dutch standards institute; below are the examples in our own words.

### CC1 split: CC1a and CC1b

In the Netherlands, CC1 is split once more:

- **CC1a**: loss of human life is practically ruled out. Think of a storage shed on a farmyard, a boundary fence or an advertising board at a building site.
- **CC1b**: there is a small chance that people are hit. This includes, for example, ground-level single-family houses of one to three storeys and simple production buildings of one or two storeys.

It makes no difference to the load factors: both go with RC1. The difference lies in the **reference period** you use to determine the loads. For CC1a it may be as short as the time the structure stays in place (at least 1 year). As soon as human lives are at stake, so from CC1b upwards, you calculate with at least 15 years, even if the structure only stays briefly. This mainly matters for temporary structures; see the page on [design working life](https://open-aec.com/en/wiki/ontwerplevensduur/). The distinction comes from the assessment of existing buildings (NEN 8700), where it first turned out to be needed.

#### Do not confuse it with the Wkb

The Wet kwaliteitsborging voor het bouwen (Wkb), the Dutch Quality Assurance for Building Act, also has ‘consequence classes’ 1, 2 and 3. Those are about which form of quality assurance a building project gets, and they are defined differently. There is a lot of overlap, but it is a different classification. Always write ‘consequence class CC1 to NEN-EN 1990’ in your calculation report, so that nobody mixes them up.

#### Nor with the robustness class

For accidental actions, such as a vehicle impact or a gas explosion, NEN-EN 1991-1-7 has its own classification into classes 1, 2a, 2b and 3. It looks like the consequence class, but it is a separate choice with its own table. This page does not cover it.

## Typical buildings and their class

The table below gives the usual classification for common buildings, with the reasoning. It is an aid for learning to reason; in case of doubt, the table in the national annex applies.

| Structure | Class | Why |
| --- | --- | --- |
| Detached house, 1 to 3 storeys | **CC1** (1b) | One household, few people at the same time, low building. A collapse mainly affects the occupants themselves. |
| Terraced or mid-terrace house, 1 to 3 storeys | **CC1** (1b) | Same reasoning as a detached house: it is a ground-level single-family house, even though it stands in a row. |
| Extension, dormer or rear extension to such a house | **CC1** (1b) | An extension gets the class of the building it belongs to. People stay in it just as in the rest of the house. |
| Single-family house with 4 or more storeys | **CC2** | Taller building: in a collapse the fall is greater and there is more danger to the surroundings. |
| Apartment building (residential building), low or medium-rise | **CC2** | Many households above one another. Failure of one part can affect many people at once. A residential building of three storeys is also CC2. |
| High-rise building, top floor more than 70 m above ground level | **CC3** | Very many people, long escape routes, great consequences for the surroundings. |
| Office building | **CC2** (CC3 if taller than 70 m) | Many people during the day, often several storeys. |
| School (educational building) | **CC2** | Many people at the same time, including children. |
| Production hall, 1 or 2 storeys, few people | **CC1** (1b) | Limited number of people, production only. |
| Hall with public or an unlimited number of people, or 3 or more storeys | **CC2** | A shop, sports hall or commercial building that many people can visit. |
| Public building where more than 500 people are at risk at the same time (stand, concert hall, large event hall) | **CC3** | In a collapse, very many people are at risk at once. |
| Agricultural storage shed, shed or store room where hardly anyone ever is | **CC1** (1a) | Loss of human life is practically ruled out. |
| Care building for people who cannot escape on their own | **CC2**, from 4 storeys **CC3** | The users cannot bring themselves to safety. |

Do you see the pattern? You keep looking at the same questions: **how many people** are there at the same time, **can they get out on their own**, **how tall** is the building and how many storeys does it have, and **how bad** is it for society if it is lost? With these questions you can also classify a structure that is not in the table. If you are in doubt between two classes, choose the higher one.

### Can one building have several classes?

Usually the whole building gets one class. The standard does allow a part to get a different class if the failure of that part only has consequences for the part itself. A separate canopy on an office is an example. The other way round is not possible: a basement car park under an apartment building carries the whole building and therefore gets at least the class of that building. The greater the doubt, the stronger the reason to calculate the whole building in the highest class.

## Reliability class and β

Each consequence class has a matching **reliability class**, RC. In Dutch practice they coincide: CC1 goes with RC1, CC2 with RC2 and CC3 with RC3.

The reliability class says how large the probability of failure may be. You express that probability in the **reliability index β** (beta). The larger β, the smaller the permitted probability of failure. Annex B of NEN-EN 1990 gives the minimum values in table B2. For a reference period of 50 years they are:

| Class | β (50 years) | Probability of failure in 50 years, approximately |
| --- | --- | --- |
| RC1 | 3.3 | 1 in 2,000 |
| RC2 | 3.8 | 1 in 14,000 |
| RC3 | 4.3 | 1 in 120,000 |

The probability in the third column follows from the normal distribution: β is the number of standard deviations between the average behaviour of the structure and the point at which it fails. Each half step in β makes the probability roughly seven to eight times smaller. You do not have to calculate this yourself. It does help to understand what the number means: it is an **agreed safety level**, not a real prediction. In reality, buildings mainly fail through human error, not through bad luck with load and strength.

In practice you do not calculate with β itself. The load factors and material factors in the Eurocodes are chosen so that a normal calculation ends up at roughly this β. You state β in your design basis, so that the reader sees which safety level you have used.

#### Good to know

The background studies for the Dutch standards show that the actual level for buildings where wind governs is somewhat lower than in this table. That is a deliberate choice, which was already part of the old NEN 6700 series. For you, nothing changes in the calculation: you simply follow the factors from the standard.

### And for existing buildings?

For an existing building you do not assess the existing structure against the requirements for new construction, but with **NEN 8700**. It has a lower level for renovation and an even lower level for disapproval (the point at which the competent authority can intervene). You choose the consequence class in the same way. The new part of a renovation, such as an extension, you calculate with the requirements for new construction. How that works is explained on the page [existing buildings](https://open-aec.com/en/wiki/bestaande-bouw/).

## K_FI: how the class gets into your load factors

You notice the difference between the classes in every calculation, through the **load factors**. The basis is CC2: the ‘normal’ building. For the other classes, the factors for unfavourable actions are multiplied by **K_FI** (pronounced K-F-I). The standard gives this factor in table B3 of annex B.

| Class | K_FI | 6.10a: γ_G | 6.10b: γ_G | γ_Q |
| --- | --- | --- | --- | --- |
| CC1 / RC1 | 0.9 | 1.35 × 0.9 ≈ 1.22 | 1.2 × 0.9 = 1.08 | 1.5 × 0.9 = 1.35 |
| CC2 / RC2 | 1.0 | 1.35 | 1.2 | 1.5 |
| CC3 / RC3 | 1.1 | 1.35 × 1.1 ≈ 1.5 | 1.2 × 1.1 ≈ 1.3 | 1.5 × 1.1 = 1.65 |

A few things to watch:

- **6.10a and 6.10b** are the two equations for the fundamental combination in the ultimate limit state. In 6.10a the self-weight weighs heavily and the variable actions count only with their combination value ψ_0. In 6.10b the leading variable action weighs heavily and the self-weight somewhat less. You calculate both and the less favourable one governs. For heavy structures, such as concrete and masonry, 6.10a often wins; for light structures with a lot of variable load, often 6.10b.
- **K_FI only applies to unfavourable actions.** If the self-weight works in your favour, for example against uplift or overturning, the factor stays 0.9 and you do not multiply it by K_FI as well.
- **The national annex gives the factors per class in a table.** The rounded values for CC1 are 1.22, 1.08 and 1.35. Take the values for your report from that table, also for CC3, so that you use the same rounding as the standard.
- **The serviceability limit state does not change.** For deflection and vibrations you calculate with factor 1.0, in every class. The consequence class is about collapse, not about deformation.

So CC1 means roughly 10% lower design loads than CC2, and CC3 roughly 10% higher. That sounds like little, but for a beam it can easily make a difference of one section size.

## Supervision and inspection: DSL and IL

You do not achieve a small probability of failure with factors alone. Most errors are human errors: a number copied wrongly, a forgotten load, a wrongly welded connection. That is why every reliability class also comes with a level of **checking**.

#### DSL: supervision of design and calculation

- **DSL1** (with RC1): self-checking. Whoever makes the calculation also checks it.
- **DSL2** (with RC2): checking by someone other than the author, following the procedures of the firm.
- **DSL3** (with RC3): checking by a different organisation from the one that made the design.

#### IL: inspection during construction

- **IL1** (with RC1): self-inspection by the contractor.
- **IL2** (with RC2): inspection following the procedures of the organisation.
- **IL3** (with RC3): third-party inspection.

These levels are in tables B4 (DSL) and B5 (IL) of annex B. In the Netherlands they are **informative**: they are a recommendation, not a hard requirement of the standard. Still, they are useful. They make clear in your report which checks you have done and which checks you expect from the contractor.

Note: DSL1 does not mean ‘no checking’. Even for an extension you check your own calculation, and for a first report or when in doubt you ask a colleague to take a look. In addition, the competent authority or the quality assurer reviews your calculation. That is an extra check, not a replacement for your own.

## Step-by-step plan: how to determine it

1. **Describe the structure.** What is it (house, office, hall), how is it used, how many storeys does it have and how high is the top floor? For a renovation: does the new part belong to a larger building?
2. **Look it up in the list of examples** in the national annex. If it is listed literally, you are done.
3. **If it is not listed, reason** with the questions: how many people at the same time, can they escape on their own, how tall, how bad is it for society if it is lost? Compare with the structure in the list that resembles it most.
4. **If you are in doubt, choose the higher class** or consult the client and the lead structural engineer. Record why you choose this class.
5. **Read off the rest:** RC, β, K_FI, DSL and IL. There is nothing left to choose there.
6. **Take the load factors** for that class from the national annex, and use them in every calculation.
7. **Check with every change** to the design whether the class is still right. If a house becomes a residential building or a storey is added, the class can go up.

## Worked example: extension Lindelaan 14

In the course we calculate a fictitious project: a single-storey extension to the rear facade of a mid-terrace house from 1994. The extension is 3.0 m deep and 5.4 m wide. The rear facade gets an opening of 5.1 m with a steel beam `HEA 220` above it.

### Steps 1 to 4: the class

- The structure is a **ground-level single-family house** with two storeys and a pitched roof. The extension belongs to that house and has the same function: living.
- The list of examples puts single-family houses of one to three storeys in **CC1** (CC1b). There is no doubt here.

### Step 5: what follows

| Consequence class | CC1 (CC1b) |
| --- | --- |
| Reliability class | RC1 |
| β at 50 years | 3.3 |
| K_FI | 0.9 |
| Supervision of design and calculation | DSL1, self-checking |
| Inspection during construction | IL1, self-inspection by the contractor |

### Step 6: the effect on the beam

From the loads in chapter 5, the beam carries a permanent load G_k = 6.4 kN/m (roof, facade above and self-weight) and a variable load Q_k = 2.2 kN/m (snow drift against the house, with ψ_0 = 0). The span is 5.3 m. Calculate the design value in CC1, and for comparison in CC2:

| Class | 6.10a | 6.10b | Governing | M_Ed |
| --- | --- | --- | --- | --- |
| CC1 | 1.22 × 6.4 = 7.8 kN/m | 1.08 × 6.4 + 1.35 × 2.2 = 9.9 kN/m | 9.9 kN/m | 34.8 kNm |
| CC2 | 1.35 × 6.4 = 8.6 kN/m | 1.2 × 6.4 + 1.5 × 2.2 = 11.0 kN/m | 11.0 kN/m | 38.6 kNm |

The moment is M_Ed = 1/8 × q × l² = 1/8 × 9.9 × 5.3² = 34.8 kNm. Had you wrongly calculated this house as CC2, the moment would have been 38.6 kNm: 11% more. That is not unsafe, just unnecessarily heavy. The other way round is dangerous: calculating an apartment building with the factors of CC1 gives 10% too little design load.

You calculate the deflection of the beam in the serviceability limit state with factors 1.0. It is exactly the same in CC1 and CC2. For this beam it is in fact the deflection that governs, because there is masonry on top of it.

### And the existing house?

The existing house also remains CC1. If an existing part is loaded more heavily, such as the foundation beam under the new columns, you assess it with NEN 8700 at the renovation level. Lower factors apply to that than to new construction. The new steel, timber and concrete of the extension itself you calculate with the new-construction factors above.

## In the example spreadsheet: you only choose the type of structure

In the [course example spreadsheet](https://open-aec.com/academy/rekenrapport/voorbeeld/rekenrapport-voorbeeld.xlsx), the field *Soort bouwwerk* (type of structure) is at the top of chapter 4. It is a blue input field. You choose from a list, for example eengezinswoning (single-family house), appartementencomplex (apartment complex), kantoor (office), bedrijfshal (commercial hall), bijgebouw (outbuilding) or schuur (shed).

The sheet calculates everything below it by itself:

1. It looks up the **consequence class** for the type of structure in a helper table.
2. For the consequence class it looks up the **reliability class**, **β**, **K_FI**, **DSL** and **IL**.
3. The **load factors** in section 4.5 use K_FI.
4. Every calculation tab refers to those factor cells and never retypes them.

If you choose ‘appartementencomplex’, everything jumps at once to CC2, RC2, β = 3.8, K_FI = 1.0, DSL2 and IL2, and every sheet recalculates with the factors of CC2. That way a wrong factor cannot remain unnoticed in one tab. Open CalcSheet Studio works the same way: the consequence class is a project setting, and each calculation sheet takes its factors from it.

#### Why like this?

A calculation report is only reliable if text and calculation cannot drift apart. If you type the factors again in each sheet, you will always forget one when something changes. With one input field at the top, that cannot happen. Do understand what the sheet does, though: the reviewer asks you why it is CC1, not the spreadsheet.

## What do you write in the report?

Put the choices in section 4.1 of your design basis, with a short reason and the reference to the standard. A reviewer reads this next to the standard and must be able to follow it in one go.

#### Example text (in Dutch, as in the report)

4.1 Constructieve uitgangspunten bouwwerk Het bouwwerk is een aanbouw van één bouwlaag aan een grondgebonden eengezinswoning (tussenwoning, twee bouwlagen met kap). Volgens NEN-EN 1990, bijlage B, met de Nederlandse nationale bijlage valt het bouwwerk in gevolgklasse CC1 (CC1b) en betrouwbaarheidsklasse RC1. De vereiste betrouwbaarheidsindex is β = 3,3 bij een referentieperiode van 50 jaar (tabel B2). De belastingfactoren horen bij CC1 (K_FI = 0,9), zie 4.5. Ontwerp- en berekeningssupervisie: DSL1, zelfcontrole door de opsteller (tabel B4). Inspectie tijdens de uitvoering: IL1, zelfinspectie door de aannemer (tabel B5). Bestaande onderdelen die zwaarder worden belast, worden beoordeeld volgens NEN 8700, niveau verbouw.

In English: 4.1 Structural design basis. The structure is a single-storey extension to a ground-level single-family house (mid-terrace, two storeys with a pitched roof). To NEN-EN 1990, annex B, with the Dutch national annex, it falls in consequence class CC1 (CC1b) and reliability class RC1. The required reliability index is β = 3.3 for a reference period of 50 years (table B2). The load factors are those of CC1 (K_FI = 0.9), see 4.5. Supervision of design and calculation: DSL1, self-checking by the author (table B4). Inspection during construction: IL1, self-inspection by the contractor (table B5). Existing parts that are loaded more heavily are assessed to NEN 8700, renovation level.

In section 4.5 you then put the table with the load factors for CC1. See lesson 5 of the [course](https://open-aec.com/en/academy/rekenrapport/) for what that table looks like.

## Common mistakes

- **Mixing up the Wkb consequence class and CC.** ‘Consequence class 1’ of the Wkb is not the same as CC1 from the Eurocode. Always add ‘to NEN-EN 1990’.
- **Calculating a residential building in CC1** because it has ‘only’ three storeys. A single-family house of three storeys is CC1; a residential building with apartments is CC2.
- **Putting a part in a lower class than the building it carries.** A basement, foundation or transfer beam gets at least the class of what stands on it.
- **Applying K_FI to favourable actions as well.** The factor 0.9 for favourable self-weight stays 0.9.
- **Typing factors by hand in every tab.** If the class changes, half the report still calculates with the old values.
- **Not adjusting the class when the design changes.** If a storey is added or the use changes, check the class again.
- **Confusing consequence class and robustness class.** Classes 1, 2a, 2b and 3 for accidental actions come from a different standard and a different table.
- **Thinking that DSL1 means ‘no checking’.** Self-checking is the minimum, and you really do it.
- **Rejecting the existing part with new-construction requirements**, or approving the new part with the lower requirements of NEN 8700. You calculate new work as new construction and assess existing work with NEN 8700.

## Sources and further reading

- NEN-EN 1990 (Eurocode: basis of structural design) with the Dutch national annex, annex B: consequence classes, reliability classes, table B2 (β), B3 (K_FI), B4 (DSL) and B5 (IL). Available from NEN.
- Besluit bouwwerken leefomgeving (Bbl), the Dutch building regulations, section 4.2, structural safety: [wetten.overheid.nl](https://wetten.overheid.nl/BWBR0041297/).
- Kennisportaal Constructieve Veiligheid (Dutch knowledge portal on structural safety), [Gevolgklassen volgens de Eurocodes](https://kpcv.nl/borgingsactie/gevolgklassen/) (consequence classes according to the Eurocodes): consequence classes, the status of DSL and IL in the Netherlands and the difference from the Wkb.
- TU Delft, Vademecum, [Belastingsfactoren uiterste grenstoestand](https://teachbooks.io/vademecum/main/basis_gegevens/belastingen/belastingcombinaties_grenstoestanden.html) (load factors in the ultimate limit state): the Dutch examples per consequence class, with CC1a and CC1b.
- TNO, [Veiligheidsbeoordeling bestaande bouw, achtergrondrapport bij NEN 8700](https://publications.tno.nl/publication/34614949/zAI60C/TNO-060-DTM-2011-03086.pdf) (safety assessment of existing buildings, background report to NEN 8700, 2011): β values, reference periods, the CC1a/CC1b split.
- Steenbergen, Vrouwenvelder and Scholten, [Veiligheidsfilosofie bestaande bouw](https://www.cementonline.nl/artikelen/veiligheidsfilosofie-bestaande-bouw) (safety philosophy for existing buildings), Cement (2012).
- European Commission, [JRC Eurocodes website](https://eurocodes.jrc.ec.europa.eu/): background to the Eurocodes.
- On this wiki: [design working life](https://open-aec.com/en/wiki/ontwerplevensduur/), [existing buildings](https://open-aec.com/en/wiki/bestaande-bouw/), [stability](https://open-aec.com/en/wiki/stabiliteit/).

This page explains in our own words and does not replace the standard. For a real project, check the current standard and national annex, and the rules of the Bbl.
