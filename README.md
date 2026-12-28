# Xel 3D Studio

**Run 4 · Version 0.6.0 · ChatGPT Desktop on Windows x64**

Design at full size in one interactive panel. Ask ChatGPT to change a dimension, inspect the result by hand and go back to any saved version. The embedded editor can also use photos, sketches and imported geometry. Computation and project storage stay on the PC. Xel requires no additional AI subscription, API key, CAD installation, hosted service or external viewer. ChatGPT's ordinary plan limits still apply.

## Split a full-size part

In ChatGPT Desktop on Windows, update the private plugin if offered. Start a new local chat, select Xel and ask “Create a 600 × 400 × 8 mm panel with four 8 mm holes inset 20 mm. Set a 220 × 220 × 250 mm rectangular bed with a 5 mm margin. Keep it flat and split it into a locked 3 × 2 × 1 grid with straight seams.”

1. In **Design**, save the dimensions, protected features and **Printer & material** settings. Open **Sections & joints**. The whole panel should exceed the 210 mm usable width by 390 mm and depth by 190 mm. A successful section check leaves that whole-part warning intact.
2. Select **Automatic**, **Locked grid**, **Target count** or **Manual planes**. Choose **Generate planes** to edit the proposal, or **Check sections** to evaluate it directly. The example produces six 200 × 200 × 8 mm pieces with seven shared seams. The original model keeps its full size.
3. For unequal cuts, unlock a plane, drag its slider or type its position. Distances start at the minimum model corner. Give planes unique names. Generation retains locks. **Reset plan** resets the draft. **Remove saved plan** records a new revision without the plan.
4. Choose a joint. Leave the seam field empty for every interface, enter an ID such as `J1` for one pair, or enter a plane name for all its interfaces. Recheck after each change. The ledger reports the final sizes including projections, material assignments, orientations and fit. The lower viewer shows an exploded assembly. Select a piece to isolate it.
5. Check the assembly order and reassembly report. **Save plan** records the actual plane positions, joint settings and protected regions in a revision. The editor rebuilds the plan when reopened. **Section STL** exports one selected piece or loose key in assembly coordinates. **Export STL** in Design still exports the original whole part. These files are not packed build plates.

### Joint controls

| Style | Geometry and checks |
|---|---|
| Straight seam | Two matching planar surfaces with no added features. Bonding and bond strength are separate decisions. |
| Integral key | A rectangular tongue and matching recessed socket. The key is twice as wide as its thickness. Reach extends the projecting section. |
| Round pin | An integral cylindrical pin and matching socket. Reverse insertion swaps the projecting side. |
| Separate key | A loose rectangular key with a pocket on each side. Reach applies to each half. Insert the key before closing the seam. **Insert key last** demonstrates a trapped connector. |
| Through bolt | Aligned through bores with a reported nominal bolt diameter and grip length. The bolt is purchased hardware. The test screens entry and nut-side obstruction. Thread engagement, head dimensions and wrench access still need engineering checks. |

Clearance applies per side. The planner checks joint wall reserve, pocket containment, protected regions, overlapping joint envelopes, connected solids, assembled size, extra material outside the original and interference. It separates intended gaps and bores from unexpected missing material. Blocked results stay visible for review and disable the panel's save and export controls. A split request sent through chat stores its input recipe. Check the resulting panel for feasibility before treating it as an approved design.

**Protection.** Mark holes, edges or faces in Design. Under **Keep cuts away from features**, enter additional boxes for critical areas, one per line. For example, `Load path=185 100 0 215 150 8` protects X from 185 to 215, Y from 100 to 150 and Z from 0 to 8. Automatic planes can move around protected intervals. A conflicting locked plane is refused. Recheck saved regions after dimension edits. Remove or revise invalid locks before shrinking a part.

**Practical limits.** The local Manifold kernel cuts closed, consistently oriented triangulated solids using axis-aligned planes. STEP inputs use the display mesh. A cut producing disconnected pieces in one cell is rejected. Automatic proposals are heuristics. They account for bed size, orientation and allowances, then check actual sections against exclusions. A blocked proposal can require manual adjustments. Target count describes grid cells and empty cells can reduce the output count. The planner checks selected insertion conflicts and reports assembly order. It does not simulate every motion or certify that a physical joint will fit. Dense plans can exhaust the interactive geometry budget. An unfinished plan cannot be exported. Run 5 covers packing, plate counts, reprints and per-plate 3MF.

