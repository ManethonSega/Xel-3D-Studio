<picture>
  <source media="(prefers-color-scheme: dark)" srcset="xel-3d-studio/assets/xel-dark.svg">
  <img src="xel-3d-studio/assets/xel.svg" width="64" height="64" alt="Xel">
</picture>

# Xel 3D Studio

**0.32.0 · ChatGPT Desktop for Windows x64**

Describe a product and show Xel what it should look like. Compare alternative shapes, fit the moving parts and see where the resulting CAD diverges from your drawing.

![The Windows workspace showing the ring-driven flower and visual review](docs/screenshots/Fidelity-Flower-studio.png)

## Try a design

1. Select Xel 3D Studio in ChatGPT Desktop and check **About** for version 0.32.0. On first use let the local engine check finish. There is no mandatory extra AI subscription, API key, Xel server or separate CAD installation. ChatGPT usage limits still apply.
2. For multi-view fitting, provide two to four consistent views, dimensions, material and printer volume. Tell Xel which features matter most. For example, try this request.

   > Design a lamp with two curling leaves around a 40 × 12 mm removable LED puck. Keep a clear opening between the tips. Fit the best three surface studies before selecting the base. Compare the finished parts with my drawings and point out anything that still looks wrong.

3. In **Design**, open **Visual review** and **Alternatives**. Green marks the first choice before fitting. Amber marks the other finalists. The assembled choice can differ. Ask for a different construction if it better serves the product.
4. Open **Overlay** to switch views and blend the artwork with the assembled CAD. Turn on **Show differences** for the heatmap. Purple marks unmatched details, including possible lighting effects. Open **Compare views** for individual measurements. Teal shows shared areas, orange marks missing material and blue marks excess. Rectangles identify regions to inspect. **Exterior fit** separately checks the dimensions and aligned projections. Compare the **Studio render** with the artwork for details that silhouettes miss.
5. Ask ChatGPT to critique the render and record the result. A new measured study requires 90/100 plus all mandatory checks. **Review** means a critique is pending. **Rebuild** identifies a missed requirement. An accepted appearance does not establish physical strength or printability.
6. In **Test**, inspect applicable travel, fit and load checks. In **Export**, choose **All plates 3MF** for the print project. Use **Manufacturing ZIP** and **Save As** to keep the parts, references, selected study, comparison and report together.

## Local engine check

Open **Projects** and select the engine status, or open **About** from the workspace. Xel checks its workspace readers, CAD, vision and analysis environment, PrusaSlicer and Blender in the background. **Check again** repeats the check. If a repair fails, read the reported cause, restore the connection or close busy jobs, then select **Retry repair**.

A clean Windows setup downloads about 829 MB, including the [53 pinned runtime packages](native/engines.json) and [two portable applications](native/engines.go). Allow additional disk space for extraction. Older installations without integrity records may need a fresh setup. Xel verifies downloaded archives, checks the installed files against a local inventory and runs startup probes. The executable carries backup copies of the mesh readers. The check covers Xel dependencies. It does not install printers, drivers, optional desktop applications or AI services.

![Local engine checks in the Windows test workspace](docs/screenshots/Workspace-engines.png)

## From a reference to a measurable shape

Give ChatGPT one known dimension, the views you trust and the features that must stay fixed. It supplies Xel a [dimensioned brief](xel-3d-studio/skills/xel-creative/SKILL.md) with reference axes, measured sizes and bounded estimates. Organic shapes can use equations for a curved centreline, two radii, twist and radial wall inset. Xel samples these into editable sections. **Visual review** compares the silhouette and checks chosen lines across the reference. If a gap disappears or an edge moves too far, the landmark fails even when overall overlap looks good.

In the [controlled sleeve test](tests/param_check.py), Xel changed the bulge from 1 to 5 mm while preserving the 60 mm height and 11 mm rim radius. The assembled outline reached 98.9% overlap with both landmarks in tolerance. One rejected change exceeded its dimensional bounds. [See the alternatives](docs/screenshots/Direction-Formula-Choices.png). This simple drawing supplies scale and orientation. A single photograph cannot establish hidden depth, wall thickness or mechanical fit.

![Sleeve reference, CAD and measured edge positions](docs/screenshots/Direction-Formula-Fit.png)

## Run 27 results

Each brief uses the same local fitting process. ChatGPT defines dimensions and visible features. Xel builds 12 initial candidates, refines three and attempts to assemble three finalists. It compares the resulting CAD with the same references. You can inspect the selected dimensions in **Fitted.json** inside the manufacturing ZIP.

