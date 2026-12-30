<picture>
  <source media="(prefers-color-scheme: dark)" srcset="xel-3d-studio/assets/xel-dark.svg">
  <img src="xel-3d-studio/assets/xel.svg" width="64" height="64" alt="Xel">
</picture>

# Xel 3D Studio

**0.29.0 · ChatGPT Desktop for Windows x64**

Start with the shape you want. ChatGPT proposes the exterior, and Xel builds it as a 3D study before fitting the working parts. Review the study and finished CAD side by side, then export STEP, STL and 3MF.

![Xel on Windows showing the lamp and its exterior comparison](docs/screenshots/Outside-Lamp-view.png)

## Try an outside-in design

1. Select Xel 3D Studio in ChatGPT Desktop and check **About** for version 0.29.0. First use downloads [versioned engines](native/engines.json). No separate CAD installation, hosted Xel server, paid model API or additional AI subscription is required. ChatGPT usage limits apply.
2. Describe the function, critical dimensions, printer volume and material. Attach a clean reference if you have one. For example, try this request.

   > Show me two different shapes for a lamp with curling leaves on a dark base. Keep both tips apart. Let me choose the shape before you fit the removable 40 × 12 mm LED puck. Keep its opening clear. Show me where the fitted model differs from my choice.

3. In **Design**, open **Exterior fit**. The first pair uses the same camera and scale. The three views underneath show shared areas in teal, missing areas in orange and extra areas in blue. Expand **Layout and clearances** to inspect the limits and rejected attempts.
4. Compare the **Studio render** with your original drawing. **Review** means visual approval is pending. A fit check alone cannot approve a design. Ask for revisions inside the same limits, or start a fresh study to change the exterior.
5. In **Test**, inspect supported motion and fit checks. In **Export**, choose **Manufacturing ZIP** and **Save As**. The ZIP includes the locked brief, original projections and comparison in **Envelope.json**, **Study.png** and **Fit.png**.

## Seven Windows trials

Open a product for its workspace, the three percentages for its exterior comparison or the last percentage for the original reference. Each percentage measures shared foreground area divided by combined area. The first three compare against a 3D study at a fixed scale and position. The reference column compares against a separate drawing in one view. All five reference designs still need visual review.

| Product (parts) | Study fit, front / side / top | Drawing | Checks and limitations |
| --- | --- | --- | --- |
| [Coast 130 (24)](docs/screenshots/Outside-Coast-view.png) | [78.0% / 79.8% / 95.1%](docs/screenshots/Outside-Coast-fit.png) | [75.5%](docs/screenshots/Outside-Coast-outline.png) | 1,080 coupled poses, 864 wheel samples and six connections. The rounded nose and rear covers still sit on a flat deck. The tall frame, exposed steering slot and roof hole differ from the sketch. |
| [Ember lamp (2)](docs/screenshots/Outside-Lamp-view.png) | [99.8% / 99.8% / 99.9%](docs/screenshots/Outside-Lamp-fit.png) | [79.3%](docs/screenshots/Outside-Lamp-outline.png) | 288 sampled light rays and a clear LED recess. The two leaves frame the open centre well. The surfaces lack the veins and translucent detail of the drawing. |
| [Prism iris jar (13)](docs/screenshots/Outside-Iris-view.png) | [97.2% / 97.3% / 100.0%](docs/screenshots/Outside-Iris-fit.png) | [88.0%](docs/screenshots/Outside-Iris-outline.png) | 121 aperture positions and 145 screw withdrawal samples. The faceted bowl fits the study closely, but the cover hides the iris blades. |
| [Ratchet driver (6)](docs/screenshots/Outside-Driver-view.png) | [87.3% / 86.9% / 98.5%](docs/screenshots/Outside-Driver-fit.png) | [77.7%](docs/screenshots/Outside-Driver-outline.png) | 97 coupled poses and reverse blocking. The rounded palm swell needs stronger facets and a more visible selector. Usable torque remains untested. |
| [Arc clock (9)](docs/screenshots/Outside-Clock-view.png) | [83.3% / 88.2% / 68.6%](docs/screenshots/Outside-Clock-fit.png) | [50.6%](docs/screenshots/Outside-Clock-outline.png) | 1,441 poses and a 12 to 1 hand ratio. The upright feet and hands read clearly. The gear layout and arch differ from the drawing. Hand driven. |
| [Self-centering vise (9)](docs/screenshots/Outside-Vise-view.png) | [79.5% / 88.8% / 96.5%](docs/screenshots/Outside-Vise-fit.png) | No reference | 113 openings with midpoint error below 0.01 mm. The permitted 56 mm travel replaced a rejected 60 mm trial. |
| [Planetary winch (14)](docs/screenshots/Outside-Winch-view.png) | [63.6% / 63.0% / 88.2%](docs/screenshots/Outside-Winch-fit.png) | No reference | Direct and reduction modes with a reverse stop. No valid gear train fit the 110 mm request. The permitted 150 mm option worked inside the study. Bench demonstrator only. |