## Check a printer and material

Open **Design**, choose a model, then expand **Printer & material**. No printer brand or account is required. The initial 220 × 220 × 250 mm rectangular example has 5 mm of free space on each XY edge. Replace it with your actual usable dimensions. If your dimensions already exclude margins, enter zero for the edge margin.

1. For a circular bed, enter the diameter in X and height in Z. Enter excluded rectangles as **X Y width depth**, measured from the top left of the bed frame in mm. Separate rectangles with semicolons. The nozzle is used for wall screening. The gap between pieces is stored for packing.
2. Choose **As designed**, **Flat** or **All six axis orders**. The first locks XYZ. Flat also tests YXZ. The last choice allows an edge to face down. Brim and support reservations add space on both XY sides. A raft consumes Z height.
3. Choose or type a material family, optional grade and any known density, shrink or overhang limit. Change the family before entering properties. Unspecified values remain unknown. A per-piece override such as `S1=PETG; S2=PLA` is separate from the default stock. Use `whole` for the intact part. A different material does not inherit the default grade's properties.
4. Choose **Check whole part** for a preview. **Save to design** stores a revision. **Save reusable setup** creates a named local copy. **List setups** and **Load settings** copy it into a draft. Saving a project change leaves the reusable setup untouched.

**What the result means.** The check tries orthogonal bounding boxes and translated placements around exclusion zones. For a circular bed every envelope corner must fit. An irregular body or a diagonal placement might fit even when the box fails. The map shows the first passing option or the first rejected orientation. The screen samples inward wall spans and flags downward triangles above the entered overhang angle. The two-nozzle wall warning and the 45° fallback angle are screening assumptions. They do not certify printability. The support reservation is an input, not a generated support toolpath. Material properties are recorded without rescaling geometry. A setup change invalidates prior study keys. No strength result is inferred.

## Try the camera holder

1. In the Windows app, open **Plugins**, select your private **Xel 3D Studio** plugin, update if offered and start a fresh local chat. This source repository does not grant access to the private plugin.
2. Select Xel with `@` and ask “Create a camera holder for a 64 × 38 × 48 mm camera. Use 4 mm walls, 0.5 mm clearance on each side, a pivot 25 mm above the floor and 6 mm holes.” These are example measurements. The assembled holder spans 73 × 38 × 52 mm. The base and both ears use the same thickness and bore diameter.
3. Ask “Change the camera width to 68 mm in this design.” Click **Refresh** in a previously open panel. Change **Depth** to 42 mm by hand, choose **Preview**, then **Save changes**. Preview alone leaves the saved version unchanged.
4. Choose **R1** under **Compare and restore**. Compare the earlier model and dimensions, then choose **Restore as new**. R4 should match R1 while R2 and R3 stay available.
5. Drag to rotate and scroll to zoom. Click a face to select it. For an axis-aligned face, **Edit width**, **Edit depth** or **Edit height** focuses the corresponding overall dimension. Move **Explode** to inspect separate bodies. Choose a section plane and move its slider to see inside. **Export STL** always uses the assembled, unclipped saved design.

If Xel opens on the calibration plate, choose **Design**. The first switch opens a saved camera example. Use **New design** to create a camera holder, panel or box. A chat request can also supply an ordered polygon for extrusion. Use **Open design** to return to a saved project. Save drafts before refreshing, switching projects or closing the panel.

## Other design workflows

