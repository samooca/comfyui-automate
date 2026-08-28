# Shared agents

The files in `roles/` describe reusable responsibilities. They do not authorize execution, downloads, GUI control, or filesystem changes. A task still requires the user's requested scope and applicable approval.

Use the smallest set of roles needed. Keep decisions and evidence in project manifests rather than agent-only state.

