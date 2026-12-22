---
title: "Structural drawings: names and agreements"
description: How to write sections, floors and walls on a structural drawing, how to draw plans, details and the pile plan, and how to number drawings. From Dutch practice.
---

A structural drawing shows what carries load and what applies load. This article is a reference: the agreements on names, labels, lines and numbers in one place. They come from the practice of a Dutch structural engineering office. They are not standards. What does come from a standard, such as text height and line width, is in the [Drawing standard](/wiki/tekeningstandaard/) (in Dutch).

The abbreviations are Dutch, because that is how they appear on Dutch drawings. To learn this step by step, take the course [Structural drawings](/en/academy/constructietekeningen/). What has to be on each drawing is in the [Checklists per drawing](/en/wiki/checklists-per-tekening/).

## Text and status {#tekst}

| Drawing | Text height |
|---|---|
| Scale 1:100 | 1.8 mm |
| Scale 1:50 and 1:20 | 2.5 mm |

On a construction drawing you put everything that is not final yet on HOLD. Then nobody builds or orders on a provisional value.

## What is on a structural drawing {#wat-staat-erop}

You only draw the parts that carry or apply load. There can always be exceptions.

- **Drawn:** piles, foundation, reinforcement, the structural floor, and insulation when it is part of a system floor.
- **Not drawn:** floor finishes, insulation, light partition walls and stairs.

On a structural plan you look through the floor at what is underneath. The cutting plane lies about 50 mm above the floor.

## Names of members {#namen}

Write each member the same way every time. That keeps the drawing calm and makes it searchable.

For steel you write the section name in capitals, with no space before the size: `HEA100`. Wrong are `HEA 100`, `HE100A`, `hea100` and `hea 100`.

| Member | How to write it |
|---|---|
| Steel | `HEA100`, `IPE100`, `UNP100`, `UPE80`, `K100/5`, `K120/80/5`, `B219/5`, `S50x5`, `Ø25` |
| Camber (zeeg) | after the section: `IPE500 (zeeg 25 mm)` |
| Concrete column, rectangular | `BK 400x400` |
| Concrete column, round | `BK Ø400` |
| Concrete beam, cast in situ | `BB 400x600` |
| Foundation beam | `400x600` |
| Concrete beam or foundation beam, precast | `PB 400x600` |
| Timber column | `HK 200x200` |
| Timber beam | `HB 71x196` |
| Glued laminated beam | `GL 125x400` |
| Timber joists | `HB 71x271 hoh 610`, `SLS 38x235 hoh 610` |
| Precast plank floor (breedplaatvloer) | `BPV 240` |
| Hollow-core floor (kanaalplaatvloer) | `KPV 200` |
| Hollow-core floor with structural topping | `KPV 200 + druklaag 50` |
| Insulated hollow-core floor | `Geïs KPV 200 Rc 3.5` |
| Ribbed floor unit (ribcassettevloer) | in full: `Ribcassettevloer` |
| PS combination floor | in full: `PS-combinatievloer` |
| Concrete floor cast in situ | `TPG 200` |
| Calcium silicate masonry | `KZST 100` |
| Brickwork | `MW 100` |
| Concrete wall | `BW 200` |
| Precast concrete wall | `PBW 200` |
| Timber frame wall | `HSB-WAND 1`, `HSB-WAND 2` |
| Upstand | `Opstort 200x200` |
| Pad foundation | `Poer 200x200` |
| Vertical wind bracing on plan | `WVB S70/7` |
| Sheet material | material, then `D`, the thickness and `mm`: `Multiplex D 18 mm`, `Gipsvezelplaat D 18 mm` |

Watch these three:

- A hollow-core floor with topping is not `Kanaalplaatvloer 260` and not `Kanaalplaat 200, 50 mm druklaag`.
- Do not write joists as `71X171` or `71 X 171`, and do not write centre-to-centre as `h.o.h.`
- Sheet material is not `multiplex 18 mm`, `mplex 18mm` or `multiplex D 18mm`.

