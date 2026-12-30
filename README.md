<picture>
  <source media="(prefers-color-scheme: dark)" srcset="xel-3d-studio/assets/xel-dark.svg">
  <img src="xel-3d-studio/assets/xel.svg" width="64" height="64" alt="Xel">
</picture>

# Xel 3D Studio

**0.31.0 · ChatGPT Desktop for Windows x64**

Describe a product and show Xel what it should look like. Compare alternative shapes, fit the moving parts and see where the resulting CAD diverges from your drawing.

![The Windows workspace showing the lamp, its drawing and the visual review](docs/screenshots/Direction-Lamp-view.png)

## Try a design

1. Select Xel 3D Studio in ChatGPT Desktop and check **About** for version 0.31.0. On first use let the local engine check finish. There is no mandatory extra AI subscription, API key, Xel server or separate CAD installation. ChatGPT usage limits still apply.
2. Provide a sketch or two consistent views, dimensions, material and printer volume. Tell Xel which features matter most. For example, try this request.

   > Design a lamp with two curling leaves around a 40 × 12 mm removable LED puck. Keep a clear opening between the tips. Show three different constructions before fitting the base. Compare the finished parts with my drawings and point out anything that still looks wrong.

3. In **Design**, open **Visual review** and **Alternatives**. The green border identifies the selected study. Ask for a different construction if it better serves the product.
4. Open **Compare views**. Teal shows shared areas, orange marks missing material and blue marks excess. Rectangles identify regions to inspect. **Exterior fit** separately checks the dimensions and aligned projections. Compare the **Studio render** with the artwork for details that silhouettes miss.
5. Ask ChatGPT to critique the render and record the result. **Review** means a critique is pending. **Rebuild** identifies a missed requirement. An accepted appearance does not establish physical strength or printability.
6. In **Test**, inspect applicable travel, fit and load checks. In **Export**, choose **All plates 3MF** for the print project. Use **Manufacturing ZIP** and **Save As** to keep the parts, references, selected study, comparison and report together.

## Local engine check

Open **Projects** and select the engine status, or open **About** from the workspace. Xel checks its workspace readers, CAD and analysis environment, PrusaSlicer and Blender in the background. **Check again** repeats the check. If a repair fails, read the reported cause, restore the connection or close busy jobs, then select **Retry repair**.

A clean Windows setup downloads about 775 MB, including the [47 pinned runtime packages](native/engines.json) and [two portable applications](native/engines.go). Allow additional disk space for extraction. Older installations without integrity records may need a fresh setup. Xel verifies downloaded archives, checks the installed files against a local inventory and runs startup probes. The executable carries backup copies of the mesh readers. The check covers Xel dependencies. It does not install printers, drivers, optional desktop applications or AI services.

![Local engine checks in the Windows test workspace](docs/screenshots/Workspace-engines.png)

## From a reference to a measurable shape

Give ChatGPT one known dimension, the views you trust and the features that must stay fixed. It supplies Xel a [dimensioned brief](xel-3d-studio/skills/xel-creative/SKILL.md) with reference axes, measured sizes and bounded estimates. Organic shapes can use equations for a curved centreline, two radii, twist and radial wall inset. Xel samples these into editable sections. **Visual review** compares the silhouette and checks chosen lines across the reference. If a gap disappears or an edge moves too far, the landmark fails even when overall overlap looks good.

In the [controlled sleeve test](tests/param_check.py), Xel changed the bulge from 1 to 5 mm while preserving the 60 mm height and 11 mm rim radius. The assembled outline reached 98.9% overlap with both landmarks in tolerance. One rejected change exceeded its dimensional bounds. [See the alternatives](docs/screenshots/Direction-Formula-Choices.png). This simple drawing supplies scale and orientation. A single photograph cannot establish hidden depth, wall thickness or mechanical fit.

![Sleeve reference, CAD and measured edge positions](docs/screenshots/Direction-Formula-Fit.png)

## Eight Windows trials

Open a product for its Windows workspace, the first percentage for the comparison sheet, or the choice for the alternatives. Each view shows **measured overlap / required overlap**. A local region can fail even when the overall percentage passes.

