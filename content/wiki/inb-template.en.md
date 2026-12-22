---
title: INB template
description: The INB template is an open IFC template for Dutch construction, with building elements and NEN 47 hatches. What is in it and how do you start?
---

INB stands for **I**FC **N**ederlandse **B**ouw (IFC Dutch construction). The INB template is an IFC file with which you start a Dutch building project, with a small library of materials, building elements, hatches and drawings. You then do not have to make those yourself.

The template is open source and still in development. See it as a good start and not as an adopted standard. You can find it on [GitHub, OpenAEC-Foundation/inb-template](https://github.com/OpenAEC-Foundation/inb-template).

## What is the template for {#waarvoor}

IFC is the open standard for storing and exchanging building models. Most BIM modelling programs keep a model in a file format of their own and then export to IFC. It can also be done the other way round: you work directly in the IFC file.

You do that with [Bonsai](https://bonsaibim.org/), formerly BlenderBIM. Bonsai is an open-source BIM program that you install as an extension in the open-source 3D program Blender. An empty project in Bonsai has no Dutch wall types, hatches or title blocks. The INB template supplies them. It is meant for architecture and for structures.

## What is in it {#inhoud}

You can see most parts together on the drawing `ALG_00_totaaloverzicht` (general overview). The numbers are an indication: the template is growing.

- More than 120 materials, hatches and fill areas, based on NEN 47.
- More than 20 styles (`IfcStyles`) for how materials look in 3D.
- More than 40 basic wall types (`IfcWallType`).
- More than 30 basic slab types (`IfcSlabType`).
- More than 15 basic column types (`IfcColumnType`).
- More than 15 basic beam types (`IfcBeamType`).
- More than 20 drawings that have already been set up.
- More than 40 line types and text sizes, which you can combine into new types.
- Two example sheets with title blocks to choose from.

The repository also has IFC files with classifications, including NL-SfB. What those codes mean is explained in [NL-SfB coding](/en/wiki/sfb-codering/).

![Column types and beam types in the template.](IfcColum_and_Beam_Types.png)

![Slab types in the template.](IfcSlabTypes.png)

![Wall types in the template.](IfcWallTypes1.png)

### Hatches {#arceringen}

You use a hatch in two ways: as the material of an element, or as a separate fill area on a drawing. Both are already in the template. So you only choose the hatch you need. What each hatch means is in the [Drawing standard](/wiki/tekeningstandaard/#arceringen) (in Dutch).

![Hatches according to NEN 47 in the template.](Arceringen_NEN47.png)

![The same hatches with a background colour.](Arceringen_kleur.png)

## Names {#namen}

- What is English in Bonsai by default stays English.
- Typically Dutch parts and materials keep their Dutch name. This avoids translations that nobody understands.
- Materials follow the Dutch method name, characteristic, application (NAA.K.T.).

The template is first of all for Dutch construction. Translating everything into English is therefore not a goal.

## Getting started {#aan-de-slag}

1. Install Blender and Bonsai. Follow the [Bonsai documentation](https://docs.bonsaibim.org/) and start with the stable version.
2. Check that the default settings of Blender are right.
3. Download the template from [GitHub](https://github.com/OpenAEC-Foundation/inb-template). Take the file `INB-Template` with the highest version number and open it in Bonsai.
4. Look at the drawing `ALG_00_totaaloverzicht`. Then you know what is already there.
5. Do you not know how to make something? See how it was done in the examples and drawings of the template.

### Making a sheet {#blad-maken}

1. Create a sheet and choose the size.
2. Add the drawings.
3. Open the sheet once in [Inkscape](https://inkscape.org/), an open-source program for SVG files. Put the drawings in place there and fill in the title block.

## Example {#voorbeeld}


The folder `03_user example projects` of the repository has more examples, such as a building part in cross-laminated timber, a steel structure and a timber frame element.

## Help and taking part {#hulp}

- For questions about Bonsai: the [OSArch forum](https://community.osarch.org/) and the [OSArch chat](https://osarch.org/chat/).
- For beginners: the videos on the YouTube channel [IfcArchitect](https://www.youtube.com/@IfcArchitect). Some show an older version of the screen, but the principles have stayed the same.
- For mistakes and wishes in the template: an issue in the [repository](https://github.com/OpenAEC-Foundation/inb-template/issues). Anyone can propose an improvement.

## Further reading {#verder-lezen}

- [NL-SfB coding](/en/wiki/sfb-codering/)
- [Drawing standard](/wiki/tekeningstandaard/) (in Dutch)
- [GIS](/en/wiki/gis/)