Camber (zeeg) is the upward curve a beam is given in advance, so that it ends up straight under load. The course explains [what camber is](/en/academy/constructietekeningen/#les-2).

## Structural plans {#plattegronden}

| Item | Rule |
|---|---|
| Foundation beams | Label above or to the left of the beam |
| Columns | Label at the top right, unless there is no room |
| Non-load-bearing masonry | Not shown on the plan |
| Beams under a system floor, such as a ribbed floor unit or a hollow-core floor | Not dashed |
| Beams under a floor cast in situ or a precast plank floor | Concrete beams dashed, steel beams not |
| Steel beams at 1:100 and 1:50 | Centre line |
| Steel beams at 1:20 | The web as a dashed line |
| Hatching of the existing situation | The edges of the hatching are invisible lines |
| Vertical wind bracing | Dashed line of 0.35 mm with text, for example `WVB S70/7` |

A column label has a sloping leader with a horizontal line. The section above that line stands above the floor. The section below it stands under the floor.

![Column above the floor: HEA200 is above the line of the label.](Kolombovenvloer.png.png)

![Column under the floor: HEA300 is below the line of the label.](Kolomondervloer.png)

![An HEA200 above the floor and an HEA300 under it: both names in one label.](Kolomonderbovenvloer.png)

![System floors: a hollow-core floor (KPV 200) and a ribbed floor unit, each with the top level (bk. -70) and an arrow for the span direction. The two circles give the thickness and the top level of the floor.](Systeemvloeren.png)

![Steel beam at 1:100 and 1:50: the centre line, with the section and the top level (HEA300 bk. -250).](Ligger_hartlijn.png)

![Steel beam at 1:20: on the left the cross-section of the profile, on the right the beam with the web as a dashed line.](Hartlijnstalenligger.png)

![Existing situation on a structural plan: hatched, with no visible edge around the hatching.](Constructieplattegrond-1.png)

## Structural details {#details}

- **Scale:** 1:20. Steel details at 1:10 where needed.
- **Break line:** at 700 mm from the centre of the detail.
- **Level marks:** as text or a label, not as a storey level from the model.
- **Non-load-bearing masonry:** grey (halftone), and only visible in section, as a filled area.
- **Labels:** a label rather than loose text. The label stands next to the wall, floor or roof, not inside it.
- **Leader:** only when it is needed.

![Example of a structural detail: foundation beam on a pile, with the dimensions above and below and the level marks on the right.](Detail2.png)

![Not like this: the label "Poriso stuc D 100" is inside the wall. The label of the ribbed floor unit is right, next to the floor.](Constructiedetail.png)

## Pile plan {#palenplan}

| Item | Rule |
|---|---|
| Pile numbers | Every pile has a number. The series starts at 1 and has no gaps. Number from top left to bottom right. |
| Numbers after the final drawing | Once the construction drawings are final, you no longer change the numbers. |
| Cone penetration tests and borings | All cone penetration tests and borings that were carried out are on the pile plan. |
| Pile toe level | In metres relative to NAP (the Dutch ordnance datum), or relative to a reference point (REF) |
| Boundary between toe levels | A line of its own, named `16_puntniveau` |
| Cut-off level | Given for precast piles and for timber piles with a concrete extension |
| Datum level relative to NAP | Given on the pile plan |
| Dimensions | If the piles are set out by hand, dimension them completely from one origin. |

![A pile with its number: the pile symbol on the foundation beam, with the number 12 next to it.](Paalnummer.png)

A cone penetration test gets a triangle with its number. The triangle shows whether the test was carried out.

![Symbol for a medium or light cone penetration test with local sleeve friction that was carried out: a half-filled triangle, here at test DKM003.](SonderingKleefMeting.png)

![Symbol for a cone penetration test with local sleeve friction that was not carried out: an open triangle, here at test DKM005.](SonderingNietUitgevoerd.png)

In a BIM model three agreements apply to piles:

- Place the pile object at level 0 or on the ground floor.
- Place a pile on a work plane, never on a face of another element.
- Do not mirror or rotate piles. The pile symbol is then no longer right.

What a cone penetration test is, you can read in [Cone penetration tests and soil investigation](/en/wiki/sonderingen-en-grondonderzoek/). The checklist for the pile plan is in the [Checklists per drawing](/en/wiki/checklists-per-tekening/#palenplan).

## Legend {#renvooi}

- Number the entries in the structural legend from low to high.
- Do not renumber. A number that is there stays there.

## Reinforcement drawings {#wapening}

On a reinforcement drawing a small triangle at the bar shows in which layer the bar lies. In the example below four cases are circled:

- **A:** second layer from the bottom, or back;
- **B:** second layer from the top, or front;
- **C:** first layer from the top, or front;
- **D:** first layer from the bottom, or back.

![Reinforcement drawing in plan (abutment, scale 1:20), with the symbols A to D for the layer of a bar circled.](Wapening.png)

![The matching section C-C: the reinforcement in the walls and the base, with the diameter and spacing of each bar.](Wapeningdoorsnede.png)

The checklist for reinforcement drawings is in the [Checklists per drawing](/en/wiki/checklists-per-tekening/#betonwapening).

## Names of views and details in the model {#views}

| What | Rule | Example |
|---|---|---|
| Structural plans | Every word starts with a capital | Constructie Kelder, Constructie Begane Grond, Constructie 1e Verdieping, Constructie Dak, Palenplan |
| Existing and new | After the name | Constructie Begane Grond Bestaand, Constructie Begane Grond Nieuw |
| Structural details | The storey, then a serial number. General details start with X. | -101, 001, 002, 101, 102, 201, 202, X01 |
| Architectural details | V (vertical) or H (horizontal), then a serial number that does not belong to a storey | V01, V02, H01, H02 |

The objects in the model follow the Dutch naming agreements for your BIM modelling program.

## Drawing numbers {#tekeningnummers}

A drawing number starts with an abbreviation for the kind of drawing. Then come a hyphen and a number, such as `PP-21` for a pile plan. The list below is the numbering of one office. It is an example and not a standard. Choose one system within a project and stick to it. Where the drawing number goes in the title block is in the [general rules of the Drawing standard](/wiki/tekeningstandaard/#algemeen) (in Dutch).

### Structure

| Drawing | Abbreviation | Example | Name of the drawing |
|---|---|---|---|
| Pile plan | PP | PP-21 | Palenplan |
| Foundation | FN | FN-21 | Constructie Fundering |
| Foundation, reinforcement | FNW | FNW-21 | Constructie Fundering (wapening) |
| Structural plan | CP | CP-21 | Constructie Begane Grond |
| Structural plan, reinforcement | CPW | CPW-21 | Constructie Begane Grond (wapening) |
| Structural walls | CW | CW-21 | |
| Structural walls, reinforcement | CWW | CWW-21 | |
| Structural details | CDT | CDT-21 | Constructiedetails |
| Reinforcement details | CDW | CDW-21 | Constructiedetails (wapening) |
| Structural sections and elevations | CDS | CDS-21 | Aanzichten Staal |
| Steel shop drawing | CS | CS-21 | Werkplaatstekening Staal |
| Cone penetration test drawing | ST | ST-21 | Sonderingstekening |
| General | CO | CO-21 | |
| Structural calculation | CB | CB-21 | Constructierapport |

### General

| Drawing or document | Abbreviation | Example |
|---|---|---|
| Site plan | SI | SI-21 |
| Drawing issue list | ATZ | ATZ-21 |
| Bill of quantities | AHS | AHS-21 |
| Finishes schedule | AAS | AAS-21 |
| Calculations for the check against the Bbl (in the source: Building Decree calculations) | ABB | ABB-21 |
| Other reports | AR | AR-21 |
| Specification or technical description | AW | AW-21 |
| Nitrogen deposition calculation | SD | SD-21 |

### Architectural

| Drawing | Abbreviation | Example | Name of the drawing |
|---|---|---|---|
| Design booklet | OB | OB-21 | |
| Collection of various architectural drawings | BO | BO-21 | Bouwkundig Overzicht Plattegronden Bestaand/Nieuw |
| Architectural floor plans | BP | BP-21 | Plattegrond 1e Verdieping |
| Architectural elevations and elevation fragments | BG | BG-21 | Gevelaanzichten Bestaand/Nieuw |
| Architectural section | BDS | BDS-21 | |
| Ceiling plan | BPL | BPL-21 | |
| Architectural details | BDT | BDT-21 | Bouwkundige Details |
| Frame schedule | BK | BK-21 | |
| Subdivision drawing | BSP | BSP-21 | |
| Demolition, section | SDS | SDS-21 | |

### Timber frame construction

| Drawing | Abbreviation | Example | Name of the drawing |
|---|---|---|---|
| Sole plate plan | HSP | HSP-21 | Stelregelplan 1e Verdieping |
| Element drawings | the code of the element | WE-01, DE-01, VE-01, SP-01 | Wand 1, Dakelement 1, Vloerelement 1, Spant 1 |
| Sections | HDS | HDS-21 | |
| Overview plan | HP | HP-21 | Overzicht Elementen 4e Verdieping |

A timber frame element gets a code of its own, for example `WE-001(bg)` for a wall element on the ground floor.

### Building services

| Drawing | Abbreviation | Example |
|---|---|---|
| Mechanical services | WP | WP-21 |
| Electrical services | EP | EP-21 |

## Further reading {#verder-lezen}

- [Drawing standard](/wiki/tekeningstandaard/#discipline-constructie) (in Dutch): which structural drawings you make at which stage.
- [Checklists per drawing](/en/wiki/checklists-per-tekening/): what belongs on a pile plan, foundation plan, floor plan or reinforcement drawing.
- [Checking drawings](/en/wiki/tekeningen-controleren/): what to look for in someone else's steel drawings.
- [SFB coding](/en/wiki/sfb-codering/): codes for building elements.
- Course [Reading and making structural drawings](/en/academy/constructietekeningen/), with a [worked example](/en/academy/constructietekeningen/voorbeeld/).
