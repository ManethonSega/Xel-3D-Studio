# Compare designs in Xel 3D Studio 0.42.0

[Get Xel](../README.md#choose-how-to-open-xel) · [Invent from a goal](Run35.md) · [Fittings](Run34.md) · [Evidence and limitations](https://github.com/ManethonSega/Xel-3D-Studio-Experimental/tree/main/results/Run36)

## Decide between five vessels

Open **Projects → Explore a product → Invent from a goal**. Select **5** under **Alternatives** and enter this brief.

> Contain 85 mL with a 32 mm mouth under 95 mm

Expand **Vessel tolerances and silhouette** and enter `83, 87, 0.1, 0.1` under fill limits. Click **Invent and save**. In a local ChatGPT Desktop thread you can instead ask Xel for five alternatives with those dimensions, a fill range of 83 to 87 mL, and ±0.1 mm variation in both radius and depth.

[![Five vessels in the standalone editor, ranked by filament consumption](screenshots/run36/Compare.png)](screenshots/run36/Compare.png)

This Linux study screened 2,924 distinct feasible profiles and marked 336 as trade-offs. Five made it through the CAD, export and slicing checks. The first uses 8.805 m of filament and stands 53.3 mm high. The fifth uses 9.981 m but fits under a 40 mm shelf. With that extra constraint, pick the fifth. If 40 mm is mandatory for every design, change the brief and regenerate.

- **Rank by** sorts the checked designs without rebuilding. Fit measures relative goal error or the fraction of travel tolerance used. Material is sliced filament length. Time is the slicer estimate. Displacement is available for elastic responses. Balanced normalizes the available measurements within the checked set and weights nonconstant objectives equally. Stable identifiers break ties.
- **Screened** opens pages of 24 estimates. **Only trade-offs** filters to designs where no other candidate is at least as good in all screening measures and better in one. **Rebuild and verify** runs the exact checks for another row and creates a separate study if it passes. Use **Back to original study** to return.
- The image marks the original recommendation. Selecting a card remembers the choice separately. Use **Save as new design** to create a project from another verified alternative. Use **Download STEP, STL and 3MF** for its files and instructions. Keep the study ID for **Reopen** after a restart. The project is a STEP at rest. The study keeps the other exports and evidence.
- **Classic** keeps the original search when you leave the other controls at their defaults. Explicit comparisons can take longer and may return fewer alternatives. A failed search leaves the previous design intact. Use **Cancel study** during a pending job. The current CAD or slicing step may finish before the cancellation takes effect.

### What the fill range means

Xel checks each nominal cavity and eight variations, combining negative, zero and positive uniform radius and depth changes. The example uses offsets of ±0.1 mm. Every combination must stay within the requested interval. One explicit interval applies to exactly one cavity, including in a combined product. With no interval, the comparison shows sensitivity for information only. In practice check the printed opening, filled mass, density and leakage separately.

## Check a silhouette

Use `Hold 85 mL`. Choose **Top to bottom symmetry**, protect the neck and run the study. For reference matching choose **Match silhouette** and provide a dark, filled side silhouette on a white PNG with margins. Use this for a standalone turned vessel. This operation adds material to allowed exterior bands. It keeps the inner profile, foot and opening. It cannot reproduce arbitrary asymmetric 3D geometry.

[![Original and revised vessel in three camera views, with changed pixels at right](screenshots/run36/Silhouette.png)](screenshots/run36/Silhouette.png)

The three rows use the same framing for both designs. The score measures overlap with a penalty for the worst local mismatch. In this example the score rose from 0.923 to 0.956 and the filament estimate rose by about 0.86 m. You decide whether the difference is worth it. Xel keeps the original alone if no permitted change improves the score and passes the manufacturing checks.

## Compare straight sections

Choose **5** and try `Compare 80 mm straight arms 18 x 16 mm wall 2 mm`. Compare the solid, I, hollow box, twin-cell and cross sections. Selecting a card shows both calculated displacements under separate loads.

[![Editor comparing five checked straight sections with both displacement estimates](screenshots/run36/Section.png)](screenshots/run36/Section.png)

The correction applies only to the 80 mm fixed-root test with a 5 mm rigid extension, 12 N vertical or 6 N lateral force, elastic modulus 2150 MPa and Poisson ratio 0.35. Sides range from 10 to 22 mm, walls from 1.2 to 3.2 mm, in 0.2 mm steps. Width must exceed three wall thicknesses. The comparison rejects excessive displacement and strain. Curved springs, grips, other loads and other materials retain their own models. Check printed parts in the actual orientation and material.

On 15 additional sections with two load directions, the mean absolute percentage error against a finer finite element model was 3.676% for the original beam estimate and 0.607% with the correction. Maximum error was 13.644% and 1.359% respectively. Five of 30 individual results worsened. Both platforms agreed. [Inspect every case](https://github.com/ManethonSega/Xel-3D-Studio-Experimental/blob/main/results/Run36/53299934161-1/Linux-arm/fresh.json). Printed accuracy and fatigue life remain unmeasured for these specimens.

## Local plugin protocol

After `cad_setup`, send the following arguments to `assembly`. Poll `status` with the returned `job` while `ready` is false. Use the same job with `cancel` to request cancellation and continue polling for its result.

```json
{"action":"invent","brief":"Contain 85 mL with a 32 mm mouth under 95 mm","compareCount":5,"priority":"material","fill":[83,87,0.1,0.1]}
```

| Request | Inputs and results |
| --- | --- |
| `invent` | Optional integer `compareCount` 1 to 5. Optional `priority` of `balanced`, `fit`, `material`, `time` or `deflection` where available. Omitting all comparison options keeps classic behaviour for existing briefs. |
| `invent` with `visual` | Use `{"axis":"mid-height","locked":["neck"]}` or replace `axis` with `reference` containing a PNG asset ID. Optional `allowed` and `locked` name lower, waist, shoulder or neck. Use balanced and two results. Read `comparison.visual.rounds` and any `changes` via `design_asset`. |
| `catalogue` | Pass `proposal`, `image` equal to the returned `concept` and `inputHash` from `comparison`. Optional `offset`, `frontier` and `priority`. Screening rows are provisional. The ranking applies to verified options only. |
| `promote` | The same three identifiers plus `candidateId`. Rebuilds one choice. Use `adopt` for the two visual versions. |
| `select`, `adopt` | Pass `proposal`, `image` and zero-based `pick`. The fifth is 4. Selection is remembered on comparison studies. Adoption saves a separate project. |
| `recall` | Pass `proposal`. Inspect `selected` if present, otherwise `preferred`. |

## Performance and release checks

The timing benchmark and the release tests answer different questions. [All paired measurements](https://github.com/ManethonSega/Xel-3D-Studio-Experimental/blob/main/results/Run36/timing.md) use the optimization build with three outputs, 0.41.0 on the same hosts and independent file checks.

| Workload | Windows Server 2025 | Ubuntu 24.04 |
| --- | ---: | ---: |
| Median cold time saved across 20 briefs, 5 pairs each | 17.0% | 17.6% |
| Median repeat time saved across the same briefs, 10 pairs each | 71.8% | 71.0% |
| Five verified 85 mL designs with tolerance checks, cold | 27.29 s | 16.90 s |
| Same five-way request, repeated | 4.45 s | 3.46 s |
| Original and revised 85 mL vessel, cold | 13.97 s | 9.34 s |
| Same visual request, repeated | 3.77 s | 2.99 s |

The final four rows are medians from the [release package](https://github.com/ManethonSega/Xel-3D-Studio-Experimental/blob/main/results/Run36/cost.md), using five fresh processes and ten identical repeats after a warm-up. Cold five-design times ranged from 26.15 to 31.46 seconds on Windows and 16.77 to 17.92 seconds on Linux. Peak sampled process-tree memory reached 973 MiB and 1,511 MiB respectively. The host returns all checked designs together. Installation and conversational latency are separate. These are sample workloads on different machines.

The [release tests](https://github.com/ManethonSega/Xel-3D-Studio/actions/runs/53306547534) cover 256 direct frame solves, a simulated storage failure, interruption, cancellation, re-ranking, selection, restart and a browser download. They also verify that the same CAD worker remains available after three successive study directories are removed.

The private package uses the Linux-built pair, including the cross-compiled Windows executable. The [standalone downloads](https://github.com/ManethonSega/Xel-3D-Studio/actions/runs/53306547439) are built separately on each operating system. Gzip headers on the embedded WebAssembly files differ by build host. The uncompressed WebAssembly data matches.

| Private package file | SHA-256 |
| --- | --- |
| xel.exe | `6602f8552a9cf90c8124f2a4fd5d1b2a365adfc9f7ffe2cf2abd04590b0e2d7b` |
| xel | `04be71779bbdb741be86d120d4927cbe54a0249f21213449ded4e5146edf0946` |

No signed-in ChatGPT Desktop session was exercised by these automated tests. The native plugin protocol, discovery, desktop dialogs, simulated host and standalone browsers have separate checks.

## Installation, recovery and scope

The native Desktop plugin and standalone editor share the same local engines. There is no new runtime, internet relay or API key. Back up the [existing project directory](Run32.md#storage-and-recovery) before downgrading. Older studies load without a conversion step. A 0.41.0 installation can still read its own studies and standard exports. Reinstall 0.42.0 to work with five-way study metadata.

The local process keeps a small session cache and can use one additional CAD process for explicit large comparisons. Each study has its own output directory. Closing the host or leaving the worker idle for three minutes clears the session. A worker fault triggers an isolated retry. For diagnosis set `XEL_DISABLE` before launch to a comma-separated subset of `worker,parallel,reuse,motion,beam,correction` or `all` for all six switches. Restart the host after changing it. The switches leave file verification in place. They do not downgrade the editor or alter saved studies.

[Production checks](https://github.com/ManethonSega/Xel-3D-Studio/actions/runs/53306547534) · [Twelve locked briefs](https://github.com/ManethonSega/Xel-3D-Studio-Experimental/blob/main/run36/transfer.json) · [Test archives](https://github.com/ManethonSega/Xel-3D-Studio-Experimental/tree/main/results/Run36)