| Goal | How to do it |
|---|---|
| Record a missing measurement | Expand **Numbered views, photos and sketches**. Capture the model or add a PNG, JPEG or WebP reference. Circle the feature, place numbered pins, describe it and choose **Need width** or another dimension. Save the view. Select its numbered entry and apply the measurement in mm, or give ChatGPT the view number and value. The reference stays attached to the revision. Photos alone do not supply a reliable scale. |
| Turn a sketch into geometry | Draw a simple closed outline in one freehand stroke. Choose **Extrude last stroke** to start a new profile. Set its exact dimensions. Avoid self-intersections. |
| Save a repeatable edit | Under **Reusable commands**, name and save a dimension set. Reapply it to the same design with **Apply and save**. Each operation creates a revision. Commands contain numbers and labels only. |
| Protect features | Open a **Full-size panel**. The default is 600 × 400 × 8 mm with four 8 mm holes, each inset 20 mm. Select **hole-1**, **hole-4**, **edge-left** and **edge-back** under **Avoid cuts**. Save and reopen. Orange marks identify the selected regions. Face protection also records the picked surface or facet. A protected outer edge can block every transverse seam. Use the hole-only protection for the reference grids. |

## Imports and limits

Use **Import model** in Design. The original source is retained locally. Check units, bounds and holes before printing. Changing the overall dimensions of an import scales its geometry, including any holes. Unequal scaling can turn a circle into an ellipse.

| Input | Current support |
|---|---|
| STEP / STP | A bundled Open CASCADE reader generates display triangles and retains available face groups. The label distinguishes files declaring supported solid entities from surface sources. The source label alone cannot establish watertightness. Resizing operates on the derived geometry. Xel does not recover the original feature tree or export a modified STEP solid from Design. |
| STL / OBJ | Triangle meshes. Unitless coordinates are interpreted as mm. No external materials or textures are loaded. |
| 3MF | Single model XML with core meshes, component instances, units and build transforms. No printer settings, multi-file assemblies or texture reconstruction. |
| DXF / SVG | Extrusion of simple closed outlines. DXF supports straight closed polylines, connected lines and circles. Use plain SVG paths and shapes without linked resources. Verify drawing scale, especially SVG view boxes and unitless drawings. Default extrusion is 4 mm. |

Model files are limited to 8 MiB and 250,000 triangles, with up to 1,024 bodies. The editor expects nonzero dimensions on all three axes for 3D inputs. Reference images up to 16 MiB are rasterized onto the markup canvas. A revision can contain 20 reference views and 50 saved dimension sets. The host can impose smaller transfer limits. Imported meshes are not automatically repaired. Structural testing and physical qualification are outside this run.

## Calibration plates and STEP export

1. Select Xel with `@` and ask “Open a two-hole plate with 8 mm holes, PETG and the right hole as the load surface.” Or open Xel from the sidebar and use **Layout**, **Load surface** and **Material**. The orange ring identifies the bore wall assigned to the load. The dashed line marks the seam.
2. Enter a project name. After the build finishes, select **Save revision**. Change the hole diameter to **12 mm**, select **Rebuild** and save again. Save before switching projects or closing the panel. Rebuilding alone leaves the change in memory.
3. Close the panel, reopen Xel and choose **Open**. Pick the project, select **R1** and **Open revision**. Check the diameter, right-hand assignment and PETG. Choose **Restore as new** to create **R3**. R2 stays available.
4. For STEP export choose **Full plate**, **Left section** or **Right section** and select **Download STEP**. Use **Reopen STEP** with the unchanged full plate file for the displayed revision. Section downloads are separate solids.

**Controls.** Drag up for a more edge-on view or down for a view from above. Drag horizontally to turn the plate. The arrow keys follow the same directions when the model has focus. **Top** and **Isometric** reset the view. While building, try **Pause**, **Resume** or **Cancel**. A static image cannot demonstrate these controls.

### Calibration layouts

| Model | Editable dimensions | Saved manufacturing data |
|---|---|---|
| One hole | Diameter from 2 to 40 mm | One section on one plate. The load region is the centered cylindrical wall. |
| Two holes | Shared diameter from 2 to 32 mm, centers at X = −20 and +20 mm | Two 40 × 50 × 6 mm sections joined at X = 0. Each has a separate plate, stable identity, material and print transform. Left and right refer to model coordinates. |

These layouts are controlled examples. The plugin records the material and load location without calculating strength, verifying printer fit or optimizing cuts. Use Design for adjustable printer settings.

## Storage and recovery

