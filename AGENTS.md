# ComfyUI Lab shared instructions

These rules apply to the shared workspace and its subprojects.

- Present a concrete plan before creating, editing, moving, downloading, or deleting files.
- Never move or duplicate installed ComfyUI model weights. Workflows must reference model filenames in ComfyUI's default model folders.
- Treat files under `shared/workflows/imported` as immutable source snapshots. Adapt copies inside the target project.
- Preserve original inputs. Store intermediate and final outputs separately, and use versioned filenames instead of overwriting prior results.
- A successful render or automated test is technical evidence, not visual approval.
- Reject unintended text, logos, signs, packaging text, screens, or watermarks unless the user explicitly requests them.
- Record model, workflow, prompt, seed, references, mask, and output paths in the job manifest when a workflow is executed.
- Keep credentials and machine-specific absolute paths out of committed files. Use example configuration files and environment variables.

