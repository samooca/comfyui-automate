---
name: comfyui-image-edit
description: Design, adapt, document, or validate local ComfyUI workflows for image editing, inpainting, outpainting, masking, material replacement, relighting, and upscale in the ComfyUI Lab workspace.
---

# ComfyUI Image Edit

Use this skill for local workflow and job preparation in `comfyui-lab`. It does not authorize model downloads, ComfyUI execution, GUI control, or file changes beyond the user's approved scope.

## Workflow

1. Read the target project's `README.md`, configuration, and manifests before proposing changes.
2. Identify the operation: removal, enhancement, style or lighting variation, material replacement, inpaint, outpaint, masking, or upscale.
3. Prefer an existing imported or project workflow whose license and model requirements fit the intended use.
4. Keep installed models in ComfyUI's default folders. Reference exact filenames and default relative locations; never copy weights into a project.
5. Preserve imported workflows as source snapshots. Create adapted UI or API copies inside the project.
6. Keep originals immutable. Separate masks, references, intermediates, previews, comparisons, and finals.
7. Record workflow, models, prompt, seed, inputs, mask, references, and outputs in a job manifest when executing an approved run.
8. Validate JSON and required node/model names. Report technical validation separately from human visual QA.

## Selection guidance

- Use Qwen Image Edit 2511 for semantic edits, multi-reference composition, lighting or style changes, and material replacement.
- Use FLUX.2 Klein 4B for fast local editing and reference-based variations where Apache 2.0 licensing is preferred.
- Treat FLUX.2 Klein 9B as non-commercial unless its license terms are independently cleared.
- Use FLUX.1 Fill for mask-driven inpainting and outpainting.
- Use SAM-family segmentation for initial masks, followed by manual mask review for product edges.
- Use conservative upscale models for product and material fidelity; fix structural artifacts before upscaling.

## Visual gates

Reject unintended text or logos, incorrect material identity, stretched, mirrored, or repeated texture, broken perspective, implausible reflections, mask seams, halos, melted surfaces, duplicated objects, and changes outside the requested region. A successful render is not visual approval.
