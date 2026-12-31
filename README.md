![Xel 3D Studio. CAD, motion and 3D printing. A camera holder with a 73 mm outside width.](docs/studio.svg)

<p align="center">
  <strong>0.36.1</strong> &nbsp; · &nbsp; ChatGPT Desktop for Windows x64 &nbsp; · &nbsp; STEP / STL / 3MF
</p>
<p align="center">
  <a href="#first-project">First project</a> &nbsp; · &nbsp;
  <a href="docs/Guide.md">Illustrated guide</a> &nbsp; · &nbsp;
  <a href="docs/Tools.md">Build and tools</a> &nbsp; · &nbsp;
  <a href="docs/Run31-results.md">Test results</a> &nbsp; · &nbsp;
  <a href="CHANGELOG.md">Changelog</a>
</p>

**Xel 3D Studio** turns a design brief into editable parts and assemblies. Describe the fit in chat, inspect the geometry in the workspace, then arrange the parts on your printer’s build plates. The CAD, simulation and slicing tools run on your PC.

![The Index driver in Xel. A fluted handle is shown beside the views and sections used to inspect it.](docs/screenshots/Run31-Driver-workspace.png)

*Index grip, Windows test workspace.* [See what changed inside the grip](docs/screenshots/Run31-driver-review.webp) or [follow the editing walkthrough](docs/Run31.md).

## First project

**Access.** This is the public source repository for a private plugin. If you have access, select **Xel 3D Studio** in ChatGPT Desktop and open **About**. For the Windows build, see [package and source instructions](docs/Tools.md#windows-package). Downloading the repository does not enable the plugin in your account.

**Setup.** Allow about **899 MB** of downloads on a clean Windows PC, plus space for extraction. Wait for the engine checks to finish. ChatGPT handles new requests and visual critiques under your existing usage limits. Xel needs no separate AI key or CAD subscription.

Try the camera holder in the drawing above. The dimensions are examples in millimetres.

> Make a holder for a 64 × 38 × 48 mm camera. Use 4 mm walls and base, 0.5 mm clearance on each side and 6 mm holes. Set the pivot 25 mm above the inside floor. Show me the space between the ears before I export.

1. In **Design**, check for a **65 mm** opening and an outside size of **73 × 38 × 52 mm**. Measure between the inside faces.
2. Change the camera width to **68 mm**. **Preview** should show **77 mm** overall. Save and compare the two revisions.
3. In **Prepare**, enter your printer dimensions and check fit. In **Export**, save the full-size STL. Check the holes and test the fit before printing the final part.

[Open the camera holder in the printer view](docs/screenshots/Workspace-printer.png) · [Troubleshoot setup](docs/Guide.md#projects-and-setup)

## Choose a workflow

| What do you want to make? | Start here |
| --- | --- |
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

**0.36.0** adds editable profiles, linked dimensions and section comparisons against a reopened STEP assembly. The Windows suite passed **56 scripted trials across 26 briefs**. **None of the five artwork reconstructions met all original visual criteria.** A passing trial can mean the software correctly flagged a mismatch.

The tests used a simulated host in Edge. Signed-in Desktop behaviour, independent visual approval and physical prints remain unverified. Check critical clearances and loads on a prototype.

[56 trial records](docs/Run31-trials.csv) · [Known limits](docs/Run31-results.md) · [Earlier comparisons](docs/Trials.md) · [Windows checks](https://github.com/ManethonSega/Xel-3D-Studio/actions)

---

Xel adapts [Open3DBuilds](https://github.com/limin112/Open3DBuilds/tree/1086cc4c4dc6f7a3936d0eb2235c5d1f3f8c191e). Copyright 2026 The Open3DBuilds contributors. [Apache 2.0 for Open3DBuilds](editor/open3d/LICENSE) · [NOTICE](editor/open3d/NOTICE) · [Third-party credits](editor/open3d/THIRD_PARTY_NOTICES.md) · [Go license](xel-3d-studio/GO-LICENSE.txt) · [Engine sources](CHANGELOG.md#integration-strategy)