- On Windows, project data normally lives under `%LOCALAPPDATA%\Xel 3D Studio\Projects`. If that environment variable is unavailable, the program uses the user configuration directory. Project names are labels. Paths use generated IDs, file hashes and revision numbers. Back up the entire Projects folder for protection against disk loss.
- Full-size designs use the `Designs` subfolder. Each revision has a checksummed `model.json` containing dimensions, source references, commands and protection marks. Original models and rasterized views are shared by content hash in `Designs/assets`. Back up both the revision folders and the assets together. Views can contain personal photos.
- Each completed calibration revision has a numbered directory with `manifest.json`, `commit.sha256`, `part.step` and, for the pair, `left.step` and `right.step`. The two section files use the same local shape. The manifest assigns distinct assembly positions, IDs and joint references. Print placement is independent of assembly position.
- Xel writes and flushes files in a staging directory and renames the entire directory to publish. Interrupted staging folders are ignored. If a revision fails validation, opening the latest design falls back to the newest intact revision. An explicit request for a damaged version fails. Restoring creates a new revision and preserves the existing history.
- A draft carries the revision it started from. If a second session saves first, Xel refuses the stale save. Reopen the current revision before applying the intended change. A checksum detects accidental damage. This mechanism does not authenticate files or guarantee survival of a disk failure.

## Verification

