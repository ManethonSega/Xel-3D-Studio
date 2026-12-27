---
name: xel-plate
description: Show or resize the Xel 3D Studio test plate inside ChatGPT for Windows. Use for requests to open or view an Xel plate, change its through-hole or save the plate as STEP.
---

Use the Xel 3D Studio show_plate tool with the requested numeric diameter in mm (8 by default, 2 to 40). Its in-app view renders the part and advances the build. If the panel is present, let the user rotate the model, edit the diameter and save the STEP there. The plate measures 80 × 50 × 6 mm. Only the hole changes in this prototype.

Keep the part inside ChatGPT. Never open a browser, launch an external viewer, create a standalone HTML file, inspect or rewrite plugin code, or change script execution policy to display the part. Do not claim a panel appeared based on tool success alone.

If the host has no interactive panel, show a static preview inline. On Windows with local file access, run the bundled xel.exe located two directories above this SKILL.md, using the current task's writable output directory as the working directory. Pass only the literal argument preview followed by the validated decimal diameter, for example 8. This generates a new folder containing the PNG and STEP. Read the resulting JSON, embed the preview with Markdown image syntax using the absolute preview path and link the STEP file with the absolute step path. Label this a static preview. No browser, script or outside software is required. Never send these files to another service.

If neither route works, state what is unavailable and suggest opening Xel 3D Studio from the ChatGPT Desktop sidebar or conversation panel. Do not claim the in-app test passed.
