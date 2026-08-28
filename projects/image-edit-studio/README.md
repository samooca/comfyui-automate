# Image Edit Studio

Local ComfyUI project for removing unwanted text or logos, improving image quality, testing color and lighting variations, replacing materials from references, inpainting, outpainting, mask creation, and conservative upscale.

## Storage rules

- Installed model weights remain in the active ComfyUI installation's default folders.
- `input/originals` is immutable.
- `references` holds material, style, and lighting references.
- `working` holds intermediate files and composites.
- `output/previews` is for review, `output/comparisons` for QA, and `output/final` only for approved deliverables.
- Imported workflows are preserved under the workspace-level `shared/workflows/imported` directory.
- Project adaptations belong under `workflows/ui` or `workflows/api`.

Before running a job, copy `jobs/_template` to a versioned job directory and complete `job.json`.

## First prepared job

`jobs/2026-08-26-display-v4-v001` contains the copied source images, operational mask, QA guide, deterministic perspective preparation, local placement preview, and paired ComfyUI UI/API workflows. See that job's `README.md` for the exact commands.