![Coast 130 exterior study beside the fitted parts with aligned front, side and top comparisons](docs/screenshots/Outside-Coast-fit.png)

[See the winch comparison in the Windows workspace](docs/screenshots/Outside-Winch-detail.png). The orange regions show where the working mechanism leaves more space than the solid cylinder used to plan it.

The [test briefs](tests/outside_check.py) supply editable forms, requirements and permitted alternatives. The [outside-in engine](native/outside.py) receives no product name to select a design. Five trials reuse solids from the study. The vise and winch use outline guides around existing generators. These tests exercise fitting and verification with known briefs. They do not establish independent invention of seven new mechanisms.

**Where fit and appearance disagree.** The lamp keeps almost the entire planned outline, yet matches only 79.3% of the drawing. Coast improved from 75.1% in Run 24 to 75.5%. The remaining visual gap is substantial. [Method, limits and failure cases](CHANGELOG.md#run-25)

## Organic surfaces and rendering

Ask for a Blender studio render, a curved loft or a signed distance field (SDF) blend in chat. First use downloads a verified 398 MB [Blender 4.5.18 LTS](https://download.blender.org/release/Blender4.5/) package for Windows x64. It runs locally in the background. No additional AI subscription, API key or separate viewer is required.

Blender interpolates curved sections and blends overlapping spheres. CadQuery and Open CASCADE build the solid and cut the precise mechanical features. Leave clearance around moving parts and use CAD for mating surfaces. The field is an approximation. It works best with connected sections such as a tool grip. [Geometry limits, scorecard, sample request and libfive comparison](CHANGELOG.md#run-24)

The interactive model remains in the workspace. The **Studio render** is a still of the saved pose made with Blender Cycles. The manufacturing ZIP includes **Studio.png**. Its checksum and the STEP checksum appear together in **Report.json**.

## Print preparation

Xel checks the saved assembly and any requested print trials. **Review the layers in your slicer.** The new lamp, car and driver returned no reachable breakaway contacts. The clock frame has 48 trial fins and still contains a 106.8 mm bridge move. Keep ordinary supports available.

Select eligible parts and mark keep-out areas around threads, joints and show surfaces. Use [Breakaway fins](docs/screenshots/Match-Clock-fins.png) to edit the neck, spacing and XY positions. Record a clean release only after printing a sample with the same printer, material, nozzle and layer height.

**Assembly.step**, component files and **Plates/** keep the clean geometry. **Breakaway/** holds alternate 3MF plates with fused fins. Use only one version of each numbered plate.

For the older six-fin lamp example see [Run 23](CHANGELOG.md#run-23). Those contacts apply to that earlier shade.

## Verification and further reading

[Windows checks](https://github.com/ManethonSega/Xel-3D-Studio/actions/runs/52758926263) · [Tested code](https://github.com/ManethonSega/Xel-3D-Studio/commit/8e824fc2df1bbd702054f51e58b1815e56315258) · [Release history](CHANGELOG.md)

All 35 Windows jobs passed. The seven trials ran the packaged Xel executable and Microsoft Edge in a simulated ChatGPT host. Independent checks reopened 84 STEP files and 16 3MF files and verified the study, comparison, render and assembly checksums. These results do not cover a signed-in Desktop session or physical prints.

Xel adapts [Open3DBuilds](https://github.com/limin112/Open3DBuilds/tree/1086cc4c4dc6f7a3936d0eb2235c5d1f3f8c191e). Copyright 2026 The Open3DBuilds contributors. See the [Apache 2.0 license](editor/open3d/LICENSE), [NOTICE](editor/open3d/NOTICE), [third-party credits](editor/open3d/THIRD_PARTY_NOTICES.md), [Go license](xel-3d-studio/GO-LICENSE.txt) and [engine details](CHANGELOG.md#integration-strategy). The packaged notices are available under **About**.
