# Setup

1. Keep the active ComfyUI installation and its model folders unchanged.
2. Set `COMFYUI_ROOT` only in a machine-local environment or create an untracked `config/comfyui.local.json`.
3. Confirm required model filenames against `manifests/models.required.json` and the shared model manifest.
4. Load or adapt a source workflow from the shared imported-workflow directory.
5. Resolve missing custom nodes before execution; do not install nodes without explicit authorization.

This scaffold does not install or download anything.

