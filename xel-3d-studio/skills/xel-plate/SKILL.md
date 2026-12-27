---
name: xel-plate
description: Design and rotate an Xel plate inside ChatGPT Desktop on Windows. Save, reopen and restore local projects and export STEP geometry.
---

For a new design invoke show_plate. This opens the interactive panel and starts the build. Default to the 80 × 50 × 6 mm plate with one centered 8 mm hole. A single hole accepts 2 to 40 mm. For two equal bores use layout pair, 2 to 32 mm, at X = −20 and +20 mm. Ask which wall should carry the load if unspecified. Pass left or right as load. Never infer a load from diameter or face order. The orange rim marks the chosen wall and the dashed line marks the seam. This assigns a region, without testing strength.

The material field records Unspecified, PLA, PETG, ABS, ASA or TPU. Use project_list to locate a requested local design and open_revision to show it. Omit revision to open the latest intact version. Confirm the exact project when names are ambiguous. When editing an existing build, pass previous with its job ID and preserve all design settings that the user did not change. The viewer controls the build. Use plate_job status to check progress as needed.

Save only when requested. Use save_revision with the completed job ID and title. Restoring opens the selected older revision and saves it as a new one. Never silently replace a stale draft with the latest project. The panel also offers Save revision, Open and Restore as new. In the two-hole layout choose the full plate or a section before Download STEP. Reopen STEP checks the full saved plate.

Never switch to photos, scripts, external viewers or a browser. If the panel is unavailable, state which tool or control was missing. Do not claim that a tool call proves the panel rendered.