[Run 4 Windows tests](https://github.com/ManethonSega/Xel-3D-Studio/actions/runs/52220784428) · [Tested revision](https://github.com/ManethonSega/Xel-3D-Studio/commit/8947ff3c7c2494bd6d6bc092563b292828d87ca4) · [Geometry implementation](editor/sections.js) · [Section tests](tests/split_check.py)

| Windows test | Observed result |
|---|---|
| 3 × 2 panel | Six distinct sections and seven seams. The six downloaded STLs had matched directed edges. Their assembly preserved 600 × 400 × 8 mm and all four original bore centers. |
| 6 × 2 panel | Twelve 100 × 200 × 8 mm sections and sixteen seams. |
| Joint reach | A 12 mm tongue increased a 200 mm section to 212 mm. The panel rejected the 2 mm excess. A 6 mm tongue fit at 206 mm. The verified joint added 108 mm³ of tongue material with zero reported unplanned void or interference. |
| Protection | A cut through a protected bore was blocked. A shifted plane cleared it. An explicit thread reserve blocked a conflicting manual cut. Automatic cuts avoided protected intervals. |
| Vertical split | An 80 × 40 × 480 mm box yielded two 80 × 40 × 240 mm exports. |
| Assembly | Checked reverse pin insertion, loose key export, a trapped key, an accessible bolt, an obstructed fastener, inadequate wall thickness, plan save and reload, and the number of visible pieces in the exploded preview. |

Additional local checks covered unequal named planes, protected planar faces and edges, a circular bed, both directions across a complete grid, an irregular extruded profile, a camera holder and two STEP imports. The imported two-hole plate accepted a key and pocket. All these comparisons are digital. Edge ran the panel in a simulated chat host. A live signed-in Windows ChatGPT session and a physical print remain unverified.

The 0.6.0 Windows executable matched the tested build after packaging. SHA-256 `4db16a717747be6f3d0b42ef2dd79928bb03bb74216e0fecb77f99a235eafc10`.

### Run 3 regression evidence

[Run 3 Windows tests](https://github.com/ManethonSega/Xel-3D-Studio/actions/runs/52219545197) · [Printer code](native/print.go) · [Test cases](tests/print_check.py)

The reference panel exceeded the usable rectangle by 390 mm in X and 190 mm in Y. A 251 mm part failed by exactly 1 mm on a 250 mm machine. A 160 mm square failed the corner test on a 210 mm usable circle. Tests included exact fits, margins, rotation, exclusions, shifts, raft, support and brim space, invalid settings, a thin-wall warning, saved presets, grade changes, unknown properties and per-piece overrides. Changing material preserved dimensions and bed size while changing the study key. An additional local search independently checked 600 bed placements. The camera holder returned a sampled span of 4 mm. Changing the overhang threshold from 10° to 90° changed the flagged triangle count from 112 to zero. The panel ran in Edge in a simulated chat host. A live signed-in Desktop session and physical printer were outside this test.

### Run 2 regression evidence

[Windows test results](https://github.com/ManethonSega/Xel-3D-Studio/actions/runs/52213512840) · [Tested code](https://github.com/ManethonSega/Xel-3D-Studio/commit/f041198c5c3d0605498a06fbc62bb7e7c0dec030) · [Editor](editor) · [Tests](tests)

| Check | Evidence |
|---|---|
| Shared editing history | Two separate plugin processes used the same design. A model-side request changed width. The interactive panel previewed and saved depth. Comparing versions showed both changes. Restoring R1 as R4 retained R3. Stale updates and invalid dimensions were rejected. |
| Holder | The STL matched the 73 × 38 × 52 mm envelope. Each directed edge had one reverse edge. Volume matched the analytic design within 0.01%. Sectioning and exploding the view did not change the export. |
| Panel and references | The full-size panel retained two protected holes and two edges. Tests exercised selection, named settings, photo markup, a numbered measurement, sketch extrusion and project switching. |
| File exchange | Tested one example each of STEP, STL, OBJ, 3MF, DXF and SVG. Each was loaded, classified, resized, reopened and measured after STL export. Malformed examples were rejected without replacing the open design. These fixtures do not cover every file variant. |
| Regression | Codex discovered nine tools. The calibration tests exercised movement, STEP round trips, interrupted saves, restoration and recovery. Independent Open CASCADE checks covered five single-hole and four paired-hole cases. |
| Live Desktop | Edge ran the editor inside a simulated chat host. A tool request exercised the model side directly. This does not verify natural-language routing, panel rendering, file permissions or downloads in the owner's signed-in Windows ChatGPT session. No physical print was tested. |

The Run 2 Windows executable matched its tested build. Its SHA-256 is `be6af86ddd2fae3e23a202719b6d31b2575d75849357ba8ef8da5052563a2128`.

**Developer checks.** Use Go 1.26.4, Python 3.12 and Node.js with npm. Run `python native/build.py`, then `python tests/workflow.py`, `python tests/projects.py`, `python tests/loader.py`, `python tests/view.py`, `python tests/view.py --design`, `python tests/view.py --printer`, `python tests/view.py --sections` and `python tests/geometry.py`. The [Windows workflow](.github/workflows/run0.yml) installs test dependencies and packages the plugin. The [lockfile](editor/package-lock.json) pins build and viewer dependencies. The package includes Go and editor notices, the compressed STEP reader and Manifold 3.3.2 for section geometry. The runtime loads these components locally. To rebuild with another compatible reader, update the pinned occt-import-js package and lockfile, then rerun the build.

The local server starts fixed calibration build and measurement roles with temporary working directories, restricted environment variables and a timeout. They run with the current user's OS permissions. The Design editor runs in the embedded panel. Inputs are parsed as data. File transfers use the local plugin, with no external CAD service or metered AI backend. Chat prompts, dimensions and view captions can be visible to ChatGPT.

### Earlier viewer issue

Version 0.2.0 used a startup path the [Codex plugin loader](https://github.com/openai/codex/blob/966b4b198f0ab6743ef3b98460abec5cd198d910/codex-rs/codex-mcp/src/agent_plugin_config.rs#L165-L177) rejected. Since 0.2.1 the package uses `./xel.exe`, supplies the required discovery cache fields and avoids automatically substituting a photo. Version 0.2.2 reversed vertical movement and preserved horizontal controls.

## Product roadmap

Xel 3D Studio is one interactive plugin for **ChatGPT Desktop on Windows**. The roadmap covers design, mechanical testing and preparation for fabrication. The editor can split a finished part. Later runs will arrange those sections across as many plates as needed.

## Product boundaries

- One embedded workspace with **Design**, **Test** and **Build** views. Use the same Windows PC for CAD, analysis, fabrication planning and storage. All user-facing design and review controls stay inside ChatGPT Desktop.
- **Zero mandatory additional AI subscription or API costs.** Use the existing ChatGPT allowance for conversation. No API key, metered AI backend, third-party CAD account, paid solver, hosting subscription or plan upgrade may be required. If the allowance runs out, preserve the project and wait.
- Users enter usable build dimensions and choose printing materials without specifying a manufacturer. Support reusable local setups and project-specific changes.
- Preserve the editable full-size design, including its intended dimensions and mating features. Printing on a smaller machine must never silently shrink it.
- Treat physical fit, printability and structural behavior as separate results. Distinguish failures from missing evidence. Estimates do not certify a printed assembly.

## Integration strategy

| Source | Intended role | Boundary |
|---|---|---|
| [ParCAD](https://github.com/ierehon1905/parcad/tree/78908916b0c456e5ef3411b83eab1f5386228397) | Parametric solids, tagged features, tool integration and mechanical checks | Use the local kernel. Add the imported-solid editing path. |
| [Open3DBuilds](https://github.com/limin112/Open3DBuilds/tree/1086cc4c4dc6f7a3936d0eb2235c5d1f3f8c191e) | Interactive controls, geometry readers, plate layout, templates and instructions | Adapt the controls to the embedded workspace. Extend packing to handle the sections of a finished part. |
| [CLI-CAD](https://github.com/andrewimm/cli-cad/tree/4189adae221d898b20d20b4332011723e11a311f) | Local load cases, static analysis, refinement and diagnostic plots | Adapt the calculations to run locally without requiring a separate installation. Add a separate buckling study. |
| [Aircad plugin](https://github.com/aircadinc/aircad-plugin/tree/ac721455d457fcd2356e557904989e5336487701) | Draft review, repeatable commands and dimensioned drawings | Reimplement the needed operations locally. Its public connector does not include the hosted CAD engine. |

These are research references, not bundled dependencies. Review licenses and distribution requirements before incorporating source. [OpenAI’s plugin documentation](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt) and the [interactive UI specification](https://developers.openai.com/apps-sdk/build/chatgpt-ui) inform Run 0. [Claude 3D Builds](https://support.claude.com/en/articles/19151300-get-started-with-claude-3d-builds) is the workflow benchmark.

## Designing one part across many plates

A **finished part** defines the shape and function the user needs. A **section** is a printable piece of that part. A **joint** describes how sections align, connect or separate. A **plate** groups compatible pieces for one print job. A finished assembly can contain several parts. Each part can have its own split plan.

| User control | Expected behavior |
|---|---|
| Keep whole | Try allowed orientations. If none fit, identify the limiting dimension or exclusion. Preserve the full-size model and offer alternatives. |
| Split automatically | Evaluate cut locations, orientation, joints and packing together. Compare feasible options by seam location, number of joints, plate count, support needs and material use. Explain tradeoffs. |
| Design in sections | Let the user plan seams even when the object fits on one plate. Support a target number of sections, multi-axis grids, named cut planes, unequal sections and locked regions. |
| Edit interactively | Drag or lock cuts, forbid cuts through selected geometry, switch joint style, choose insertion direction and inspect an exploded preview before committing. |
| Arrange plates | Assign sections automatically or move, rotate and lock them by hand. Keep multiple compatible pieces together when they fit. Permit one section per plate when required. Reprint a piece or a plate independently. |

**Assembly and print positions are independent.** Every section has a permanent identity, a position in the finished part and a separate transform on its assigned plate. Repacking changes only print placement. If print orientation changes, rerun affected orientation-dependent checks. Recutting replaces the affected sections and updates their mating partners, labels, studies and instructions.

**Joint design is part of the fit calculation.** Offer straight bonded seams, alignment pins with sockets, keyed or dovetail joints and fastened joints. Account for clearance, remaining wall thickness, engagement, assembly direction, tool access and cumulative tolerance. Include separate connectors in the parts list and plate plan. Apply labels in instructions by default. Physical markings require space and must not interfere with a functional surface.

**No fixed plate count.** Generate and paginate plates as needed. If local resources run out, report the unfinished work and preserve progress. Never omit pieces or report an incomplete job as printable. If protected features prevent a feasible split, show the conflict and request a design choice.

## Reference project for the complete workflow

Use a **600 × 400 × 8 mm panel** on a **220 × 220 × 250 mm** rectangular build volume with a **5 mm margin on each side**. The usable XY footprint is 210 × 210 mm. Keep all sections flat and disable extra support or brim space for the baseline test.

| Design choice | Expected result |
|---|---|
| Lock a 3 × 2 grid with straight seams and no protrusions | Six 200 × 200 × 8 mm sections, six plates, seven shared seam segments. Match each seam to its two neighbors. |
| Lock a 6 × 2 grid with the same outer dimensions | Twelve 100 × 200 × 8 mm sections. With 5 mm spacing, two fit in 205 × 200 mm on each of six plates. Section count and plate count are independent. |
| Extend a 200 mm section by 12 mm along X, with flat, axis-aligned placement locked | A 212 mm span exceeds the 210 mm limit by 2 mm. Flag the problem and propose a recessed connector, separate key or moved seam. Do not silently change a locked seam. |
| Keep the 3 × 2 grid but switch to a 420 × 420 mm bed with the same margins and spacing | Four original sections fit in a 405 × 405 mm footprint. Pack all six on two plates while preserving section identities, seams and assembled size. |
| Reprint only one damaged section | Recreate its geometry, joint interfaces, material and orientation from its saved revision. Keep the remaining sections unchanged and flag incompatible later revisions. |

These are deterministic acceptance fixtures for the stated constraints. They do not predict the optimum for arbitrary parts. Also test a tall part split along Z, an irregular body with protected holes, a circular bed, multiple materials and a plan requiring more than ten plates.

## Run sequence

The runs proceed in order. Each finishes with one integrated demonstration, a short review and a record of what passed, failed or remains unverified. Keep routine checks focused on changed behavior. Run the broader regression set at the complete multi-plate workflow and release milestones.

| Run | Outcome | Depends on |
|---|---|---|
| 0 | Desktop integration and cost feasibility | Existing account and Windows PC |
| 1 | Persistent projects, revisions and geometry exchange | 0 |
| 2 | Parametric design and direct editing | 1 |
| 3 | Printer setup, materials and single-piece fit | 2 |
| 4 | Part segmentation and joint design | 2, 3 |
| 5 | Multi-plate planning and selective reprints | 3, 4 |
| 6 | Mechanical verification, physics and structural studies | 2, 4, 5 |
| 7 | Automatic improvement and physical feedback | 5, 6 |
| 8 | Manufacturing package, drawings and assembly instructions | 5, 6, 7 |
| 9 | Windows installation and full workflow qualification | 0 through 8 |

### Run 0. Prove the desktop workflow and cost boundary

Demonstrate one private plugin with a local tool connection, an embedded interactive 3D view and file transfer. Start a computation, report progress, cancel or resume it and show the result in the conversation. Confirm that the installation works under the existing account.

**Exit test.** Change the diameter of a hole in a simple plate, inspect the updated solid and reopen a downloaded STEP file. Require no separate AI key, paid credits or external CAD endpoint. If the embedded workflow cannot be demonstrated, record the blocker before proceeding.

### Run 1. Preserve the design and every printable derivative

Define project storage, stable part and section IDs, joint relationships, material assignments, print transforms, plate manifests and versioned results. Use isolated workers with locked dependencies. Stage changes and publish complete revisions atomically. Keep arbitrary scripts from user files outside the execution path.

**Exit test.** Transfer a part with two similar holes between workers. Verify its dimensions and load region, refuse ambiguous selections, interrupt an update, restore the last valid revision and discard a stale result.

### Run 2. Create and edit the full-size model

Implemented in 0.4.0. [Verification and remaining live checks](#verification).

Accept prompts, photos, sketches, STEP, STL, OBJ, 3MF, DXF and SVG. Distinguish imported solids from meshes. Collect missing dimensions using numbered reference views. Support hand sketches, typed dimensions, face selection, circled comments, reusable commands, section views, exploded inspection and revision comparison.

**Exit test.** Build a camera holder from measurements. Change it in chat and by hand, restore a revision and verify both methods edit the same model. Open the full-size panel and mark holes and edges that cuts must avoid.

### Run 3. Define printer space and material behavior

Implemented in 0.5.0. [Windows checks and limitations](#verification).

Enter usable X, Y and Z dimensions or a circular diameter and height. Include optional margins, excluded regions, nozzle, spacing and print allowances. Save reusable setups. Select a material family, custom grade or per-piece assignment. Make unknown properties explicit. Evaluate orientations, walls, overhangs, support space and height.

**Exit test.** Reject a 1 mm height excess, detect a circular-bed corner violation and show why the panel cannot print whole. Change material without altering bed size or model dimensions. Invalidate outdated material-dependent studies.

### Run 4. Split a finished part and design its joints

Implemented in 0.6.0. [Windows checks and limitations](#verification).

Create both automatic and user-controlled section plans. Preserve the original geometry as the dimensional reference. Protect mating faces, holes, threads, visible faces and load paths. Generate matching interfaces and separate connectors. Check final section geometry after every joint operation. Preview assembly order and any trapped connector.

**Exit test.** Produce both reference grids, then split a tall part along Z. Move one seam around a protected feature, add a keyed interface and detect the overlong connector case. Verify that nominal outer dimensions and critical feature positions survive reassembly. Compare intended gaps and added joint geometry separately from unintended voids or interference.

### Run 5. Pack, revise and reprint across many plates

Pack actual oriented footprints, including connector projections, supports, brims, separation, keep-out zones and height limits. Respect material and process compatibility. Support locked placements, mixed parts, quantities, independent plate numbering and manual rearrangement. If packing fails, return the affected sections to Run 4’s split planner without changing locked constraints. Produce a provisional plate manifest and per-plate 3MF files.

**Exit test.** Demonstrate both six-plate layouts and the two-plate repack. Interrupt and resume a job with more than ten plates. Verify every required instance occurs exactly once across the production manifest, including loose keys. Reprint a single section without duplicating production quantities. Reopen plates and run the multi-plate regression set.

### Run 6. Verify assembly, motion and strength

Test insertion, retention, release, tool access and cumulative tolerance. Separate kinematic clearance from interactive gravity, contact, pushes and jointed motion. Add static stress, displacement and buckling studies with explicit loads, supports, print direction and material assumptions. Assess joints and fasteners separately. Mark assembly strength inconclusive when connection behavior lacks a defensible model.

**Exit test.** Reject a camera latch with no engagement even when its bracket passes a strength estimate. Demonstrate a moving hinge, a wheeled assembly, a beam and a column. Compare an intact panel with the proposed joined version. Never transfer an intact-part pass to the joined assembly.

### Run 7. Improve proposed designs and incorporate print feedback

Search locally over permitted wall thicknesses, ribs, radii, joint options, orientations, seams and packing. Keep measured geometry, protected regions, chosen material, loads and locked cuts fixed. Show alternatives ranked by stated priorities. Recheck all dependent results. Associate failure photos and measured deviations with the exact printed revision.

**Exit test.** Improve one failing bracket and repair a poor seam fit. Highlight which neighboring pieces must be reprinted and why. Demonstrate that an infeasible constraint set returns a clear explanation without silently relaxing a requirement.

### Run 8. Deliver a reproducible build package

Export the editable project, full assembled STEP for solids, individual section files, numbered 3MF plates, printable STL files, a plate map, dimensioned drawings, hardware and material lists, and illustrated assembly steps. Include sequence, mating IDs, fastener access and orientation. Provide 1:1 paper templates and cut lists for suitable non-printed designs. Review what is included before sharing an editable copy or static review sheets.

**Exit test.** Reopen the assembly and every plate in an independent CAD or slicer check. Trace each printed piece to its joint and assembly position. Verify a replacement package, a scale-marked sheet template and an archive that excludes original photos and deleted components.

### Run 9. Qualify the complete Windows installation

Package the local dependencies, licenses, notices, backup and recovery process. Verify the embedded controls, cancellation, resumption, revision recovery and cost boundary on a clean Windows installation. Audit worker network access with no paid credentials configured. Record actual memory, time and storage requirements. Keep digital checks distinct from physical results.

**Exit test.** Complete the panel, camera mount, moving mechanism and non-printed template workflows end to end. Physically print a mating coupon and a representative multi-plate assembly, measure fit and verify a replacement piece. Report any unavailable physical evidence as outstanding. Release only against the demonstrated scope.
