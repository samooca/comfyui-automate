# ComfyUI integration

Workflows reference model filenames exactly as ComfyUI exposes them in loader nodes. The workspace does not redirect or relocate model directories.

UI workflows belong in `workflows/ui`; API-format exports belong in `workflows/api`. Imported snapshots stay under `shared/workflows/imported` and must not be edited.

Machine-specific values such as host, port, user directory, or installation root belong in untracked local configuration derived from `comfyui.example.json`.

