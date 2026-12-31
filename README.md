![Xel 3D Studio. CAD, motion and 3D printing. A camera holder with a 73 mm outside width.](docs/studio.svg)

<p align="center">
  <strong>0.37.0</strong> &nbsp; · &nbsp; Windows x64 &nbsp; · &nbsp; Linux x86-64 &nbsp; · &nbsp; STEP / STL / 3MF
</p>
<p align="center">
  <a href="#choose-how-to-open-xel">Get Xel</a> &nbsp; · &nbsp;
  <a href="#first-project">First project</a> &nbsp; · &nbsp;
  <a href="docs/Guide.md">Illustrated guide</a> &nbsp; · &nbsp;
  <a href="docs/Tools.md">Build and tools</a> &nbsp; · &nbsp;
  <a href="docs/Run32.md">Browser setup</a> &nbsp; · &nbsp;
  <a href="CHANGELOG.md">Changelog</a>
</p>

**Xel 3D Studio** builds and checks printable parts and moving assemblies. Use the editor directly or describe a design in ChatGPT. Inspect the geometry, revise dimensions and lay out the parts on your printer’s build plates. CAD, simulation and slicing run on your computer.

![A bracket reopened from STEP in Xel on Linux, with the six measured checks and editable dimensions.](docs/screenshots/Run32-Linux.png)

*Run 32 in Chromium on Linux. Changing the pin radius to 3.3 mm gives the bracket a 6.6 mm horizontal bore.* [Open the illustrated guide](docs/Guide.md) · [See the assembly workspace](docs/screenshots/Run31-Driver-workspace.png)

## Choose how to open Xel

| Mode | Start here | What you need |
| --- | --- | --- |
| **Windows browser** | Extract the Windows package and open **Start Xel.cmd**. [Instructions](docs/Run32.md#windows) | Windows x64 and a browser |
| **Linux browser** | Run `python3.12 install.py` once, then `./xel web`. [Instructions](docs/Run32.md#linux) | Ubuntu 24.04 x86-64 or compatible Linux |
| **ChatGPT web** | Run the [private connection launcher](docs/Run32.md#connect-chatgpt-web) on either host. Choose the matching tunnel in ChatGPT. | Custom MCP access, a private tunnel and a tunnel runtime credential |
| **ChatGPT Desktop** | Select the private **Xel 3D Studio** plugin. [Desktop package](docs/Tools.md#windows-package) | Windows x64 and access to the plugin |

[**Download the browser packages from GitHub Actions**](https://github.com/ManethonSega/Xel-3D-Studio/actions/workflows/run32.yml) · [Build from source](docs/Tools.md#build-from-source) · [Back up your projects](docs/Run32.md#storage-and-recovery)

Standalone works without a ChatGPT account after local setup. It has no built-in language model. ChatGPT web uses a separate connection to the same local tools. Installing the Windows Desktop plugin alone does not set up that connection.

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

[Run 32](docs/Run32.md#integration-and-tests) covers the two browser packages, MCP discovery, CAD correction, saved model loading and STEP round trips. [Both Run 32 jobs passed](https://github.com/ManethonSega/Xel-3D-Studio/actions/runs/53015646842) on 31 December 2026. Compare the saved bracket in [Windows Edge](docs/screenshots/Run32-Windows.png) and [Linux Chromium](docs/screenshots/Run32-Linux.png). Live account access and the ChatGPT web widget still need verification on a connected host.

**0.36.0** adds editable profiles, linked dimensions and section comparisons against a reopened STEP assembly. The Windows suite passed **56 scripted trials across 26 briefs**. **None of the five artwork reconstructions met all original visual criteria.** A passing trial can mean the software correctly flagged a mismatch.

The earlier Windows trials used a simulated host in Edge. Signed-in Desktop behaviour, independent visual approval and physical prints remain unverified. Check critical clearances and loads on a prototype.

[56 trial records](docs/Run31-trials.csv) · [Known limits](docs/Run31-results.md) · [Earlier comparisons](docs/Trials.md) · [Windows checks](https://github.com/ManethonSega/Xel-3D-Studio/actions)

---

Xel adapts [Open3DBuilds](https://github.com/limin112/Open3DBuilds/tree/1086cc4c4dc6f7a3936d0eb2235c5d1f3f8c191e). Copyright 2026 The Open3DBuilds contributors. [Apache 2.0 for Open3DBuilds](editor/open3d/LICENSE) · [NOTICE](editor/open3d/NOTICE) · [Third-party credits](editor/open3d/THIRD_PARTY_NOTICES.md) · [Go license](xel-3d-studio/GO-LICENSE.txt) · [Engine sources](CHANGELOG.md#integration-strategy)
