---
name: text-to-lottie
description: Create, edit, or repair Lottie JSON that renders in the official Skottie-based local player. Use for Lottie animation requests or blank/broken animation output; verify syntax and rendered frames.
---

# Text to Lottie

## Outcome

Deliver valid `public/lottie.json` that renders nonblank in the official `diffusionstudio/lottie` Skottie player, plus concise visual proof.

## Workflow

1. Inspect the target.
   - Reuse an existing official player and preserve unrelated changes.
   - If no player exists and creating one is in scope, scaffold into a new/empty directory with `npx degit diffusionstudio/lottie <dir>`, then install dependencies.
   - Do not substitute `lottie-web` or a hand-built viewer; this skill's constraints and controls target Skottie.

2. Define the animation contract.
   - Confirm composition width/height, frame rate, duration, loop behavior, visual direction, key moments, and editable controls.
   - Convert time to frames and keep every animated frame inside top-level and layer `ip`/`op` ranges.

3. Author the files.
   - Write the animation to `public/lottie.json` and optional presentation metadata to `public/controls.json`.
   - Keep layer order explicit: the first layer is topmost; the background is last.
   - Use shape layers unless external assets are required.

4. Enforce Skottie constraints.
   - Wrap every geometry/fill/stroke in a `ty: "gr"` group with a final `ty: "tr"` group transform; flat shape lists can render blank.
   - Use normalized RGBA colors in the 0-1 range.
   - Animated keyframe `s` values are arrays, including scalar properties; seamless loops repeat the first value at the end.
   - Keep positions and sizes inside the composition unless off-canvas motion is intentional.
   - Include a full-composition background layer whose fill uses a color slot, and label that slot in `controls.json`.

5. Validate syntax and structure.
   - Parse with `node -e "JSON.parse(require('fs').readFileSync('public/lottie.json','utf8'))"`.
   - Confirm group wrappers/transforms, slot IDs, layer visibility ranges, background ordering, and loop endpoints.
   - Treat successful JSON parsing as necessary but not sufficient.

6. Verify rendered output.
   - Start the official player with `npm run dev` when needed.
   - Inspect multiple representative frames in the browser using `?frame=N&paused=1`; target `data-testid="lottie-canvas"` for screenshots.
   - Check the first frame, each key transition, and the loop boundary. A blank canvas requires rendered-state diagnosis even when parsing succeeds.

## Guardrails

- Do not overwrite an unrelated app to create a viewer.
- Do not report completion without a nonblank rendered check when browser verification is available.
- Do not pixel-drag playback controls when exact URL frame pinning is available.
- Keep the JSON as simple as the requested motion permits.

## Report

Return the changed file paths, composition/frame contract, validation command, frames inspected, visible result, and any verification limitation.

## Deferred Reference

Read [references/legacy-guide.md](references/legacy-guide.md) for full JSON templates, shape/path syntax, transforms, easing keyframes, slot/control schemas, the background layer example, and detailed blank-canvas diagnosis.