The first five trials reuse the original artwork and the separate elevation sketches. The last three use two new simple drawings each. These drawings test the mechanism and shape workflow, with less detail than the original artwork. Select a product to see its Windows workspace. Select the first percentage for the original comparison or the state for the heatmap. Candidate numbers show how the choice changed after assembly.

| Product | Primary overlap / target | Second view / target | Study → fitted | State | Review |
| --- | --- | --- | --- | --- | --- |
| [Ember lamp](docs/screenshots/Fidelity-Lamp-studio.png) | [94.0% / 95%](docs/screenshots/Fidelity-Lamp-Visual.png) | 53.8% / 55% | 18 → 9 | [Rebuild](docs/screenshots/Fidelity-Lamp-heatmap.png) | The two curls read clearly. The central veins and the side opening need work. |
| [Coast 130](docs/screenshots/Fidelity-Coast-studio.png) | [75.5% / 93%](docs/screenshots/Fidelity-Coast-Visual.png) | 59.8% / 55% | 8 → 8 | [Rebuild](docs/screenshots/Fidelity-Coast-heatmap.png) | The access path must stay open. The canopy and chassis still look heavier than the drawing. |
| [Prism jar](docs/screenshots/Fidelity-Iris-studio.png) | [90.8% / 95%](docs/screenshots/Fidelity-Iris-Visual.png) | 91.2% / 55% | 16 → 14 | [Rebuild](docs/screenshots/Fidelity-Iris-heatmap.png) | The vessel has facets. The upper drive still conceals the blades. |
| [Ratchet driver](docs/screenshots/Fidelity-Driver-studio.png) | [86.9% / 95%](docs/screenshots/Fidelity-Driver-Visual.png) | 89.7% / 55% | 16 → 14 | [Rebuild](docs/screenshots/Fidelity-Driver-heatmap.png) | The collar and shaft are visible. The selector and sculpted facets remain understated. |
| [Open clock](docs/screenshots/Fidelity-Clock-studio.png) | [52.4% / 90%](docs/screenshots/Fidelity-Clock-Visual.png) | 30.6% / 55% | 13 → 6 | [Rebuild](docs/screenshots/Fidelity-Clock-heatmap.png) | The central gear train fills too much of the open dial. |
| [Cartridge sharpener](docs/screenshots/Fidelity-Sharpener-studio.png) | [96.3% / 85%](docs/screenshots/Fidelity-Sharpener-Visual.png) | 95.8% / 85% | 13 → 13 | [Review](docs/screenshots/Fidelity-Sharpener-heatmap.png) | Shavings cavity and removable fit gauge. A metal cutter is still required. |
| [Folding headphone stand](docs/screenshots/Fidelity-Stand-studio.png) | [88.8% / 85%](docs/screenshots/Fidelity-Stand-Visual.png) | 99.5% / 85% | 14 → 13 | [Review](docs/screenshots/Fidelity-Stand-heatmap.png) | The arm folds 89°. Retention and loaded stability need a physical test. |
| [Ring-driven flower](docs/screenshots/Fidelity-Flower-studio.png) | [86.5% / 85%](docs/screenshots/Fidelity-Flower-Visual.png) | 99.5% / 85% | 15 → 10 | [Review](docs/screenshots/Fidelity-Flower-heatmap.png) | A 17° ring movement turns all five petals by 51.08°. Test friction and pin retention before use. |

Assembly changed the preferred candidate in six of eight trials. Each original brief varied two controls. That lets Xel adjust a grip or an arch, but it cannot relocate a gear train when the brief only permits changes to rim radii. To change the layout, ask ChatGPT to revise the brief and compare the new build with the same drawings. The percentages measure silhouette overlap in each view. They are separate from the artistic review score.

