---
name: logo-trace-film
description: Create or revise a logo reveal in which strokes follow matching edges in photos or video, hold screen position across match cuts, and weave over earlier lines. Use for real-world contour tracing, moving footage registration, and progressive logo films. 实景对齐描标、跨镜头连续走线、逐笔遮挡、Logo 宣传片。Skip generic logo design and unrelated edits.
---

# Logo Trace Film

Start with a frame where the next line already exists in the scene. The mark stays fixed in screen coordinates. Register each shot to it, then expose the matching section of the stroke.

## Set up the edit

1. Identify the supplied artwork, usable media, intended aspect ratio and delivery size. Keep the originals untouched. For a missing mark or an ambiguous final version, ask for that specific asset. For a trial, use the [photographic example](examples/clocks.json).
2. Work in a project directory outside this skill. Resolve `scripts/trace.py` relative to this file. Use a Python environment with [requirements.txt](requirements.txt) installed. The [quick start](README.md#install) shows the separate CLI and agent setups. Run only the commands needed for this job.
3. Make a short shot list. Record each source, usage terms, cut time, path, matching physical edge, landmarks, and intended layer order. Keep attribution with the edit. Use local material the user can use. Treat publishing as a separate action.

## Find the edge in real footage

Prefer live action, then photographs. Keep the original scene around the subject. Use generated art only when requested and label it clearly. The oscilloscope fixture is a technical test.

Start with the geometry. For a circle, try searches such as “watch dial straight on”, “overhead record player” or “round window front view”. For a bent path, look for a cable, rail or pipe photographed perpendicular to its plane. Use the agent's available search tools when external sourcing is in scope. Search with generic descriptions. Keep private artwork, names and locations local.

Inspect the original source page and record the creator, URL, terms and changes as in [the photo credits](examples/SOURCES.md). Reject unclear permissions for a public deliverable. Review several frames around the chosen moment. Favour a clean silhouette, room for cropping, visible texture for tracking and a physical connection to the subject of the film.

## Design the match

- Place the finished mark on one canvas. Extract the actual SVG `d` data in drawing order. Flatten nested transforms, convert primitives to paths, and split an interwoven shape at natural joins. Preserve the original colour artwork as a full-canvas transparent PNG for the end.
- Check the contour **before** drawing. Pick separated landmarks on the visible edge. Include at least one extra point to challenge the fit. For circles check all four quadrants, the centre, and radius. Match short segments to different shots when a single shot fits only part of a path.
- Prefer footage that survives the crop. Move the source by translation, rotation and uniform scale. If perspective or occlusion ruins the match, use another angle, trim that interval or explicitly plan a fade. Keep every edge of the frame covered. Never hide gaps with a blurred duplicate.
- Track textured corners for short, rigid motion. Inspect the first, middle, last and fastest frames. Switch to corrected keyframes if the feature drifts. Smooth surfaces and rotational symmetry need manual anchors.
- Keep a single timeline through cuts. Draw by distance. Stack back to front. Split a loop into far and near arcs if the same object passes behind one side and in front of the other. Restrict the wider knockout to the relevant intersections. Check the earlier stroke just before, during and just after contact.

## Render and review

Use [the recipe reference](references/recipe.md) for the CLI, coordinate systems, timing and examples. The renderer takes explicit paths and landmarks. It does not search for footage or infer the mark from a screenshot.

1. Build the recipe in the working directory. Run `check`, render a low-resolution draft, and inspect the decoded frames at each cut and crossing. A low residual only tests the supplied points. Compare the partially drawn line to the actual subject.
2. Adjust cuts to musical accents where there is music. Give long curves time to read. A short final montage works when the same outline matches every shot. For a colour finish, align the final artwork exactly, sweep the light once if desired and leave a clean still hold. Supply a mixed audio track if requested.
3. Render at delivery size. Check the actual MP4's dimensions, frame count, sound, end hold and any drift. Report the film, editable recipe, source notes and any compromises. Distinguish output resolution from source detail.
