# Xel 3D Studio

**Run 1 · Version 0.3.0 · ChatGPT Desktop on Windows x64**

Save and reopen local designs in the interactive viewer. Each saved revision contains the full STEP part, the printable sections, their placement and material, the selected load surface and the measured dimensions. The current model is an 80 × 50 × 6 mm plate with one centered hole or two equal holes. More general editing is planned for Run 2.

## Try it in ChatGPT Desktop

1. Open **Plugins** in the Windows app. Select the private **Xel 3D Studio** plugin, update if offered, then start a new local chat. This repository does not grant access to the private plugin.
2. Select Xel with `@` and ask “Open a two-hole plate with 8 mm holes, PETG and the right hole as the load surface.” Or open Xel from the sidebar and use **Layout**, **Load surface** and **Material**. The orange ring identifies the bore wall assigned to the load. The dashed line marks the seam.
3. Enter a project name. After the build finishes, select **Save revision**. Change the hole diameter to **12 mm**, select **Rebuild** and save again. Save before switching projects or closing the panel. Rebuilding alone leaves the change in memory.
4. Close the panel, reopen Xel and choose **Open**. Pick the project, select **R1** and **Open revision**. Check the diameter, right-hand assignment and PETG. Choose **Restore as new** to create **R3**. R2 stays available.
5. For STEP export choose **Full plate**, **Left section** or **Right section** and select **Download STEP**. Use **Reopen STEP** with the unchanged full plate file for the displayed revision. Section downloads are separate solids.

**Controls.** Drag up for a more edge-on view or down for a view from above. Drag horizontally to turn the plate. The arrow keys follow the same directions when the model has focus. **Top** and **Isometric** reset the view. While building, try **Pause**, **Resume** or **Cancel**. A static image cannot demonstrate these controls.

## Scope of the first project format

| Model | Editable dimensions | Saved manufacturing data |
|---|---|---|
| One hole | Diameter from 2 to 40 mm | One section on one plate. The load region is the centered cylindrical wall. |
| Two holes | Shared diameter from 2 to 32 mm, centers at X = −20 and +20 mm | Two 40 × 50 × 6 mm sections joined at X = 0. Each has a separate plate, stable identity, material and print transform. Left and right refer to model coordinates. |

These layouts are controlled examples. The plugin records the material and load location without calculating strength, verifying printer fit or optimizing cuts. Flexible printer settings and general splitting are later runs.

## Storage and recovery

- On Windows, project data normally lives under `%LOCALAPPDATA%\Xel 3D Studio\Projects`. If that environment variable is unavailable, the program uses the user configuration directory. Project names are labels. Only generated IDs and revision numbers form paths. Back up the entire Projects folder for protection against disk loss.
- Each completed revision has a numbered directory with `manifest.json`, `commit.sha256`, `part.step` and, for the pair, `left.step` and `right.step`. The two section files use the same local shape. The manifest assigns distinct assembly positions, IDs and joint references. Print placement is independent of assembly position.
- Xel writes and flushes files in a staging directory and renames the entire directory to publish. Interrupted staging folders are ignored. If a revision fails validation, opening the latest design falls back to the newest intact revision. An explicit request for a damaged version fails. Restoring creates a new revision and preserves the existing history.
- A draft carries the revision it started from. If a second session saves first, Xel refuses the stale save. Reopen the current revision before applying the intended change. A checksum detects accidental damage. This mechanism does not authenticate files or guarantee survival of a disk failure.

## Verification

[Windows test results](https://github.com/ManethonSega/Xel-3D-Studio/actions/runs/52190336788) · [Windows source](native) · [Plugin files](xel-3d-studio) · [Tests](tests)

| Check | Evidence |
|---|---|
| Geometry transfer | Separate build and measurement processes exchanged the part and its two printable derivatives. The reader checked the cylinder coordinates, edges, dimensions and named surface. An unnamed or ambiguous choice failed. |
| Recovery | A test build exited immediately before publication. A fresh process read the previous version. A separate client’s stale update was refused. The test restored R1 as R3, damaged a section in R3, recovered R2 and saved R4. |
| Independent geometry | Open CASCADE checked five single-hole dimensions and four paired diameters, including the endpoints. Each pair's two solids matched the full volume together. |
| Interactive workflow | An automated panel test exercised all drag and arrow directions, ambiguous selection, material assignment, saves, restoration, section export and full STEP download and reopen in a simulated chat. |
| Actual Windows chat | The user reported interactive movement before Run 1. Live confirmation of the vertical direction, file round trip, local persistence and restore under the existing account is still pending. The simulated host cannot confirm these. |

**Runtime and cost.** The private plugin bundles the Windows program and STEP templates. It has no network calls, AI key, paid backend, remote desktop connection or external viewer. ChatGPT's ordinary plan limits still apply. The program starts fixed build and measurement roles as separate processes with temporary working directories, restricted environment variables and a timeout. They run with the current user's OS permissions. They accept data through standard input and never run commands from project files.

**Developer checks.** Use the pinned Go 1.26.4 toolchain and Python 3.12. Run `python native/build.py`, `python tests/workflow.py`, then `python tests/projects.py`. The [Windows workflow](.github/workflows/run0.yml) also verifies Codex discovery, the interactive panel and independent CAD geometry. The application uses the Go standard library. The test dependencies are separate from the plugin.

### Earlier viewer issue

Version 0.2.0 used a startup path the [Codex plugin loader](https://github.com/openai/codex/blob/966b4b198f0ab6743ef3b98460abec5cd198d910/codex-rs/codex-mcp/src/agent_plugin_config.rs#L165-L177) rejected. Since 0.2.1 the package uses `./xel.exe`, supplies the required discovery cache fields and avoids automatically substituting a photo. Version 0.2.2 reversed vertical movement and preserved horizontal controls.

## Product roadmap

Xel 3D Studio is planned as one interactive plugin for **ChatGPT Desktop on Windows**. A user can describe a physical object, refine exact dimensions, test a mechanism, and prepare the design for fabrication. A single finished part can be designed from the beginning for printing in sections across as many build plates as the job requires.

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

Accept prompts, photos, sketches, STEP, STL, OBJ, 3MF, DXF and SVG. Distinguish imported solids from meshes. Collect missing dimensions using numbered reference views. Support hand sketches, typed dimensions, face selection, circled comments, reusable commands, section views, exploded inspection and revision comparison.

**Exit test.** Build a camera holder from measurements. Change it in chat and by hand, restore a revision and verify both methods edit the same model. Open the full-size panel and mark holes and edges that cuts must avoid.

### Run 3. Define printer space and material behavior

Enter usable X, Y and Z dimensions or a circular diameter and height. Include optional margins, excluded regions, nozzle, spacing and print allowances. Save reusable setups. Select a material family, custom grade or per-piece assignment. Make unknown properties explicit. Evaluate orientations, walls, overhangs, support space and height.

**Exit test.** Reject a 1 mm height excess, detect a circular-bed corner violation and show why the panel cannot print whole. Change material without altering bed size or model dimensions. Invalidate outdated material-dependent studies.

### Run 4. Split a finished part and design its joints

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
