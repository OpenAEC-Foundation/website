# Open 3D Viewer

> Viewer for the 3D models that architects, engineers and builders exchange: SketchUp, Tekla Structures, Revit, IFC, glTF, OBJ, STL, PLY, CityJSON, LandXML and DWG/DXF. Measure, section, explode and save as IFC 4, as a desktop app and in the browser.

**Status:** beta
**License:** LGPL-3.0-or-later
**Platforms:** Windows, macOS, Linux, Web
**Category:** BIM Viewer
**Current version:** v2026.53.4 (2026-12-28)
**Tool ID:** `open-3d-viewer`
**GitHub repo:** `OpenAEC-Foundation/open-3d-viewer`

## Live stats

- Stars: **0**
- Commits: **0**
- Forks: **0**
- Open issues: **0**
- Releases: **32**
- Total downloads: **6,615**
- Downloads by platform: Windows (4080), Linux (AppImage) (684), Archive (605), macOS (516), Linux (deb) (288), Other (261), Linux (rpm) (178), Linux (snap) (3)

## Key features

- Opens SketchUp (.skp, version 3 and later), Tekla Structures (.db1, beta), glTF/GLB, OBJ, STL, PLY, CityJSON/CityJSONSeq, LandXML TIN terrain and DWG/DXF model-space faces, on the desktop and in the browser
- Opens IFC and Revit (.rvt, .rfa) in the desktop app, with levels, grids, rooms, saved views and schedules
- Revit schedules as a table; a row selects its elements
- Several models at once, each with its own visibility toggle
- Measure distances, angles, areas and polygons
- Section box and section plane with filled cuts
- Exploded view per storey or per element
- Save as IFC 4 (IfcTriangulatedFaceSet, storeys, classes, properties, materials)
- OpenAEC Blueprint window: ribbon, File page, explorer, properties, five themes, Dutch and English, own shortcuts
- MCP server open-3d-viewer-mcp for AI agents, local on 127.0.0.1 with a token
- Signed installers for Windows, macOS and Linux

## Tech stack

`Rust` · `iced` · `wgpu` · `WebGPU` · `WebAssembly`

## When to use this

Opening a model you were sent (SketchUp, Tekla, Revit, IFC) without the program it was made in, measuring or sectioning it, or saving it as IFC 4.

## Standards & integration

- IFC 4 (export)
- IFC (import, desktop app)
- glTF
- CityJSON
- LandXML
- MCP

## Download & links

- Product page: https://open-aec.com/open-3d-viewer/
- Live demo: https://open-3d-viewer.open-aec.com/
- GitHub repo: https://github.com/OpenAEC-Foundation/open-3d-viewer
- Latest release: https://github.com/OpenAEC-Foundation/open-bim-suite/releases/tag/v2026.53.4

## Direct downloads (current release)

- [Linux (rpm), Open BIM Suite · open-3d-viewer_2026.53.4_aarch64.rpm](https://github.com/OpenAEC-Foundation/open-bim-suite/releases/download/v2026.53.4/open-3d-viewer_2026.53.4_aarch64.rpm) (v2026.53.4 — 130.7 MB)
- [Linux (AppImage), Open BIM Suite · open-3d-viewer_2026.53.4_amd64.AppImage](https://github.com/OpenAEC-Foundation/open-bim-suite/releases/download/v2026.53.4/open-3d-viewer_2026.53.4_amd64.AppImage) (v2026.53.4 — 130 MB)
- [Linux (deb), Open BIM Suite · open-3d-viewer_2026.53.4_amd64.deb](https://github.com/OpenAEC-Foundation/open-bim-suite/releases/download/v2026.53.4/open-3d-viewer_2026.53.4_amd64.deb) (v2026.53.4 — 99.3 MB)
- [Linux (AppImage), Open BIM Suite · open-3d-viewer_2026.53.4_arm64.AppImage](https://github.com/OpenAEC-Foundation/open-bim-suite/releases/download/v2026.53.4/open-3d-viewer_2026.53.4_arm64.AppImage) (v2026.53.4 — 120.3 MB)
- [Linux (deb), Open BIM Suite · open-3d-viewer_2026.53.4_arm64.deb](https://github.com/OpenAEC-Foundation/open-bim-suite/releases/download/v2026.53.4/open-3d-viewer_2026.53.4_arm64.deb) (v2026.53.4 — 91.7 MB)
- [Archive, Open BIM Suite · open-3d-viewer_2026.53.4_linux-arm64.tar.gz](https://github.com/OpenAEC-Foundation/open-bim-suite/releases/download/v2026.53.4/open-3d-viewer_2026.53.4_linux-arm64.tar.gz) (v2026.53.4 — 131 MB)
- [Archive, Open BIM Suite · open-3d-viewer_2026.53.4_linux-x64.tar.gz](https://github.com/OpenAEC-Foundation/open-bim-suite/releases/download/v2026.53.4/open-3d-viewer_2026.53.4_linux-x64.tar.gz) (v2026.53.4 — 141.6 MB)
- [macOS, Open BIM Suite · open-3d-viewer_2026.53.4_macos-universal.dmg](https://github.com/OpenAEC-Foundation/open-bim-suite/releases/download/v2026.53.4/open-3d-viewer_2026.53.4_macos-universal.dmg) (v2026.53.4 — 288.7 MB)
- [Windows, Open BIM Suite · open-3d-viewer_2026.53.4_windows-x64.zip](https://github.com/OpenAEC-Foundation/open-bim-suite/releases/download/v2026.53.4/open-3d-viewer_2026.53.4_windows-x64.zip) (v2026.53.4 — 148.4 MB)
- [Windows, Open BIM Suite · open-3d-viewer_2026.53.4_x64-setup.exe](https://github.com/OpenAEC-Foundation/open-bim-suite/releases/download/v2026.53.4/open-3d-viewer_2026.53.4_x64-setup.exe) (v2026.53.4 — 115.9 MB)
- [Linux (rpm), Open BIM Suite · open-3d-viewer_2026.53.4_x86_64.rpm](https://github.com/OpenAEC-Foundation/open-bim-suite/releases/download/v2026.53.4/open-3d-viewer_2026.53.4_x86_64.rpm) (v2026.53.4 — 140.7 MB)
- [Windows, Open 3D Viewer · open-bim-viewer_2026.53.4_x64-setup.exe](https://github.com/OpenAEC-Foundation/open-bim-suite/releases/download/v2026.53.4/open-bim-viewer_2026.53.4_x64-setup.exe) (v2026.53.4 — 93.4 MB)

---

Part of the [OpenAEC Foundation](https://open-aec.com/) ecosystem — open-source software for buildings, civil infrastructure (GWW) and civil engineering.
