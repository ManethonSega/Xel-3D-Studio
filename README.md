<picture>
  <source media="(prefers-color-scheme: dark)" srcset="xel-3d-studio/assets/xel-dark.svg">
  <img src="xel-3d-studio/assets/xel.svg" width="64" height="64" alt="Xel">
</picture>

# Xel 3D Studio

**0.27.0 · ChatGPT Desktop for Windows x64**

Describe a product or attach a sketch. ChatGPT proposes editable geometry and reviews the resulting images. Xel builds the solids locally, tests the declared constraints and exports STEP, STL and 3MF.

![Ember lamp, original sketch, Xel CAD, front and top views and annotated outline difference](docs/screenshots/Match-Lamp-outline.png)

## Try a design

1. Select Xel 3D Studio in ChatGPT Desktop. Check **About** for the version. First use downloads [versioned engines](native/engines.json). No separate CAD installation, hosted Xel server, paid model API or additional AI subscription is required. ChatGPT usage limits apply.
2. Describe the function, critical dimensions, printer volume and material. For a close reconstruction, attach an isolated view of the subject. For a new design, ask for [three alternatives](docs/screenshots/Review-Lamp-compare.png).

   > Match this sketch of two twisting leaves on a dark base. Fit a removable 40 × 12 mm battery LED puck. Keep a gap between the tips. Show the real CAD beside the reference and revise any failed feature. Check whether removable fins would help the shade print.

3. In **Design**, choose [Compare outlines](docs/screenshots/Match-Lamp-compare.png). Orange marks missing areas, teal marks excess and navy marks overlap. Ask ChatGPT to inspect each feature. **Review** means that visual approval is pending. **Rebuild** requires new geometry. **Accepted** applies only to the listed checks.
4. Use **Test** to review fit and motion for supported assemblies. In **Export**, choose **Manufacturing ZIP** and **Save As**. Back up the local projects folder at `%LOCALAPPDATA%\Xel 3D Studio\Projects` to retain revision history.

## Five Windows trials

Each product links to the Windows workspace. Each percentage opens its comparison sheet. The percentage measures foreground intersection over union in the chosen view. It says little about colour, fine detail or hidden geometry.

| Product | Overlap | Engineering checks passed | Visual review of the Windows result |
| --- | ---: | --- | --- |
| [Ember lamp](docs/screenshots/Match-Lamp.png) | [77.8%](docs/screenshots/Match-Lamp-outline.png) | Puck recess, 2 parts, 288 sampled light rays | Meets the three specified cues. Twisting leaves, central gap and dark base are recognizable. Veins and glow remain unverified. |
| [Prism iris jar](docs/screenshots/Match-Iris.png) | [88.0%](docs/screenshots/Match-Iris-outline.png) | 13 parts, 121 iris positions, 145 screw withdrawal samples, full 28 mm mouth | Rebuild the thick lid. It hides most of the blades despite a close outline. |
| [Coast 130](docs/screenshots/Match-Coast.png) | [73.4%](docs/screenshots/Match-Coast-outline.png) | 24 parts, 1,080 coupled poses, 864 wheel samples, 6 connector checks | Rebuild the flat nose, wheel arches and thick roof. This assembly spans 207 mm. |
| [Index driver](docs/screenshots/Match-Driver.png) | [80.0%](docs/screenshots/Match-Driver-outline.png) | 97 pawl poses and reverse blocking | Rebuild the flat bit collar and enlarge the orange control. The printed gauge represents a metal bit. An elastic band is required. No rated torque. |
| [Arc clock](docs/screenshots/Match-Clock.png) | [50.6%](docs/screenshots/Match-Clock-outline.png) | 1,441 poses and 12:1 rotation | Rebuild the angular arch and crowded gears. Hand-driven demonstration without a timekeeping movement. |

These are prototypes. The clock scores 92.2% when all interior openings are filled in. Its much lower foreground overlap shows how strongly the open spaces affect the design.

