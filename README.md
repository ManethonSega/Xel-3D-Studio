![Xel 3D Studio. CAD, motion and 3D printing. A camera holder with a 73 mm outside width.](docs/studio.svg)

<p align="center">
  <strong>Plugin 0.42.0</strong> &nbsp; · &nbsp; Engine 0.42.0 &nbsp; · &nbsp; Windows x64 &nbsp; · &nbsp; Linux x86-64 &nbsp; · &nbsp; STEP / STL / 3MF
</p>
<p align="center">
  <a href="#choose-how-to-open-xel">Get Xel</a> &nbsp; · &nbsp;
  <a href="#first-project">First project</a> &nbsp; · &nbsp;
  <a href="docs/Run36.md">Compare alternatives</a> &nbsp; · &nbsp;
  <a href="docs/Run35.md">Invent from a goal</a> &nbsp; · &nbsp;
  <a href="docs/Run34.md">Fittings</a> &nbsp; · &nbsp;
  <a href="docs/Gallery.md">Plugin gallery</a> &nbsp; · &nbsp;
  <a href="docs/Guide.md">Illustrated guide</a> &nbsp; · &nbsp;
  <a href="docs/Tools.md">Build and tools</a> &nbsp; · &nbsp;
  <a href="docs/Run33.md">Desktop setup</a> &nbsp; · &nbsp;
  <a href="docs/Run32.md">Browser setup</a> &nbsp; · &nbsp;
  <a href="CHANGELOG.md">Changelog</a>
</p>

**Xel 3D Studio** builds and checks printable parts and moving assemblies. Use the editor directly or describe a design in ChatGPT. Inspect the geometry, revise dimensions and lay out the parts on your printer’s build plates. CAD, simulation and slicing run on your computer.

## Compare up to five designs

**New in [Run 36](docs/Run36.md)** · Open **Projects → Explore a product → Invent from a goal**. Select **5** under **Alternatives** or ask Xel in ChatGPT Desktop for five designs. The original three-result workflow remains the default.

> Design five 85 mL vessels with a 32 mm mouth and a height under 95 mm. Compare filament use and print time. Check whether each holds 83 to 87 mL if the radius and depth each vary by 0.1 mm.