| Product (parts) | Primary view | Second view | Choice | Before critique |
| --- | --- | --- | --- | --- |
| [Ember lamp (2)](docs/screenshots/Direction-Lamp-view.png) | [87.5% / 90%](docs/screenshots/Direction-Lamp-visual.png) | 55.8% / 55% | [1 of 3](docs/screenshots/Direction-Lamp-choices.png) | Rebuild |
| [Coast 130 (24)](docs/screenshots/Direction-Coast-view.png) | [75.5% / 88%](docs/screenshots/Direction-Coast-visual.png) | 60.2% / 55% | [2 of 3](docs/screenshots/Direction-Coast-choices.png) | Rebuild |
| [Prism iris jar (13)](docs/screenshots/Direction-Iris-view.png) | [90.0% / 92%](docs/screenshots/Direction-Iris-visual.png) | 90.7% / 55% | [1 of 3](docs/screenshots/Direction-Iris-choices.png) | Rebuild |
| [Ratchet driver (6)](docs/screenshots/Direction-Driver-view.png) | [86.0% / 88%](docs/screenshots/Direction-Driver-visual.png) | 89.2% / 55% | [3 of 3](docs/screenshots/Direction-Driver-choices.png) | Rebuild |
| [Open clock (9)](docs/screenshots/Direction-Clock-view.png) | [51.3% / 85%](docs/screenshots/Direction-Clock-visual.png) | 30.4% / 55% | [1 of 3](docs/screenshots/Direction-Clock-choices.png) | Rebuild |
| [Self-centering vise (9)](docs/screenshots/Direction-Vise-view.png) | [88.2% / 70%](docs/screenshots/Direction-Vise-visual.png) | 98.8% / 80% | [1 of 3](docs/screenshots/Direction-Vise-choices.png) | Review |
| [Planetary winch (14)](docs/screenshots/Direction-Winch-view.png) | [63.2% / 60%](docs/screenshots/Direction-Winch-visual.png) | 99.4% / 85% | [1 of 3](docs/screenshots/Direction-Winch-choices.png) | Review |
| [Cable guide (1)](docs/screenshots/Direction-Guide-view.png) | [91.8% / 85%](docs/screenshots/Direction-Guide-visual.png) | 92.4% / 80% | [1 of 3](docs/screenshots/Direction-Guide-choices.png) | Review |

**Five designs need another revision.** All five original artworks missed their primary targets. The fluted driver passed the exterior study, then fell short once its mechanism was fitted. The iris jar illustrates the limitation of outline matching. The shell follows the reference closely but the cover hides the iris. The vise, winch and cable guide cleared simpler diagram checks and entered review. None received automatic visual approval.

![The iris comparison shows the raised lid and hidden blades despite a close outline](docs/screenshots/Direction-Iris-visual.png)

**Separate lamp experiment.** I used the same reference files and adjusted the scale and tilt of the projected sections. Xel selected one of six variants. The main view rose from 87.5% to 94.3% and all three landmarks passed. The second view fell from 55.8% to 52.9%. It is a coarse polygon sketch, so a better second drawing would help resolve the disagreement. The [actual render](docs/screenshots/Lamp-render.png) still lacks the fine leaf veins. Xel kept **Rebuild**. This additional experiment used the Linux development harness.

![Two views of the rebuilt lamp with three measured scan lines](docs/screenshots/Lamp-landmarks.png)

The seven returning trials use existing functional briefs. The new cable guide tests a curved passage with variable wall thickness. Product dimensions and alternatives live in [test inputs](tests/direction_check.py). The [comparison engine](native/direction.py) and [surface tools](native/surfaces.py) receive the geometry and criteria without choosing a product by name. ChatGPT proposes constructions and critiques the result. Xel builds, ranks, fits and checks them locally.

[All twenty capabilities, scoring method and critique of each design](CHANGELOG.md#run-26) · [Earlier exterior studies](CHANGELOG.md#run-25)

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

[Windows checks](https://github.com/ManethonSega/Xel-3D-Studio/actions/runs/52793020520) · [Tested code](https://github.com/ManethonSega/Xel-3D-Studio/commit/fc9b4a06c2204a20c8f3cf87b96748779d3a31a2) · [Release history](CHANGELOG.md)

Independent readers reopened 86 STEP files and eight production 3MF projects from the Windows run. OrcaSlicer 2.5.5 on Linux retained all 16 plates and their part assignments after export and reimport. A separate 24-plate job also retained its assignments. The five-plate iris trial sliced all five plates with a test profile. **Plate 4 has a floating-region warning on Body.** Check orientation and support before printing.

All 43 Windows jobs passed. The Windows suite exercises the packaged executable and Microsoft Edge in a simulated ChatGPT host. The eight product tests check that failed visual requirements are reported. They do not imply that every design passed visual review. Signed-in ChatGPT Desktop and physical prints remain unverified.

Xel adapts [Open3DBuilds](https://github.com/limin112/Open3DBuilds/tree/1086cc4c4dc6f7a3936d0eb2235c5d1f3f8c191e). Copyright 2026 The Open3DBuilds contributors. See the [Apache 2.0 license](editor/open3d/LICENSE), [NOTICE](editor/open3d/NOTICE), [third-party credits](editor/open3d/THIRD_PARTY_NOTICES.md), [Go license](xel-3d-studio/GO-LICENSE.txt) and [engine details](CHANGELOG.md#integration-strategy). The packaged notices are available under **About**.