ChatGPT prepared the reference masks, feature lists and parametric [test inputs](tests/reference_briefs.py). Coast and Prism retain earlier mechanical interfaces. The runtime has no catalogue of these five products. Windows exercises the packaged executable and leaves the images at **Review**. The judgments above come from inspecting the rendered results after the tests. The model still needs design input for depth, hidden details and mechanism choices.

### What changed after review

The same Xel source also ran a local follow-up on Linux. ChatGPT submitted per-feature feedback tied to each local render and supplied new construction steps for three rejected designs. The revised [driver](docs/screenshots/Followup-Driver.png) gained a stepped, fluted collar. The [clock](docs/screenshots/Followup-Clock.png) gained open spokes and a curved arch. Both met the listed cues, although the clock's foreground overlap fell from 50.6% to 49.3%. Its revised plate still contains a 107.2 mm bridge move.

The revised [Coast](docs/screenshots/Followup-Coast.png) cleared the steering link and passed the motion checks. Its rectangular roof and stepped front still need a rebuild. The new canopy plate has two fins and an 80 mm bridge move. Prism still needs a different lid mechanism to expose the blades. These extra iterations are separate from the Windows run.

## Breakaway fins

| Lamp shade, 6 fins | Clock frame, 48 fins |
| --- | --- |
| ![Six support contacts on the shade](docs/screenshots/Match-Lamp-plate.png) | ![Underside of the frame with supports](docs/screenshots/Match-Clock-plate.png) |

These diagnostic views use the actual Windows 3MF meshes. Orange highlights the sacrificial geometry. It does not indicate a second filament.

Select eligible parts and mark keep-out areas around threads, joints and show surfaces. Use [Breakaway fins](docs/screenshots/Match-Clock-fins.png) to edit the neck, spacing and XY positions. Record a clean release only after printing a sample with the same printer, material, nozzle and layer height.

- **Assembly.step**, component files and **Plates/** keep the clean geometry. **Breakaway/** holds alternate 3MF plates with fused fins. Use only one version of each numbered plate.
- The lamp received 6 fins and the clock 48. Trial slices still contain bridge moves of 49.2 mm and 106.8 mm respectively. Inspect the layers and use additional supports where needed. A bridge move length alone does not measure unsupported distance.
- Xel found no reachable contacts on the selected car and driver parts. The iris drive was excluded. Straight withdrawal checks cannot establish whether a support will snap off cleanly.

## Verification and further reading

[Windows checks](https://github.com/ManethonSega/Xel-3D-Studio/actions/runs/52634800195) · [Five product tests](tests/reference_check.py) · [Rejection and support tests](tests/reference_gate.py) · [17 changes in Run 23](CHANGELOG.md#run-23) · [Open-ended design](CHANGELOG.md#run-22) · [Earlier workflows](CHANGELOG.md#start-or-continue-a-design) · [Storage and recovery](CHANGELOG.md#storage-and-recovery)

All 21 Windows jobs passed for version 0.27.0. Tests use Windows x64 and Edge with a simulated ChatGPT host. Independent checks reopened 59 STEP files and 13 3MF files across the five Windows packages. A signed-in Desktop session and physical prototypes were not tested. Sampled motion can miss interference between poses. Printed fit, strength, light output and thermal performance require physical tests.


Xel adapts [Open3DBuilds](https://github.com/limin112/Open3DBuilds/tree/1086cc4c4dc6f7a3936d0eb2235c5d1f3f8c191e). Copyright 2026 The Open3DBuilds contributors. See the [Apache 2.0 license](editor/open3d/LICENSE), [NOTICE](editor/open3d/NOTICE), [third-party credits](editor/open3d/THIRD_PARTY_NOTICES.md), [Go license](xel-3d-studio/GO-LICENSE.txt) and [engine details](CHANGELOG.md#integration-strategy). The packaged notices are available under **About**.
