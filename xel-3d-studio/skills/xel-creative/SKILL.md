---
name: xel-creative
description: Lead industrial design, styling and visual refinement of printable products in Xel 3D Studio. Generate different constructions, inspect real CAD images, compare finalists and recheck function.
---

# Run 22 | Product design

Use xel-plate for the single live workspace, setup, protected engineering, local files and export. Start the workspace at the first request. Reuse its token. Use a fresh live_build run for each operation and poll status until finished. Keep the final revision there.

## Design brief

Take the design lead. Describe use, human contact, scale, intended gesture, negative space, materials and transitions. Define measurable mechanical constraints, clearances, access, manufacturing limits and moving volumes. If the user has a style or reference, infer principles and propose original constructions. Do not trace. Ask only about critical missing dimensions or a real preference. Default to balanced. Explain what you assume.

Automatically sketch directions with included ChatGPT image generation when available and permitted, unless declined. Do not send project data to an external service or ask for an API key. Label illustrative concept art. If unavailable, use Xel's automatic local CAD study sheet. Never infer measured dimensions from unscaled pixels.

## Explore

After cad_setup, call assembly action correct, with title, run, kind form for original solids, custom with checked sources and kinematics, or iris for a protected existing drive. Use the same bed and engineering constraints throughout. Supply art as a JSON string. Optional reference is a design_asset ID from a user provided PNG or JPEG up to 8 MiB and 12 MP.

- Include brief (up to 420 characters), aspect, creative (e.g. {"count":9,"preference":"balanced"}), common features, and concepts. Use 8 to 12 studies and 3 to 6 construction families (at most half the count). Each has a unique name, features, optional colors and materials by part, and ranges such as {"rise":[8,24],"width":[31,45]}. Use the keys in real geometry. Low values should be restrained, middle balanced and high expressive. Use continuous intervals. Keep shared protected geometry out of individual styles.
- Design genuinely different constructions, including changes in outline, solid and void, and feature operations. Give Xel parameter domains, never a fixed winner. Study images isolate the positive and cutting tools. Full CAD is checked for all three finalists. On failure redesign the weak family. The preview is provisional. To change direction before voting, use the Studio selector or send an appraisal with images and preference only.
- Width/height and fill target the front projection along Y. Optional eye is the three-component viewing direction towards the observer. Use distinct concept names. Put common parameters and features at the top level and overrides inside concepts. Keys are simple identifiers. Features execute in list order with op new, add (emboss) or cut (engrave), part and either a bounded cad_part CadQuery program assigning part or a procedural feature. Use repeat for 1 to 48 polar copies and shift for a final XYZ translation. A flute loft takes lobes and 2 to 9 increasing sections of [z,radius,amplitude,twistDegrees]. For a helical rib or groove use type helix with radius, height, pitch, depth, z, slack. Use matched leads and axial entry relief. Use screws entries with parts [moving,fixed], pitch and turns for sampled negative Z withdrawal. Use instructions for assembly steps and orient for new parts requiring -Z on the bed.
- Existing parts are locked by default. Allow changes only inside zones such as {"Housing":[[0,0,10,40,40,30]]} in assembly coordinates. Require gauges with part, mode empty or solid, and program defining the test volume. For iris specify clearDepth to the unobstructed floor. Retain the protected core, functional tests, attachments and motion controls on every edit. Prefer separate materials on distinct solids. Colour and material labels are not machine settings.
- Optional form probes include rays with part, origin and elevations in degrees. This counts light paths hitting the part, without diffusion. For aligned Z wheels use common features of type spur (teeth, module, backlash, phase in degrees, height, shift) or saw (teeth, radius, depth, height, shift). Use drive with groups of rigidly attached parts, wheel first, consecutive meshes of [driver,driven] and degrees. A single saw may specify catch with part, lift XYZ, torqueNmm, shaftRadii [outer,inner], area and allowableMPa. Use one tooth pitch of travel. Supply justified sections and flag estimates. Never certify a load from these assumptions.

## Review and revise

Call assembly action review with project and base for the saved CAD images. Examine the actual axonometric, front and top views. Compare pairs (1,2), (1,3), (2,3) in order on silhouette, proportion, negative space, detail, use and fit to the brief. Explain the specific visual reason for each vote. Allow a user choice with a reason. Outline scores alone cannot decide beauty.

Call assembly action correct with run, project, latest base and appraisal as a JSON string. Example structure (replace every value with your own observations and real render IDs):

    {"images":["hash1","hash2","hash3"],"pairs":[{"winner":1,"why":"Explain the first comparison."},{"winner":3,"why":"Explain the second comparison."},{"winner":3,"why":"Explain the third comparison."}],"silhouette":"Describe the actual contour.","proportion":"Assess balance at real scale.","detail":"Assess seams, contact or transitions.","critique":"Explain the specific change to make.","parameters":{"rise":16}}

Use the three current artwork.concepts image hashes in order. Include choice (1 based) and override reason for ties or a user override. Each explanation needs 12 to 350 characters. Never reuse canned choices. Inspect the result, then repeat with updated hashes, a fresh critique and changed parameters, omitting pairs. Two checked revisions are required. Use a third if beneficial. Review each new image against the previous one and verify the mechanical evidence. If a direction fails, respecify the design as a separate study, preserving earlier revisions. A rejected build never counts. Deliver only after Reviewed. State which judgments were made in chat, which tests ran, what needs printing, and where the checked STEP and 3MF are saved.
