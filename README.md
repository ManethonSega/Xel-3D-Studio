<picture>
  <source media="(prefers-color-scheme: dark)" srcset="xel-3d-studio/assets/xel-dark.svg">
  <img src="xel-3d-studio/assets/xel.svg" width="64" height="64" alt="Xel">
</picture>

# Xel 3D Studio

**0.28.0 · ChatGPT Desktop for Windows x64**

Describe a product or attach a sketch. ChatGPT proposes editable geometry and reviews the resulting images. Xel builds the solids locally, tests the declared constraints and exports STEP, STL and 3MF.

![Xel running the checked lamp with a Blender preview and reference comparison on Windows](docs/screenshots/Atelier-Lamp-view.png)

## Try a design

1. Select Xel 3D Studio in ChatGPT Desktop. Check **About** for the version. First use downloads [versioned engines](native/engines.json). No separate CAD installation, hosted Xel server, paid model API or additional AI subscription is required. ChatGPT usage limits apply.
2. Describe the function, critical dimensions, printer volume and material. For a close reconstruction, attach an isolated view of the subject. For a new design, ask for [three alternatives](docs/screenshots/Review-Lamp-compare.png).

   > Match this sketch of two twisting leaves on a dark base. Fit a removable 40 × 12 mm battery LED puck. Keep a gap between the tips. Use Blender to shape the leaves. Show the real CAD beside the reference and revise any failed feature. Check whether removable fins would help the shade print.

3. In **Design**, enlarge the [Studio render](docs/screenshots/Atelier-Lamp-detail.png) and choose [Compare outlines](docs/screenshots/Atelier-Lamp-outline.png). Orange marks missing areas, teal marks excess and navy marks overlap. Ask ChatGPT to inspect each feature. **Review** means that visual approval is pending. **Rebuild** requires new geometry. **Accepted** applies only to the listed checks.
4. Use **Test** to review fit and motion for supported assemblies. In **Export**, choose **Manufacturing ZIP** and **Save As**. Back up the local projects folder at `%LOCALAPPDATA%\Xel 3D Studio\Projects` to retain revision history.

## Organic design in Run 24

