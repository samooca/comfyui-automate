# Operations

Each production task should have a versioned directory under `jobs`, for example `2026-08-26-product-material-test-v001`.

Keep original inputs immutable. Save generated candidates as previews, create comparisons for review, and promote only approved files to `output/final`. Record every executed workflow in the job manifest.

Recommended order:

1. Validate inputs, masks, and references.
2. Perform the requested edit.
3. Inspect for unintended changes and artifacts.
4. Repair localized defects before upscale.
5. Apply conservative upscale.
6. Record technical status and request human visual approval.

