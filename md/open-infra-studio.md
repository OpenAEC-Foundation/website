# Open Infra Studio

> Open-source GIS and civil design plugin for Open CAD Studio. Sets the project location and coordinate system, then brings aerial photos, WMS/TMS underlays, WFS vector data, OpenStreetMap and Dutch base data from PDOK into the DWG. BGT, the cadastral map (BRK) and KLIC deliveries (IMKL 2.0) land on NLCS 5.02 layers with their source attributes as object data, through the official NLCS-BGT 5.0 mapping, and a drawing sheet with title block, legend, north arrow, scale bar and RD crosses is generated around the import area.

**Status:** beta
**License:** GPL-3.0-only
**Platforms:** Windows, Linux, macOS
**Category:** GIS
**Current version:** v2026.53.4 (2027-01-01)
**Tool ID:** `open-infra-studio`
**GitHub repo:** `OpenAEC-Foundation/Open-Infra-Studio`

## Live stats

- Stars: **48**
- Commits: **2734**
- Forks: **16**
- Open issues: **72**
- Releases: **33**
- Total downloads: **10,721**
- Downloads by platform: Windows (8228), Other (1369), Archive (1124)

## Key features

- Project location by clicking the map or searching an address, place, parcel or coordinate pair (PDOK Locatieserver and Nominatim), stored in the drawing
- Aerial photos and maps as WMS/TMS underlays, with 19 server presets for the Netherlands, Flanders and worldwide plus your own servers
- WFS vector data with a chosen label attribute, colour and clipping to the import area
- OpenStreetMap themes worldwide: buildings, roads, rail, water, civil structures, land use, cables and pipelines, fences, house numbers
- PDOK in one click: aerial photo, cadastral map, AHN, BAG, parcels, NWB road sections, hectometre markers, ProRail tracks, waterways
- BGT: 42 PDOK collections, current objects only, mapped with the official NLCS-BGT 5.0 mapping (719 rules)
- Cadastral map (BRK): parcel boundaries and parcel numbers at their BRK rotation
- KLIC deliveries (the Kadaster zip or the area-information XML): 13 IMKL 2.0 themes, cables and pipes labelled per network operator with diameter and material
- NLCS 5.02 built in: 3,659 objects, 543 linetypes, 256 colours, layer styles per drawing status
- Object data: every entity keeps its source attributes
- NLCS drawing sheet: frame, title block with data sources, legend of the layers used, north arrow, scale bar and RD crosses, A3 to A0 chosen automatically
- 14 built-in coordinate systems, automatic UTM worldwide, any EPSG code
- Civil design: survey points, TIN, clothoid alignments and rail with cant and turnouts, corridors with junctions, grading with exact volumes
- Sewer design: manholes and pipes with invert levels, length profile, checks and export to GWSW-OroX and CSV
- Plan production: sheet sets along an alignment, every sheet as PDF, labels that follow their source
- Terrain with its aerial or satellite photo anywhere in the world, and terrain from point clouds (LAS, LAZ, COPC, E57, PLY, PTS, XYZ)
- Regional profiles for the Netherlands, the United States and International; 94 parametric NLCS objects; Dutch spatial plans
- LandXML 1.2 and IFC 4.3 export; import of QGIS server connections
- 35 GIS commands for the ribbon, scripts and automation
- [Find the Open Infra Studio release for your version of Open CAD Studio](https://open-aec.com/en/open-infra-studio/#versies)

## Tech stack

`Rust` · `egui` · `proj4rs`

## When to use this

Starting an infrastructure or civil drawing from the existing situation: the project location, aerial photos and maps as underlays, and the Dutch base registers (BGT, cadastre, KLIC) on NLCS layers with a finished drawing sheet. Outside the Netherlands, WMS, WFS, OpenStreetMap and any coordinate system. Conversion to RD New uses the 7-parameter transformation (about 0.2 m from RDNAPTRANS), so use data already supplied in RD for setting out. On macOS the ribbon buttons and commands work but the workbench window does not yet.

## Standards & integration

- NLCS 5.02
- BGT
- BRK
- KLIC / IMKL 2.0
- WMS
- WFS
- OGC API Features
- EPSG:28992
- DWG

## Download & links

- Product page: https://open-aec.com/open-infra-studio/
- GitHub repo: https://github.com/OpenAEC-Foundation/Open-Infra-Studio
- Latest release: https://github.com/OpenAEC-Foundation/Open-Infra-Studio/releases/tag/v2026.53.4

## Direct downloads (most popular)

- [Windows · open-infra-civiel-windows-x86_64.zip](https://github.com/OpenAEC-Foundation/Open-Infra-Studio/releases/download/v2026.49.0/open-infra-civiel-windows-x86_64.zip) (v2026.49.0 — 11.8 MB)
- [Windows · openaec.open-infra-windows-x86_64.dll](https://github.com/OpenAEC-Foundation/Open-Infra-Studio/releases/download/v2026.49.0/openaec.open-infra-windows-x86_64.dll) (v2026.49.0 — 35.6 MB)
- [Windows · open-infra-civiel-windows-x86_64.zip](https://github.com/OpenAEC-Foundation/Open-Infra-Studio/releases/download/v2026.48.0/open-infra-civiel-windows-x86_64.zip) (v2026.48.0 — 11.6 MB)
- [Windows · openaec.open-infra-windows-x86_64.dll](https://github.com/OpenAEC-Foundation/Open-Infra-Studio/releases/download/v2026.48.0/openaec.open-infra-windows-x86_64.dll) (v2026.48.0 — 35.3 MB)
- [Windows · openaec.open-infra-windows-x86_64.dll](https://github.com/OpenAEC-Foundation/Open-Infra-Studio/releases/download/v2026.47.0/openaec.open-infra-windows-x86_64.dll) (v2026.47.0 — 34.8 MB)
- [Windows · open-infra-civiel-windows-x86_64.zip](https://github.com/OpenAEC-Foundation/Open-Infra-Studio/releases/download/v2026.47.0/open-infra-civiel-windows-x86_64.zip) (v2026.47.0 — 11.8 MB)
- [Windows · open-infra-civiel-windows-x86_64.zip](https://github.com/OpenAEC-Foundation/Open-Infra-Studio/releases/download/v2026.51.1/open-infra-civiel-windows-x86_64.zip) (v2026.51.1 — 14.3 MB)
- [Windows · openaec.open-infra-windows-x86_64.dll](https://github.com/OpenAEC-Foundation/Open-Infra-Studio/releases/download/v2026.46.0/openaec.open-infra-windows-x86_64.dll) (v2026.46.0 — 34.1 MB)

---

Part of the [OpenAEC Foundation](https://open-aec.com/) ecosystem — open-source software for buildings, civil infrastructure (GWW) and civil engineering.
