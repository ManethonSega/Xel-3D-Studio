<picture>
  <source media="(prefers-color-scheme: dark)" srcset="xel-3d-studio/assets/xel-dark.svg">
  <img src="xel-3d-studio/assets/xel.svg" width="64" height="64" alt="Xel">
</picture>

# Xel 3D Studio

**0.33.0 · ChatGPT Desktop for Windows x64**

Describe a product and show Xel what it should look like. Compare alternative shapes, fit the moving parts and see where the resulting CAD diverges from your drawing.

[Try a design](#try-a-design) · [Run 29 plan](#run-29-plan) · [Run 28 results](#run-28-results) · [Release history](CHANGELOG.md)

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

## Run 29 plan

**Planned · 25 requirements · 20 test designs.** Version 0.33.0 includes [Run 28](#run-28-results). Run 29 is a proposal awaiting implementation and Windows testing.

**Can Xel work out how a shape was built, then change it correctly?** In Run 28, the pleated shade matched 99% of the silhouette in its weakest view. When asked to predict a new height, Xel did no better than leaving the shape unchanged. Run 29 will test whether Xel can recover the pleat count, underlying profile and twist, then rebuild the shade at an unseen setting.

ChatGPT will interpret the design brief and critique renders. Xel will compare ways to build each feature, fit the dimensions locally and apply the simplest accurate construction that passes the engineering checks. A successful edit creates a new revision. Uncertain changes stay in review with the previous design intact.

**Product boundaries.** Keep one workspace inside ChatGPT Desktop on Windows x64, with local geometry processing and **zero mandatory additional AI subscription or API costs**. No separate viewer, Xel server or paid inference service. Keep the editor usable when a specialist engine is missing. Identify the affected check and offer repair.

### Proposed engines

| Input | First choice | What Xel must verify |
| --- | --- | --- |
| Artwork or photos | ChatGPT, OpenCV and the existing Xel construction tools | Extract landmarks and proportions. Record scale, hidden surfaces and unresolved depth as assumptions. Request a dimension or another view when ambiguity affects fit. |
| STEP solids | [Quiddity](https://github.com/pzfreo/quiddity) and Open CASCADE | Identify features, dimensions and relationships directly on the solid. Cross-check measurements and preserve mating faces. |
| Simple mechanical meshes | [mesh2cad](https://github.com/emirmrkaljevic/mesh2cad) and CadQuery | Recover named dimensions, rebuild the model and verify that changing a parameter affects the intended feature. |
| Freeform or mixed meshes | [SurfaceCraft](https://github.com/d0pawlus/SurfaceCraft) and Open CASCADE | Compare primitive, freeform and hybrid fits. Inspect gaps, thin walls and patch count after STEP export. |
| Repeating or changing sections | NumPy and SciPy | Estimate symmetry, pitch, twist and taper. Fit alternative formulas and test them on sections excluded from fitting. |

<details>
<summary><strong>Why these choices? Evidence from preliminary Linux experiments</strong></summary>

These were separate experiments with [Run 28](#run-28-results) data. They establish what to test on Windows. The three proposed integrations are not bundled in 0.33.0.

* **Quiddity 0.7.7** returned feature records for seven STEP parts. It recovered an 8.5 mm through-hole and 14.5 mm depth on the Coast bushing. Other classifications need independent checks.
* **mesh2cad 0.44.0** produced editable scripts for two of seven meshes. CadQuery rebuilt both after the bushing bore changed from 8.5 to 9.0 mm and the iris leaf hole from 6.4 to 6.9 mm. One rounded outline was rejected and four jobs exceeded the 65-second trial limit.
* **SurfaceCraft 0.4.0** produced valid solids for the bushing, iris leaf and canopy. The bushing grew from 9 to 228 faces and the canopy from 120 to 3,906. An accurate surface can still be difficult to edit.
* **SciPy** analysis of 288 saved shade sections found 24 pleats, six underlying points and about 44.8° of twist. The [ParCAD script](https://github.com/ierehon1905/parcad/blob/e68875b8b50f8ae7349236bef009d3776dff6c49/examples/pleated-shade.js) specifies 24, six and 45°. This measured three parameters. Rebuilding the shade remains an open test.

</details>

### Requirements

<details>
<summary><strong>1 to 5 · Recognise the construction</strong></summary>

| ID | Capability | Evidence required |
| --- | --- | --- |
| 1 | Decompose the product | Identify components, feature boundaries and openings. Keep independently moving bodies separate. |
| 2 | Recognise geometric primitives | Fit planes, cylinders, cones, spheres and tori. Report axes, dimensions, fit error and unmatched regions. |
| 3 | Recognise organic surfaces | Identify where a loft, sweep or freeform patch is plausible. Record uncertain boundaries and continuity breaks. |
| 4 | Detect symmetry and repetition | Recover mirrors, linear and circular arrays, counts, pitch and phase. Check for missing or irregular members. |
| 5 | Infer mathematical relationships | Distinguish independent controls from derived dimensions. Test proposed constraints against another configuration and report ambiguity. |

</details>

<details>
<summary><strong>6 to 12 · Predict, compare and apply geometry</strong></summary>

| ID | Capability | Evidence required |
| --- | --- | --- |
| 6 | Propose constructions automatically | Use measured features and the brief to suggest viable ways to build each region. Explain the evidence for each. |
| 7 | Compare different constructions | Try at least two distinct methods for ambiguous regions when feasible. Record why a method was excluded. Parameter variations alone count as one method. |
| 8 | Optimise dimensions together | Fit bounded parameters across views and components. Preserve fixed dimensions and report starting values, final values and residual errors. |
| 9 | Fit Bézier and NURBS geometry | Measure fit, seam gaps and tangent continuity. Record the number of control points and patches. |
| 10 | Recover curved spines and varying sections | Estimate the centreline, profile, taper, orientation and wall thickness. Check for self-intersection and pinching. |
| 11 | Choose the best valid construction | Reject invalid solids and engineering failures first. Compare fit and artistic fidelity, then prefer simpler geometry within the declared uncertainty. |
| 12 | Apply the selected construction | Rebuild the whole assembly, show before and after views and save a reversible revision. Explain unresolved alternatives and let the user choose where needed. |

</details>

<details>
<summary><strong>13 to 20 · Edit, critique and verify</strong></summary>

| ID | Capability | Evidence required |
| --- | --- | --- |
| 13 | Generate editable construction scripts | Provide named parameters, units, bounds and a reproducible build. Reopen the result and change a dimension without manually rewriting the script. |
| 14 | Recover dependencies between parts | Change a driving dimension and verify that dependent components follow while unrelated geometry stays fixed. |
| 15 | Protect functional interfaces | Recheck bores, threads, snap fits, alignment, travel, clearance and assembly access where applicable. Keep specified round holes round. |
| 16 | Compare multiple views | Show silhouette, interior edges, openings, feature positions and local differences from matched cameras. For 3D inputs, also measure surface distances in both directions. |
| 17 | Critique and correct the design | ChatGPT reviews actual renders against the brief, proposes a specific edit and compares the rebuilt result. Record the critique and any manual intervention. |
| 18 | Predict unseen settings | Save predictions before revealing targets. Test independent and combined parameter changes where identifiable. Compare against unchanged geometry and the Run 28 predictor. |
| 19 | Roll back regressions | Deliberately test a bad edit, cancellation, timeout and missing engine. Keep the last valid revision, explain the failure and preserve the ability to retry. |
| 20 | Qualify and publish | Test the packaged plugin on Windows. Verify the workspace, engine setup, revision recovery and exports. Publish scores, limits, screenshots, release notes and the verified plugin version. |

</details>

<details>
<summary><strong>21 to 25 · Reuse open-source tools and control complexity</strong></summary>

| ID | Capability | Evidence required |
| --- | --- | --- |
| 21 | Integrate SurfaceCraft | Run its local command-line interface on curved and mixed meshes. Independently reopen STEP, check validity and report deviation, coverage, face count and runtime. |
| 22 | Integrate Quiddity | Compare recognised STEP features against known dimensions and revisions. Flag missed features and false positives, including reordered solids. |
| 23 | Route suitable meshes to mesh2cad | Check suitability before conversion. Validate named edits and handle refusals or timeouts without presenting a faceted fallback as recovered parameters. |
| 24 | Discover periodic geometry | Estimate count, phase and twist over many sections using Fourier analysis. Distinguish a fundamental pattern from its harmonics and verify on withheld sections. |
| 25 | Penalise unnecessary complexity | Compare independent parameters, operations, faces, patches and control points at equivalent accuracy. Demonstrate that a simpler editable construction wins when it preserves detail and fit. |

</details>

### Acceptance tests

**Eight product briefs, nine ParCAD designs and three unseen designs.** Record each outcome separately. Use the same reconstruction code for every design. The test harness keeps product identities, source scripts and expected answers separate. Prohibit product-specific branches, stored solutions and lookups by filename or geometry fingerprint.

<details>
<summary><strong>Products 1 to 8 · Artwork, form and function</strong></summary>

Keep the [Run 28 view targets and comparisons](#reconstructing-the-product-exterior). The first five products still need redesign. The last three await visual review. Record any starting geometry supplied to the solver.

| Test | Product | What to verify alongside the visual targets |
| --- | --- | --- |
| 1 | Coast 130 | Lighter canopy and rounded body, door access, steering travel and free wheel rotation. |
| 2 | Ember lamp | Two distinct curls, central veins, open space between tips, wall thickness and LED access. |
| 3 | Prism iris jar | Twisted facets, compact screw-on lid, visible blades, full mouth clearance and an unobstructed interior. |
| 4 | Ratchet driver | Sculpted grip, visible selector, collar alignment and drive access. |
| 5 | Open clock | Open dial, arch proportions, gear placement and moving clearances. |
| 6 | Cartridge sharpener | Cartridge removal, cutting insert envelope and shavings cavity. |
| 7 | Folding headphone stand | Arm proportions, folding travel and pivot clearance. Report physical retention and stability separately. |
| 8 | Ring-driven flower | Repeated petals, synchronised motion and clearance throughout travel. |

</details>

<details>
<summary><strong>Products 9 to 17 · ParCAD geometry and parameter recovery</strong></summary>

Replay the [nine pinned ParCAD references](tests/gallery_check.py) only in the test harness. Keep anonymous mesh recovery, STEP-based prediction and artwork-only fitting as separate trials. Use the [Run 28 measurements](#can-xel-recover-the-geometry-in-the-parcad-gallery) as the comparison baseline.

| Test | Reference | What the hidden configuration tests |
| --- | --- | --- |
| 9 | Saturn V F-1 engine | Pump displacement and part correspondence when the number of solids changes. |
| 10 | Wright J-5 Whirlwind | Crank angle and coordinated movement of linked components. |
| 11 | Block Island lighthouse lens | Scale changes while preserving repeated lens details. |
| 12 | Armillary sphere | Ring tilt about the correct pivot and axis. |
| 13 | Ship’s screw | Blade radius and the resulting change in blade shape. |
| 14 | Folding fan | Thin sticks, correct count and angular spacing as the fan opens. |
| 15 | Camera iris | Blade motion and the aperture at a new setting. |
| 16 | Pleated lampshade | Pleat count, underlying profile, twist and the rebuilt surface after changing height. |
| 17 | Pendant lamp | Rim position and the corresponding change in the curved shell. |

</details>

<details>
<summary><strong>Products 18 to 20 · Unseen designs</strong></summary>

Freeze the implementation before selecting three new briefs. Reserve one mechanical part, one organic form and one assembly combining both. Keep identities, target geometry and expected measurements out of development. Record the frozen commit, inputs and first attempt for each. Publish the briefs with the results. Label any later tuning as a retest.

</details>

### How to judge Run 29

1. **Declare the evidence first.** Set units, tolerances, fixed interfaces, cameras, material, printer and required edits before fitting. Separate supplied facts from inferred dimensions. Record any missing evidence.
2. **Measure geometry and editability separately.** For 3D comparisons report mean, 95th percentile and worst sampled surface distance, coverage and local feature error. Match sampling and tessellation across candidates. A predicted change must improve on leaving the part unchanged beyond numerical uncertainty and meet the specified feature tolerances. Report regressions against Run 28.
3. **Check the assembled design.** For artwork approval, require the brief’s view targets, critical details, a recorded critique and the existing 90/100 minimum. Check applicable clearances, motion, wall thickness, print orientation, support removal and build volume. Reopen STEP and verify one combined 3MF project containing every planned plate for printable assemblies.
4. **Publish the full outcome.** Use **Pass**, **Rebuild**, **Review** or **Blocked** per test, with evidence and the reason for any missing result. Report first attempts separately from assisted corrections. Distinguish automated Windows runs, signed-in Desktop checks and physical prints. A green software test does not certify a design.

### Delivery sequence

| Stage | Work | Exit check |
| --- | --- | --- |
| 29.1 | Freeze the 17 known inputs and Run 28 measurements. Pin engine versions, checksums and licence notices. | The startup check detects, installs, verifies and repairs the three local engines on Windows. Test first use and an offline restart. |
| 29.2 | Recognise features and fit alternative constructions. | Show the recovered parameters and errors for a mechanical part, a curved shell and a periodic surface. |
| 29.3 | Integrate selection, editing and rollback in the workspace. | Demonstrate a successful edit, a rejected edit and a saved revision reopened with its constraints intact. |
| 29.4 | Run the known suite, freeze the candidate and test three unseen designs. | Publish all 25 requirement outcomes and 20 design results. Mark unresolved work explicitly before deciding whether to release. |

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

Xel adapts [Open3DBuilds](https://github.com/limin112/Open3DBuilds/tree/1086cc4c4dc6f7a3936d0eb2235c5d1f3f8c191e). Copyright 2026 The Open3DBuilds contributors. See the [Apache 2.0 license](editor/open3d/LICENSE), [NOTICE](editor/open3d/NOTICE), [third-party credits](editor/open3d/THIRD_PARTY_NOTICES.md), [Go license](xel-3d-studio/GO-LICENSE.txt) and [engine details](CHANGELOG.md#integration-strategy). The packaged notices are available under **About**.