Compared with [Run 26](https://github.com/ManethonSega/Xel-3D-Studio/blob/41ca56ea63ed38b7f4f22b69bcf0c30490dc71d9/README.md), the lamp gained 6.5 percentage points in the primary view but lost 2.0 in the second. The car stayed at 75.5%. The jar, driver and clock gained 0.8, 0.9 and 1.1 points. These are raw overlap differences. The primary targets increased for all five designs.

In a separate Linux experiment, ChatGPT proposed changes to the lamp's width, tilt, lateral position, level and height. Four of 30 candidates extended outside the reference. The fitted result measured 93.9% and 54.7%. It still missed both targets. The Windows table above retains the original two-control test.

The Windows driver test rejected one grip because its mesh volume differed from the solid. Xel retained the reason and evaluated other candidates. The driver measured 86.9% on Windows and 88.0% in local development. This table uses the Windows measurements.

**Artistic acceptance remains open.** The five original designs still miss the requested visual standard. A successful export or an accurate outline can hide a missing feature. The new sketches can advance to review without proving that the printed mechanisms work.

![The Windows overlay compares an actual assembly with the reference](docs/screenshots/Fidelity-Lamp-heatmap.png)

A [four-view calibration check](tests/calibration_check.py) starts from a known rectangular object with deliberately incorrect dimensions. Xel applies the supplied correction, searches 24 proposals and six refinements, assembles three, and tests both the camera and scoring. The clock test submits a deliberately excessive rating to verify rejection. These are software controls. No test score stands in for a person's design approval.

[All 24 capabilities and limits](CHANGELOG.md#run-27) · [Five original test briefs](tests/fidelity_check.py) · [Three new client briefs](tests/new_briefs.py) · [Camera and surface controls](tests/fit_units.py)

## Organic surfaces and rendering

Ask for a Blender studio render, a curved loft or a signed distance field (SDF) blend in chat. The startup check includes a verified 398 MB [Blender 4.5.18 LTS](https://download.blender.org/release/Blender4.5/) package for Windows x64. It runs locally in the background. No additional AI subscription, API key or separate viewer is required.

Blender interpolates curved sections and blends overlapping spheres. CadQuery and Open CASCADE build the solid and cut the precise mechanical features. Leave clearance around moving parts and use CAD for mating surfaces. The field is an approximation. It works best with connected sections such as a tool grip. [Geometry limits, scorecard, sample request and libfive comparison](CHANGELOG.md#run-24)

The interactive model remains in the workspace. The **Studio render** is a still of the saved pose made with Blender Cycles. The manufacturing ZIP includes **Studio.png**. Its checksum and the STEP checksum appear together in **Report.json**.

## Print preparation

Xel checks the saved assembly and any requested print trials. **Review the layers in your slicer.** Check bridges, overhangs and removal access before choosing ordinary supports or breakaway fins.

Select eligible parts and mark keep-out areas around threads, joints and show surfaces. Use [Breakaway fins](docs/screenshots/Match-Clock-fins.png) to edit the neck, spacing and XY positions. Record a clean release only after printing a sample with the same printer, material, nozzle and layer height.

Choose **Export → All plates 3MF**. Open the file **as a project** in OrcaSlicer and retain its layout. Check the bed size, material for each plate and your printer settings before slicing. Mesh-only importers can lose plate assignments. Xel uses PrusaSlicer for internal trial slices. OrcaSlicer is optional.

The manufacturing ZIP includes one production project, **Plates/Xel.3mf**, with modeled breakaway fins on the affected plates. The STEP and individual STL parts stay clean. In the layout editor **All plates ZIP** contains one **Xel.3mf** and the manifest. **Reprint** intentionally exports only the selected replacement. Rebuild an older saved revision to get the new format. The old archive stays unchanged.

[Six plates in the layout editor](docs/screenshots/Export-six.png) · [Project format and checks](CHANGELOG.md#0310)

For the older six-fin lamp example see [Run 23](CHANGELOG.md#run-23). Those contacts apply to that earlier shade.

## Verification and further reading

[Windows checks](https://github.com/ManethonSega/Xel-3D-Studio/actions/runs/52863617214) · [Tested code](https://github.com/ManethonSega/Xel-3D-Studio/commit/41ca56ea63ed38b7f4f22b69bcf0c30490dc71d9) · [Release history](CHANGELOG.md)

Independent Linux checks reopened 74 STEP files, matched the 66 assembly solids to the individual parts and read all eight print projects with lib3mf. OrcaSlicer retained 14 build plates across the eight projects. The Windows motion tests sampled 121 positions each for the stand and flower.

All 51 Windows jobs passed. The suite exercised the packaged executable and Microsoft Edge in a simulated ChatGPT host. The eight product tests check that missing requirements stay visible. A signed-in ChatGPT Desktop session and physical prints remain unverified.

Independent checks reopened 74 STEP files, confirmed 66 assembly solids, and verified eight all-plate 3MF projects. OrcaSlicer on Linux retained all 14 plate assignments in the round trip. This checks packaging. Inspect the layers and supports for your printer.

Xel adapts [Open3DBuilds](https://github.com/limin112/Open3DBuilds/tree/1086cc4c4dc6f7a3936d0eb2235c5d1f3f8c191e). Copyright 2026 The Open3DBuilds contributors. See the [Apache 2.0 license](editor/open3d/LICENSE), [NOTICE](editor/open3d/NOTICE), [third-party credits](editor/open3d/THIRD_PARTY_NOTICES.md), [Go license](xel-3d-studio/GO-LICENSE.txt) and [engine details](CHANGELOG.md#integration-strategy). The packaged notices are available under **About**.