Ask for a Blender studio render, a curved loft or a signed distance field (SDF) blend in chat. First use downloads a verified 398 MB [Blender 4.5.18 LTS](https://download.blender.org/release/Blender4.5/) package for Windows x64. It runs locally in the background. No additional AI subscription, API key or separate viewer is required.

Blender interpolates curved sections and blends overlapping spheres. CadQuery and Open CASCADE build the solid and cut the precise mechanical features. Leave clearance around moving parts and use CAD for mating surfaces. The field is an approximation. It works best with connected sections such as a tool grip. [Geometry limits, scorecard, sample request and libfive comparison](CHANGELOG.md#run-24)

The interactive model remains in the workspace. The **Studio render** is a still of the saved pose made with Blender Cycles. The manufacturing ZIP includes **Studio.png**. Its checksum and the STEP checksum appear together in **Report.json**.

## Seven Windows trials

Open a product for its workspace, the part count for the enlarged render or the percentage for the outline comparison. Overlap measures shared foreground area divided by combined foreground area in one view. It does not measure visual quality. The five references remain under review.

| Product | Studio image | Overlap | What Xel checked | Design review |
| --- | ---: | ---: | --- | --- |
| [Ember lamp](docs/screenshots/Atelier-Lamp-view.png) | [2 parts](docs/screenshots/Atelier-Lamp-detail.png) | [79.3%](docs/screenshots/Atelier-Lamp-outline.png) | Blender curved leaves, a clear LED recess and 288 sampled rays | The open centre reads clearly. The shade still lacks the veins and translucent detail of the sketch. |
| [Ratchet driver](docs/screenshots/Atelier-Driver-view.png) | [6 parts](docs/screenshots/Atelier-Driver-detail.png) | [77.7%](docs/screenshots/Atelier-Driver-outline.png) | SDF grip with a CAD bore, 97 coupled poses and reverse blocking | The grip is rounded. The collar and orange control still lack detail. A printed bit gauge and elastic return do not establish usable torque. |
| [Coast 130](docs/screenshots/Atelier-Coast-view.png) | [24 parts](docs/screenshots/Atelier-Coast-detail.png) | [75.1%](docs/screenshots/Atelier-Coast-outline.png) | Blender roof, 1,080 coupled poses, 864 wheel samples and six connector checks | The nose and arches are still too angular. The roof opening allows pin insertion. The reference has a continuous roof. |
| [Prism iris jar](docs/screenshots/Atelier-Iris-view.png) | [13 parts](docs/screenshots/Atelier-Iris-detail.png) | [88.0%](docs/screenshots/Atelier-Iris-outline.png) | 121 aperture positions and 145 screw withdrawal samples | The body reads well. The lid still hides most of the blades despite a high overlap. |
| [Arc clock](docs/screenshots/Atelier-Clock-view.png) | [9 parts](docs/screenshots/Atelier-Clock-detail.png) | [50.6%](docs/screenshots/Atelier-Clock-outline.png) | 1,441 poses and a 12 to 1 hand ratio | The lower arch and the gear layout differ from the drawing. This is a hand-driven demonstration. |
| [Self-centering vise](docs/screenshots/Atelier-Vise-view.png) | [9 parts](docs/screenshots/Atelier-Vise-detail.png) | N/A | 113 openings and less than 0.01 mm midpoint error | A mechanical control with no reference image. Check jaw travel and material compliance after printing. |
| [Planetary winch](docs/screenshots/Atelier-Winch-view.png) | [14 parts](docs/screenshots/Atelier-Winch-detail.png) | N/A | Reduction, direct mode and a reverse stop | A mechanical control with no reference image. A bench prototype for light horizontal pulls only. |

The [test briefs](tests/atelier_check.py) supply product-specific inputs. The lamp, car roof and grip exercise the new shaping tools. The remaining four assemblies exercise rendering, review and export with existing geometry. The vise and winch use existing mechanism generators. No new product-specific branch was added to the engine. A separate unnamed shape test changed a sphere radius, confirmed a different exported height and rejected invalid inputs.

### Why Coast still needs a redesign

A [separate Linux follow-up](docs/screenshots/Atelier-Coast-revision-linux.png) rounded the nose and added rear wheel covers. Xel rejected the first shape for intersecting the steering link. After clearing the link it rejected the next shape for blocking pin insertion. The third shape passed 1,080 poses and the export checks. Its overlap improved only from 75.1% to 75.5%. The flat deck and exposed rectangular frame still dominate the silhouette. The next design should start with the wheel envelopes and a continuous outer shell before placing the steering control and removable roof.

## Print preparation

Xel checks the saved assembly and any requested print trials. **Review the layers in your slicer.** The new lamp, car and driver returned no reachable breakaway contacts. The clock frame has 48 trial fins and still contains a 106.8 mm bridge move. Keep ordinary supports available.

Select eligible parts and mark keep-out areas around threads, joints and show surfaces. Use [Breakaway fins](docs/screenshots/Match-Clock-fins.png) to edit the neck, spacing and XY positions. Record a clean release only after printing a sample with the same printer, material, nozzle and layer height.

**Assembly.step**, component files and **Plates/** keep the clean geometry. **Breakaway/** holds alternate 3MF plates with fused fins. Use only one version of each numbered plate.

For the older six-fin lamp example see [Run 23](CHANGELOG.md#run-23). Those contacts apply to that earlier shade.

## Verification and further reading

[Windows checks](https://github.com/ManethonSega/Xel-3D-Studio/actions/runs/52748326429) · [Reference tests](tests/reference_gate.py) · [Release history](CHANGELOG.md)

The Windows workflow passed all 28 jobs with Xel 0.28.0. The product trials ran the packaged executable and Microsoft Edge in a simulated ChatGPT host. Independent checks reopened 84 STEP files and 16 3MF files across the seven packages and verified all seven image and assembly checksums. These tests cover software behaviour. A signed-in ChatGPT Desktop session and physical prints remain unverified.

Xel adapts [Open3DBuilds](https://github.com/limin112/Open3DBuilds/tree/1086cc4c4dc6f7a3936d0eb2235c5d1f3f8c191e). Copyright 2026 The Open3DBuilds contributors. See the [Apache 2.0 license](editor/open3d/LICENSE), [NOTICE](editor/open3d/NOTICE), [third-party credits](editor/open3d/THIRD_PARTY_NOTICES.md), [Go license](xel-3d-studio/GO-LICENSE.txt) and [engine details](CHANGELOG.md#integration-strategy). The packaged notices are available under **About**.
