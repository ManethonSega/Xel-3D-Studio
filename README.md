<picture>
  <source media="(prefers-color-scheme: dark)" srcset="xel-3d-studio/assets/xel-dark.svg">
  <img src="xel-3d-studio/assets/xel.svg" width="64" height="64" alt="Xel">
</picture>

# Xel 3D Studio

**0.33.0 · ChatGPT Desktop for Windows x64**

Describe a product and show Xel what it should look like. Compare alternative shapes, fit the moving parts and see where the resulting CAD diverges from your drawing.

![The Windows workspace showing the ring-driven flower and visual review](docs/screenshots/Run28-Flower-studio.png)

## Try a design

1. Select Xel 3D Studio in ChatGPT Desktop and check **About** for version 0.33.0. On first use let the local engine check finish. There is no mandatory extra AI subscription, API key, Xel server or separate CAD installation. ChatGPT usage limits still apply.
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

## Run 28 results

### Reconstructing the product exterior

In **Design**, open **Visual review** and **Construction history**. Xel starts with the best of three assembled candidates. It samples eight sections of each selected exterior, back-projects remaining outline errors from aligned orthographic views and rebuilds those sections. It can replace an exterior with a new loft or turn an annular wall around its original bore. If the first two attempts fail, the third can make a smaller change to an existing dimension. Inspect the new geometry, declined changes and rejected assembly checks before you choose a design.

The eight [product trials](tests/fidelity_check.py) supply starting shapes, reference views and design limits. The first five use the original artwork and elevation sketches. The last three use simpler drawings. Each trial starts with 12 candidates and six refinements. Of 24 additional changes, 16 reached visual scoring after the design checks. Xel adopted changes on 4 of 8 products. The links show the tested workspace, comparisons and actual candidate numbers.

| Product in Xel | Main view / target | Other view / target | Before → after | Scored / tried | Visual decision |
| --- | --- | --- | --- | --- | --- |
| [Ember lamp](docs/screenshots/Run28-Lamp-studio.png) | [94.0% / 95.0%](docs/screenshots/Run28-Lamp-Visual.png) | 53.8% / 55.0% | [9 → 9](docs/screenshots/Run28-Lamp-rebuild.png) | 2 / 3 | Rebuild |
| [Coast 130](docs/screenshots/Run28-Coast-studio.png) | [75.5% / 93.0%](docs/screenshots/Run28-Coast-Visual.png) | 59.8% / 55.0% | [8 → 8](docs/screenshots/Run28-Coast-rebuild.png) | 1 / 3 | Rebuild |
| [Prism jar](docs/screenshots/Run28-Iris-studio.png) | [90.8% / 95.0%](docs/screenshots/Run28-Iris-Visual.png) | 91.2% / 55.0% | [14 → 14](docs/screenshots/Run28-Iris-rebuild.png) | 1 / 3 | Rebuild |
| [Ratchet driver](docs/screenshots/Run28-Driver-studio.png) | [88.8% / 95.0%](docs/screenshots/Run28-Driver-Visual.png) | 91.2% / 55.0% | [14 → 21](docs/screenshots/Run28-Driver-rebuild.png) | 3 / 3 | Rebuild |
| [Open clock](docs/screenshots/Run28-Clock-studio.png) | [52.4% / 90.0%](docs/screenshots/Run28-Clock-Visual.png) | 30.6% / 55.0% | [6 → 19](docs/screenshots/Run28-Clock-rebuild.png) | 1 / 3 | Rebuild |
| [Cartridge sharpener](docs/screenshots/Run28-Sharpener-studio.png) | [96.6% / 85.0%](docs/screenshots/Run28-Sharpener-Visual.png) | 97.7% / 85.0% | [13 → 21](docs/screenshots/Run28-Sharpener-rebuild.png) | 3 / 3 | Review |
| [Folding headphone stand](docs/screenshots/Run28-Stand-studio.png) | [89.1% / 85.0%](docs/screenshots/Run28-Stand-Visual.png) | 99.5% / 85.0% | [13 → 20](docs/screenshots/Run28-Stand-rebuild.png) | 3 / 3 | Review |
| [Ring-driven flower](docs/screenshots/Run28-Flower-studio.png) | [86.5% / 85.0%](docs/screenshots/Run28-Flower-Visual.png) | 99.5% / 85.0% | [10 → 10](docs/screenshots/Run28-Flower-rebuild.png) | 2 / 3 | Review |

