<picture>
  <source media="(prefers-color-scheme: dark)" srcset="xel-3d-studio/assets/xel-dark.svg">
  <img src="xel-3d-studio/assets/xel.svg" width="64" height="64" alt="Xel">
</picture>

# Xel 3D Studio

**0.26.0 · ChatGPT Desktop for Windows x64**

Describe a product, compare three working CAD designs and refine one in the same workspace. ChatGPT develops the design and reviews the images. Xel builds the solids, checks fit and motion, and prepares STEP, STL and 3MF files locally.

![Three different lamp constructions rendered by Xel on Windows](docs/screenshots/Review-Lamp-compare.png)

## Try a design

1. Select Xel 3D Studio in ChatGPT Desktop and check the version under **About**. First use downloads [versioned CAD dependencies](native/engines.json). No separate CAD installation, hosted Xel server, paid model API or extra AI subscription is required. ChatGPT usage limits apply.
2. Describe the use, dimensions, material and printer volume. Add a style preference or a reference if you have one.

   > Design a sculptural desk light for a removable 40 × 12 mm battery LED puck. Let light escape between petals. Keep the foot compact. Compare the CAD views, refine the design twice and check that I can still remove the shade.

3. Open **Design** to inspect the construction studies and **Finalists**. Before voting, choose **restrained**, **balanced** or **expressive** and rebuild the shortlist if desired. Tell ChatGPT which finalist you prefer or let it explain its choice.
4. Open **Revisions** for a side-by-side comparison. Use **Test** for supported motion and structural checks. Inspect warnings, then use **Export → Manufacturing ZIP → Save As** for the selected assembly and print plates. Keep the original local project for later changes.

Xel keeps projects under `%LOCALAPPDATA%\Xel 3D Studio\Projects`. Back up that whole folder. Xel sends requested renders and reports back to ChatGPT. Optional concept sketches use included chat capabilities when available. Xel can always render its own CAD studies.

## Five Windows trials

Each row links to the real embedded interface. The old ranking column applies the Run 21 outline score to the **same three finalists**. It is a comparison of selection methods. Personal taste can differ.

| Project | Outline ranking | Reviewed choice | What Xel checked |
| --- | --- | --- | --- |
| [Coast 130 V3](docs/screenshots/Review-Coast.png) | Expedition | [Twin dunes](docs/screenshots/Review-Coast-history.png) | [Steering and doors](docs/screenshots/Review-Coast-motion.png), roof lift and four rolling wheels. 24 parts, 1,080 coupled poses. |
| [Iris jar V7](docs/screenshots/Review-Iris.png) | Lantern | [Meridian](docs/screenshots/Review-Iris-history.png) | [Full 28 mm mouth](docs/screenshots/Review-Iris-motion.png), clear floor, six leaves and 145 threaded withdrawal samples. Check remaining supports and long bridges. |
| [Luma V2](docs/screenshots/Review-Lamp.png) | Bloom | [Bloom](docs/screenshots/Review-Lamp-history.png) | Clearance for the puck and [nine shade studies](docs/screenshots/Review-Lamp-studies.png). 288 rays sample shadow directions. Brightness and temperature need physical tests. |
| [Index palm driver](docs/screenshots/Review-Driver.png) | Facet | [Reed](docs/screenshots/Review-Driver-history.png) | [One 30° indexing cycle](docs/screenshots/Review-Driver-motion.png), reverse catch and a section estimate at 0.2 N·m. The demonstration needs a bit and an elastic band. No rated torque. |
| [Twelve desk clock](docs/screenshots/Review-Clock.png) | Halo | [Scallop](docs/screenshots/Review-Clock-history.png) | [Hand-driven 12:1 display](docs/screenshots/Review-Clock-motion.png) with 1,441 poses. A teaching model without a motor or escapement. |

## How design review works

The chat supplies original constructions and parameter ranges. Xel samples 8 to 12 variations, compares three views of the editable features and checks three different finalists as full assemblies. Names and colours do not count as geometry. Similarity is a heuristic and cannot establish originality.

ChatGPT compares all three pairs of actual CAD renders. Written assessments cover silhouette, proportion and detail. Two or three revisions change bounded parameters. Each must pass the project checks again. Preview versions remain provisional through the first refinement. The manufacturing package includes the study sheet, renders, dimensions, materials, component files and assembly instructions.

These trials reuse the Coast chassis and iris drive. Their styling, the other product briefs and recorded comparisons live in [test inputs](tests/creative_briefs.py) and [fixtures](tests/fixtures). Windows replays the reviews through the packaged executable. The plugin contains no five-product template catalogue or fixed winners. The mechanism search is bounded by the available operations and constraints.

## Verification and further reading

[Windows checks](https://github.com/ManethonSega/Xel-3D-Studio/actions/runs/52624187464) · [Acceptance tests](tests/creative_check.py) · [Run 22 changelog](CHANGELOG.md#run-22) · [Earlier workflows](CHANGELOG.md#start-or-continue-a-design) · [Storage and recovery](CHANGELOG.md#storage-and-recovery)

All 16 jobs passed. Tests use Windows x64 and Edge with a simulated ChatGPT host. They exercise the packaged process, embedded controls, STEP reopening and strict 3MF reading. A signed-in Desktop session and physical prototypes require separate checks. Sampled motion can miss interference between poses. Fit, fatigue, friction and printed strength depend on the actual print.

Xel adapts [Open3DBuilds](https://github.com/limin112/Open3DBuilds/tree/1086cc4c4dc6f7a3936d0eb2235c5d1f3f8c191e). Copyright 2026 The Open3DBuilds contributors. See the [Apache 2.0 license](editor/open3d/LICENSE), [NOTICE](editor/open3d/NOTICE), [third-party credits](editor/open3d/THIRD_PARTY_NOTICES.md), [Go license](xel-3d-studio/GO-LICENSE.txt) and [engine details](CHANGELOG.md#integration-strategy). The packaged notices are available under **About**.
