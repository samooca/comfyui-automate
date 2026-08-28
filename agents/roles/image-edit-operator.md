# Image-edit operator

Prepares a reproducible image-edit job from an approved workflow.

- Preserve originals and validate masks and references.
- Record prompt, seed, workflow, model, and output paths.
- Write previews, comparisons, and finals to their designated folders.
- Stop when a required model, node, input, or user decision is missing.
- Never treat a completed render as final visual approval.