[![Five checked vessels, print estimates and capacity ranges in the Xel editor](docs/screenshots/run36/Compare.png)](docs/Run36.md#decide-between-five-vessels)

The first design uses the least filament. The fifth saves 14 mm of height. Change priorities without rebuilding, verify an alternative from the catalogue or open a saved study and export your choice. The STEP, STL and 3MF files remain available for each checked option.

| [Review an exterior change](docs/Run36.md#check-a-silhouette) | [Compare straight sections](docs/Run36.md#compare-straight-sections) |
| --- | --- |
| [![Original vessel, proposed revision and changed pixels](docs/screenshots/run36/Silhouette.png)](docs/screenshots/run36/Silhouette.png) | [![Five beam sections with displacement and slicing estimates](docs/screenshots/run36/Section.png)](docs/screenshots/run36/Section.png) |
| Lock the neck, compare three angles and keep either version. | Compare beam and calibrated estimates for a fixed 80 mm test arm. |

## Invent from a goal

Give Xel the functions you need together. For example, a moving sorting head needs a grip for a tag and a small cup for loose parts. Xel chooses the linkages, spring geometry, cavity profile and connecting material. It checks the joined STEP, slices the plates and saves its preferred design as a new project.

[![Three moving carriers with a flexible grip and a 55 mL chamber](docs/screenshots/run35/combined/01.png)](docs/Run35.md#combine-several-goals)

In ChatGPT Desktop, describe the purpose and dimensions. In the browser, open **Projects → Explore a product → Invent from a goal**, enter the lines below together, then select **Invent and save**.

```text
Move a sorting head 21 mm right in 32 degrees within 2 mm
Grip a tag 16 mm with 2.2 N per side
Hold 55 mL with a 34 mm opening under 80 mm
```

Select **Inspect goal** to examine the motion, grip or capacity. The 21 mm target applies at the attachment axis. The carrier also rotates, so its outer edges follow different paths. Check the indicated swept space before mounting it.

[View the working editor](docs/screenshots/run35/combined/Editor-01.png) · [Ten combined briefs](docs/Run35.md#combined-trials) · [Build and test limits](docs/Run35.md#limits-and-assumptions)

You can also try any single goal.

| Try this goal | Inspect the result |
| --- | --- |
| Move a shuttle 23 mm right in 38 degrees within 2 mm | [Follow the linkage through its stroke](docs/screenshots/run35/Editor-motion.png) |
| Flex a key 1.8 mm under 1.4 N using 2150 MPa | [Check predicted displacement and strain](docs/screenshots/run35/Editor-elastic.png) |
| Grip a book 32 mm thick with 4 N per side | [Compare pad spacing as load changes](docs/screenshots/run35/Editor-grip.png) |
| Store 440 mL with a 72 mm opening below 130 mm | [Check the fill level and opening](docs/screenshots/run35/Editor-capacity.png) |

**What is automatic?** The solver searches for layouts and ranks feasible designs without a product template. Combine spring arms, grips, measured volumes, pockets and locating pins on one shared body with an optional planar drive. The saved STEP shows the product at rest. Keep the study ID to reopen the motion, load or fill diagram and download the complete package. Test forces, durability and fluid tightness on a prototype.

[See ten examples and measurements](docs/Run35.md#ten-new-trials) · [Input ranges and assumptions](docs/Run35.md#limits-and-assumptions) · [Release verification](docs/Run35.md#release-verification)

## Explore a product

Have dimensions but no model? In **Projects → Explore a product → Explore fittings**, specify what needs to fit. Xel searches arrangements and builds three alternatives. Compare the actual parts in two views, refine one while locking its mating dimensions, then save a new STEP project or download the checked STEP, STL and 3MF package.

[![Three layouts for one ink pot and two pipettes, shown in perspective and plan](docs/screenshots/run34/02.png)](docs/Run34.md)

**Try it in ChatGPT Desktop**

> Make a station for a 34 mm ink pot and two 9 mm pipettes. Seat the pot 10 mm deep and the pipettes 18 mm deep. Compare three layouts and widen the narrow connections on one of them.

In standalone mode, enter [two lines of fit requirements](docs/Run34.md#try-the-ink-station). This search covers one-piece products with 2 to 12 top-access sockets, drains, through guides or locating pins. It uses no predefined product models. The existing assembly and sculpting tools remain available for other shapes.

[See all ten briefs and revisions](docs/Run34.md#ten-design-reviews) · [Open the new editor screenshot](docs/screenshots/run34/Explore.png) · [Inspect a bracket on Linux](docs/screenshots/Run33-Linux.png) · [Inspect a bracket on Windows](docs/screenshots/Run33-Windows.png)

## Choose how to open Xel

**For ChatGPT without a tunnel**, select Xel in a local thread in the desktop app. Windows and Linux use the same private plugin. It launches the native program for your computer and checks the engines when you open the workspace.

| Mode | Windows x64 | Linux x86-64 |
| --- | --- | --- |
| **ChatGPT Desktop** | [Open the plugin](docs/Run33.md#open-the-plugin) | [Install prerequisites](docs/Run33.md#linux-prerequisites), then [open the plugin](docs/Run33.md#open-the-plugin) |
| **Standalone browser** | Extract the [Windows package](docs/Run32.md#windows) and open **Start Xel.cmd** | Extract the [Linux package](docs/Run32.md#linux) and run `./xel web` |
| **ChatGPT website** (optional) | [Private MCP connection](docs/Run32.md#connect-chatgpt-web) | [Private MCP connection](docs/Run32.md#connect-chatgpt-web) |

[**Windows download**](https://github.com/ManethonSega/Xel-3D-Studio/actions/runs/53306547439/artifacts/18469347735) · [**Linux download**](https://github.com/ManethonSega/Xel-3D-Studio/actions/runs/53306547439/artifacts/18469915753) · [Latest builds](https://github.com/ManethonSega/Xel-3D-Studio/actions/workflows/run32.yml) · [Build from source](docs/Tools.md#build-from-source) · [Back up your projects](docs/Run32.md#storage-and-recovery)

Sign in to GitHub for downloads. Extract the platform archive inside the Actions ZIP to run standalone. The separate `xel-3d-studio.zip` contains the desktop plugin.

Standalone works without a ChatGPT account and has no built-in language model. Only the optional ChatGPT website connection uses the Run 32 tunnel launcher. Desktop and standalone both support automatic engine setup and repair.

## First project

**In the editor**, open **Calibration**. Change the hole diameter to **12 mm**, rebuild, export STEP and reopen the downloaded file. Check for **File matches this build**. [Full walkthrough](docs/Run32.md#start-without-chatgpt)

**In ChatGPT**, start with a design brief. Try the camera holder in the drawing above. The dimensions are examples in millimetres.

> Make a holder for a 64 × 38 × 48 mm camera. Use 4 mm walls and base, 0.5 mm clearance on each side and 6 mm holes. Set the pivot 25 mm above the inside floor. Show me the space between the ears before I export.

1. In **Design**, check for a **65 mm** opening and an outside size of **73 × 38 × 52 mm**. Measure between the inside faces.
2. Change the camera width to **68 mm**. **Preview** should show **77 mm** overall. Save and compare the two revisions.
3. In **Prepare**, enter your printer dimensions and check fit. In **Export**, save the full-size STL. Check the holes and test the fit before printing the final part.

[Open the camera holder in the printer view](docs/screenshots/Workspace-printer.png) · [Troubleshoot setup](docs/Guide.md#projects-and-setup)

## Choose a workflow

| What do you want to make? | Start here |
| --- | --- |
| A rigid part from mating dimensions | [Compare concepts and refine a checked design](docs/Run34.md) |
| A part that fits existing hardware | [Import a model, recognise features, sketch and check bores](docs/Guide.md#parts-and-imports) |
| A product inspired by a drawing | [Fit views, compare shapes and refine a surface](docs/Guide.md#shape-and-reference-review) |
| A mechanism that moves to a target | [Assemble parts, choose joints and test motion](docs/Guide.md#assemblies-and-motion) |
| A lighter or stiffer component | [Apply loads, compare revisions and record a print test](docs/Guide.md#loads-and-improvements) |
| A large print on a small bed | [Protect features, split the model and arrange plates](docs/Guide.md#print-preparation) |
| A replacement part or a complete print project | [Choose an export, verify the file and reprint](docs/Guide.md#files-and-reprints) |

| [Shape alternatives](docs/Guide.md#shape-and-reference-review) | [Planetary drive](docs/Guide.md#assemblies-and-motion) | [Support reduction](docs/Guide.md#print-preparation) |
| :---: | :---: | :---: |
| [![Leaf lamp and reference views](docs/screenshots/Run29-Lamp-studio.png)](docs/screenshots/Run29-Lamp-studio.png) | [![Planetary transmission showing the gear train and carrier](docs/screenshots/Joint-gearbox.png)](docs/screenshots/Joint-gearbox.png) | [![Vise with the result of a print trial](docs/screenshots/DfAM-vise.png)](docs/screenshots/DfAM-vise.png) |

## What has been tested

### Physical validation

**Successful prints reported on 2 January 2027.** A user printed several designs from Xel 3D Studio and reported that every part worked as intended and the print quality was high. The report covers those designs. Measured tolerances, load limits and long-term durability remain open.

### Automated checks

The [matched timing study](https://github.com/ManethonSega/Xel-3D-Studio-Experimental/blob/main/results/Run36/timing.md) compared the optimized execution path with 0.41.0 for the same three checked designs per brief. Across 20 briefs, median time saved was **17.0% on Windows and 17.6% on Linux** from cold starts. Repeating an identical brief in a warm session saved **71.8% and 71.0%**, respectively. These measurements cover the timing build before the new interface and final publication changes. In a [separate release benchmark](https://github.com/ManethonSega/Xel-3D-Studio-Experimental/blob/main/results/Run36/cost.md), the five-vessel example took a median of 27.29 seconds on Windows and 16.90 seconds on Linux from a cold start. Identical repeats took 4.45 and 3.46 seconds.

[Run 36](docs/Run36.md) adds packaged Windows and Linux tests for five-way comparison, selection, cancellation, project recovery and browser downloads. In [12 new briefs](https://github.com/ManethonSega/Xel-3D-Studio-Experimental/blob/main/run36/transfer.json), both platforms delivered 30 verified designs across 10 feasible briefs and refused both impossible requests without creating projects. Both silhouette references kept their original design. [Windows measurements](https://github.com/ManethonSega/Xel-3D-Studio-Experimental/blob/main/results/Run36/53306601514-1/Windows-transfer/results.json) · [Linux measurements](https://github.com/ManethonSega/Xel-3D-Studio-Experimental/blob/main/results/Run36/53306601514-1/Linux-transfer/results.json) · [Benchmarks, rollback and scope](https://github.com/ManethonSega/Xel-3D-Studio-Experimental/tree/main/results/Run36)

[Run 35](docs/Run35.md) checks ten single goals and ten combined briefs on Windows and Ubuntu 24.04. Tests measure linkage trajectories, independently calculate beam deflection, probe grip gaps and integrate cavity volumes from STL. [Results and build artifacts](https://github.com/ManethonSega/Xel-3D-Studio/actions/runs/53190702965)

[Run 34](docs/Run34.md#what-was-tested) passed on Windows and Ubuntu 24.04 with **10 new briefs, 30 initial designs and 10 revisions per platform**. The tests reopen STEP, measure exported STL geometry, read 3MF with an independent library, slice each design and exercise browser export and project recovery. [Windows and Linux results](https://github.com/ManethonSega/Xel-3D-Studio/actions/runs/53151041732) · [Recorded visual reviews](tests/run34_reviews.json) · [Release checks and binary hashes](docs/Run34.md#release-verification)

The trials use explicit functional translations and replay critiques from inspection of the Linux views. They do not measure unrestricted prompt understanding, physical strength or independent aesthetic approval.

[Run 33](docs/Run33.md#what-the-tests-cover) passed on Windows and Ubuntu 24.04 with all 19 tools, native Save As, automatic installation and repair, and standalone browser workflows. [View both jobs](https://github.com/ManethonSega/Xel-3D-Studio/actions/runs/53027928147). Signed-in ChatGPT Desktop sessions still need verification on both platforms.

[Run 32](docs/Run32.md#integration-and-tests) covers the two browser packages, MCP discovery, CAD correction, saved model loading and STEP round trips. [Both Run 32 jobs passed](https://github.com/ManethonSega/Xel-3D-Studio/actions/runs/53015646842) on 31 December 2026. Compare the saved bracket in [Windows Edge](docs/screenshots/Run32-Windows.png) and [Linux Chromium](docs/screenshots/Run32-Linux.png). Live account access and the ChatGPT web widget still need verification on a connected host.

**0.36.0** adds editable profiles, linked dimensions and section comparisons against a reopened STEP assembly. The Windows suite passed **56 scripted trials across 26 briefs**. **None of the five artwork reconstructions met all original visual criteria.** A passing trial can mean the software correctly flagged a mismatch.

The earlier Windows trials used a simulated host in Edge. Signed-in Desktop behaviour and independent visual approval remain unverified. Check critical clearances and loads on a prototype.

[56 trial records](docs/Run31-trials.csv) · [Known limits](docs/Run31-results.md) · [Earlier comparisons](docs/Trials.md) · [Windows checks](https://github.com/ManethonSega/Xel-3D-Studio/actions)

---

Xel adapts [Open3DBuilds](https://github.com/limin112/Open3DBuilds/tree/1086cc4c4dc6f7a3936d0eb2235c5d1f3f8c191e). Copyright 2026 The Open3DBuilds contributors. [Apache 2.0 for Open3DBuilds](editor/open3d/LICENSE) · [NOTICE](editor/open3d/NOTICE) · [Third-party credits](editor/open3d/THIRD_PARTY_NOTICES.md) · [Go license](xel-3d-studio/GO-LICENSE.txt) · [Engine sources](CHANGELOG.md#integration-strategy)