The five original artwork briefs still need redesign. The driver improved from 86.9% to 88.8% in the main view. The lamp reached 94.0%, and Coast retained its earlier 75.5% candidate after a smaller canopy correction failed to improve the score. The three simpler briefs await review.

**Rebuild** identifies a missed requirement. **Review** still needs a visual critique. A silhouette can hide a wrong feature, an obstructed opening or a poorly shaped surface. The checks cover the brief, assembly and export workflow. Artist approval and print testing remain separate.

### Can Xel recover the geometry in the ParCAD gallery?

![Reference, reconstruction and differences in three views](docs/screenshots/Run28-armillary-sphere-Comparison.png)

The [gallery tests](tests/gallery_check.py) use nine [editable designs](https://github.com/ierehon1905/parcad/tree/e68875b8b50f8ae7349236bef009d3776dff6c49) by Leon Minasian. Xel runs the original scripts through ParCAD to obtain reference solids and a changed setting. Two independent tasks use the same local executable, with different inputs.

1. **Recover the surface.** A separate process receives only an anonymous STL. Xel samples planar contours, saves an editable section model, rebuilds the mesh and verifies a 5% height change. The overlap column links to three fixed-camera comparisons. Orange shows missing area, blue shows excess. Surface P95 is the 95th percentile of sampled point-to-triangle distances, using 4,096 area-weighted points in each direction.
2. **Predict a hidden setting.** Xel receives two ordered STEP assemblies. It fits per-solid rotations, translations and uniform scales. It writes the halfway prediction before ParCAD creates the target at that value. The error column links to the comparison. Both errors use the same target and matching tessellation settings for the starting geometry and the prediction. The mean error decreased in 5 of 9 cases.

| ParCAD source | Lowest of 3 overlaps | Surface P95 | Control and hidden value | Mean error before → after | Unresolved solids |
| --- | --- | --- | --- | --- | --- |
| [Saturn V F-1 engine](https://github.com/ierehon1905/parcad/blob/e68875b8b50f8ae7349236bef009d3776dff6c49/showcase/f1-engine.js) | [99.1%](docs/screenshots/Run28-f1-engine-Comparison.png) | 0.399 mm | PUMP_X 50.5 | [0.0388 → 0.0388 mm](docs/screenshots/Run28-f1-engine-Midpoint.png) | 1315 / 1315 |
| [Wright J-5 Whirlwind](https://github.com/ierehon1905/parcad/blob/e68875b8b50f8ae7349236bef009d3776dff6c49/showcase/wright-j5.js) | [97.3%](docs/screenshots/Run28-wright-j5-Comparison.png) | 0.584 mm | CRANK_DEGREES 7.5 | [0.0448 → 0.0279 mm](docs/screenshots/Run28-wright-j5-Midpoint.png) | 9 / 328 |
| [Block Island lighthouse lens](https://github.com/ierehon1905/parcad/blob/e68875b8b50f8ae7349236bef009d3776dff6c49/examples/showpieces/lighthouse-lens.js) | [97.5%](docs/screenshots/Run28-lighthouse-lens-Comparison.png) | 0.672 mm | SCALE 0.102 | [0.9631 → 0.1856 mm](docs/screenshots/Run28-lighthouse-lens-Midpoint.png) | 1 / 196 |
| [Armillary sphere](https://github.com/ierehon1905/parcad/blob/e68875b8b50f8ae7349236bef009d3776dff6c49/showcase/armillary-sphere.js) | [95.7%](docs/screenshots/Run28-armillary-sphere-Comparison.png) | 0.446 mm | TILT 22.7 | [0.1142 → 0.1081 mm](docs/screenshots/Run28-armillary-sphere-Midpoint.png) | 2 / 8 |
| [Ship's screw](https://github.com/ierehon1905/parcad/blob/e68875b8b50f8ae7349236bef009d3776dff6c49/examples/showpieces/ship-screw.js) | [97.4%](docs/screenshots/Run28-ship-screw-Comparison.png) | 0.292 mm | R 101.5 | [0.1592 → 0.1592 mm](docs/screenshots/Run28-ship-screw-Midpoint.png) | 1 / 1 |
| [Folding fan](https://github.com/ierehon1905/parcad/blob/e68875b8b50f8ae7349236bef009d3776dff6c49/examples/showpieces/folding-fan.js) | [71.2%](docs/screenshots/Run28-folding-fan-Comparison.png) | 7.354 mm | OPEN 0.94 | [0.4148 → 0.0018 mm](docs/screenshots/Run28-folding-fan-Midpoint.png) | 0 / 26 |
| [Camera iris](https://github.com/ierehon1905/parcad/blob/e68875b8b50f8ae7349236bef009d3776dff6c49/examples/showpieces/camera-iris.js) | [99.4%](docs/screenshots/Run28-camera-iris-Comparison.png) | 0.764 mm | CLOSED 21 | [0.0684 → 0.0021 mm](docs/screenshots/Run28-camera-iris-Midpoint.png) | 0 / 22 |
| [Pleated lampshade](https://github.com/ierehon1905/parcad/blob/e68875b8b50f8ae7349236bef009d3776dff6c49/examples/pleated-shade.js) | [99.0%](docs/screenshots/Run28-pleated-shade-Comparison.png) | 0.268 mm | height 203 | [0.3060 → 0.3060 mm](docs/screenshots/Run28-pleated-shade-Midpoint.png) | 1 / 1 |
| [Pendant lamp](https://github.com/ierehon1905/parcad/blob/e68875b8b50f8ae7349236bef009d3776dff6c49/examples/showpieces/pendant-lamp.js) | [99.3%](docs/screenshots/Run28-pendant-lamp-Comparison.png) | 0.421 mm | MOUTH -33 | [0.0367 → 0.0367 mm](docs/screenshots/Run28-pendant-lamp-Midpoint.png) | 2 / 3 |

**What the predictions missed.** The F-1 assembly changed from 1,315 to 1,321 solids between the two supplied settings. Xel could not pair them and retained the start geometry. Changing blade radius on the propeller, height on the pleated shade or rim position on the pendant also exceeded the fitted transformations. A prediction with no error reduction is a miss. The folding fan shows the opposite result. Xel recovered the motion of 24 sticks from the STEP files even though section sampling lost detail on the thin sticks.

**A useful failure on thin parts.** The default scan missed sticks in the folding fan. In an extra Linux test I normalized each axis by its measured span before scanning and reversed that scaling in the recovered section pitch and origin. Xel rebuilt and measured the resulting models in millimetres. The [fan](docs/screenshots/Run28-fan-sampling.png) improved from 71.2% to 96.4% in its weakest view. The sampled surface P95 fell from 7.354 to 0.199 mm on the fan and from 0.754 to 0.179 mm on the [camera iris](docs/screenshots/Run28-iris-sampling.png). These two manual experiments are separate from the Windows scores above.

The comparison meshes use the same tolerances on both candidate states. For dense assemblies Xel adapts the tessellation and records both triangle counts and tolerances in Benchmark.json. The STEP files retain their exact solids.

The geometry trials use [ParCAD’s deferred clearance mode](https://github.com/ierehon1905/parcad/blob/e68875b8b50f8ae7349236bef009d3776dff6c49/crates/parcad-occt/src/protocol.rs) to avoid spending the export budget on every possible body pair. In a separate Linux run with those checks enabled, ParCAD reported 44 overlapping pairs of named groups in the F-1 display model. Treat the gallery as a reference for shape and movement.

The two tests answer different questions. Contour recovery can join moving parts or lose thin walls. The STEP predictor reuses the start solids and assumes stable body order. Unresolved bodies keep their initial pose. A low average error can conceal a missed change on a small moving part. Differences near the tessellation tolerance may be numerical. Neither test establishes mechanical function, recovers the author's feature tree or creates hidden geometry from a photograph.

<details>
<summary>Repeat with your own inputs</summary>

After local engine setup, use the bundled executable with a new destination directory for each run. Keep inputs in millimetres. Run only trusted scripts.

| Command | Input and output |
| --- | --- |
| `xel.exe reconstruct Source.js Example` | Runs ParCAD locally and exports Reference.step, part.stl, views and measurements. |
| `xel.exe reconstruct scan.stl Surface` | Recovers Sections.json, Recovered.stl and a comparison. |
| `xel.exe reconstruct Surface/Sections.json Edited` | Rebuilds the mesh after editing contours, axis scales or twist. |
| `xel.exe reconstruct Pair.json Estimate` | Put Start.step and End.step beside Pair.json containing `{"format":"xel-pair-1","fraction":0.5}`. |
| `xel.exe reconstruct Motion.json Pose` | Copy the generated Motion.json beside Start.step and change the fraction between 0 and 1. |
| `xel.exe reconstruct Audit.json Check` | Place Start.stl, Target.stl and Predicted.stl beside Audit.json containing `{"format":"xel-audit-1"}`. |

</details>

[Construction logic](native/reconstruct.py) · [Mesh recovery and STEP prediction](native/section_model.py) · [Earlier results](CHANGELOG.md#run-27-results)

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

[Windows checks](https://github.com/ManethonSega/Xel-3D-Studio/actions/runs/52919883818) · [Tested code](https://github.com/ManethonSega/Xel-3D-Studio/commit/cf21b3b316ca23908e2f892cdbf4443357ceaf89) · [Release history](CHANGELOG.md)

All 60 Windows jobs passed. The tests used the packaged executable, local CAD engines and Microsoft Edge in a simulated ChatGPT host. The gallery trials invoked the Windows executable directly. No additional AI subscription or API key was used. A signed-in ChatGPT Desktop session and physical prints remain unverified.

An independent Linux check reopened 74 STEP files from the eight product packages, compared 66 assembly solids with the individual parts and read eight combined 3MF projects with lib3mf. The packages declare 14 build plates. Another check reopened 27 gallery STEP files across the starting, predicted and reference settings.

Xel adapts the tessellation and records both triangle counts and tolerances in Benchmark.json. The STEP files retain their exact solids.

The geometry trials use [ParCAD’s deferred clearance mode](https://github.com/ierehon1905/parcad/blob/e68875b8b50f8ae7349236bef009d3776dff6c49/crates/parcad-occt/src/protocol.rs) to avoid spending the export budget on every possible body pair. In a separate Linux run with those checks enabled, ParCAD reported 44 overlapping pairs of named groups in the F-1 display model. Treat the gallery as a reference for shape and movement.

The two tests answer different questions. Contour recovery can join moving parts or lose thin walls. The STEP predictor reuses the start solids and assumes stable body order. Unresolved bodies keep their initial pose. A low average error can conceal a missed change on a small moving part. Differences near the tessellation tolerance may be numerical. Neither test establishes mechanical function, recovers the author's feature tree or creates hidden geometry from a photograph.

<details>
<summary>Repeat with your own inputs</summary>

After local engine setup, use the bundled executable with a new destination directory for each run. Keep inputs in millimetres. Run only trusted scripts.

| Command | Input and output |
| --- | --- |
| `xel.exe reconstruct Source.js Example` | Runs ParCAD locally and exports Reference.step, part.stl, views and measurements. |
| `xel.exe reconstruct scan.stl Surface` | Recovers Sections.json, Recovered.stl and a comparison. |
| `xel.exe reconstruct Surface/Sections.json Edited` | Rebuilds the mesh after editing contours, axis scales or twist. |
| `xel.exe reconstruct Pair.json Estimate` | Put Start.step and End.step beside Pair.json containing `{"format":"xel-pair-1","fraction":0.5}`. |
| `xel.exe reconstruct Motion.json Pose` | Copy the generated Motion.json beside Start.step and change the fraction between 0 and 1. |
| `xel.exe reconstruct Audit.json Check` | Place Start.stl, Target.stl and Predicted.stl beside Audit.json containing `{"format":"xel-audit-1"}`. |

</details>

[Construction logic](native/reconstruct.py) · [Mesh recovery and STEP prediction](native/section_model.py) · [Earlier results](CHANGELOG.md#run-27-results)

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
