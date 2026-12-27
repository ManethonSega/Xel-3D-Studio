# Xel 3D Studio

**Run 0 remains open. Version 0.2.2 targets local chats in ChatGPT Desktop on Windows x64.**

The prototype makes one 80 × 50 × 6 mm plate. You can rotate it, change the central hole from 2 to 40 mm and export a STEP file. The rest of the roadmap, including printer profiles, materials and splitting a part across plates, remains planned.

**Controls in 0.2.2.** Drag up to tilt the plate toward an edge-on view. Drag down for a view from above. Left and right are unchanged. The arrow keys follow the same directions when the model has focus.

## Try it in ChatGPT Desktop on Windows

1. In ChatGPT for Windows, open **Plugins**, find the private **Xel 3D Studio** plugin and check for version **0.2.2**. Install or update if offered. Start a new local chat. This repository does not grant access to the private plugin.
2. Select **Xel 3D Studio** with `@` and ask “Show the plate with an 8 mm hole.” Alternatively, look for Xel in the sidebar or the conversation’s content tabs. Both entrypoints request the default 8 mm plate. Check that you can drag to rotate it inside ChatGPT. Try **Pause** and **Resume** while it builds. If it finishes first, select **Rebuild**.
3. Enter **12** for **Hole diameter**, select **Rebuild** and compare **Top** and **Isometric** views. The hole should widen while the outer dimensions stay fixed. Volume should fall from 23,698.41 to 23,321.42 mm³.
4. Select **Download STEP**, then **Reopen STEP** and choose the file you just saved. Expect **Reopened · 1 solid · Ø 12 mm** in the chat view. Ask ChatGPT to confirm the final diameter.

**What counts as success.** Dragging the part must change its angle inside ChatGPT. A picture or STEP link alone fails this check. If the panel is missing, record the installed version and the exact message. Keep Windows security settings unchanged.

### Why version 0.2.0 showed a photo

The old startup command used `${PLUGIN_ROOT}/xel.exe`. The [Codex plugin loader](https://github.com/openai/codex/blob/966b4b198f0ab6743ef3b98460abec5cd198d910/codex-rs/codex-mcp/src/agent_plugin_config.rs#L165-L177) requires a bare executable name or a path that begins with `./`. The original test substituted the variable itself, masking the failure. With no interactive tool, the previous instructions sent ChatGPT to the static preview command.

Version 0.2.1 uses `./xel.exe` and supplies the cache duration and scope required for [MCP discovery](https://modelcontextprotocol.io/specification/2026-07-28/schema#discoverresult). Opening a plate requests the interactive tool and no longer returns a PNG or automatically runs a preview command. The new [discovery test](tests/loader.py) installs a temporary copy through Codex and checks the tools and view that the host actually discovers.

## What has been tested

| Check | Result |
|---|---|
| Packaged plugin on Windows | Started from a folder with spaces. Verified progress, pause, resume, cancellation, decimal input, file matching and rejection of the wrong file. |
| Interactive controls | Passed in a simulated chat window on Windows. Changed the hole from 8 to 12 mm, dragged the model, changed views, downloaded and reopened the file. |
| STEP geometry | Open CASCADE independently confirmed one valid solid, the outside dimensions, volume and through-hole at 2, 8, 9.375, 12 and 40 mm. |
| Plugin discovery | The corrected package registered all four tools, the plate view and the sidebar and conversation entrypoints in the Windows Codex test. |
| Signed-in Windows app | The user confirmed interactive movement in 0.2.1 and requested the vertical reversal in 0.2.2. The live checks for the new direction, editing, download and reopen on the existing plan remain open. |

[Windows test results](https://github.com/ManethonSega/Xel-3D-Studio/actions/runs/52188872933) · [Windows source](native) · [Plugin files](xel-3d-studio) · [ChatGPT panels](https://developers.openai.com/plugins/build/extensions) · [Verification code](tests) · [OpenAI plugin availability](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt)

**What runs on your PC.** The plugin ships a Windows x64 program that ChatGPT starts in the background. The program and panel have no network calls, third-party viewer, AI key, paid API, remote desktop connection or PowerShell dependency. ChatGPT itself still uses the account’s normal allowance. The plugin does not open a browser.

**For developers.** To reproduce the package on Windows x64, use Go 1.26.4 and Python 3.12. Run `python native/build.py` followed by `python tests/workflow.py` from the repository root. This creates `build/xel-3d-studio.zip`. The [Windows workflow](.github/workflows/run0.yml) also runs the simulated host and independent solid checks. End users do not need the development tools.

**Prototype limits.** The preview and STEP template describe this one plate. Reopen checks the exact file from the same build and measures its geometry using a reader specific to that template. General STEP import, persistent projects and arbitrary shapes are outside Run 0. Job history stays in memory and expires when the local process exits.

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
