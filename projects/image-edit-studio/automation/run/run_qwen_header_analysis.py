from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import uuid

from prepare_display_composite import load_job
from run_display_composite import request_json, upload_image


def run(job_id: str, base_url: str | None, timeout: int, poll_seconds: float) -> dict:
    job_root, job = load_job(job_id)
    visual_brief = job_root / job["inputs"]["qwen_visual_brief"]
    if not visual_brief.is_file():
        raise FileNotFoundError(f"Qwen visual brief not found: {visual_brief}")
    server = (base_url or job["comfyui"]["base_url"]).rstrip("/")
    request_json(f"{server}/system_stats", timeout=min(timeout, 30))
    subfolder = job["comfyui"].get("upload_subfolder", f"image-edit-studio/{job_id}")
    uploaded = upload_image(server, visual_brief, timeout, subfolder)
    workflow_path = job_root / "workflows" / "qwen-vl-header-analysis-api.json"
    ui_path = job_root / "workflows" / "qwen-vl-header-analysis-ui.json"
    workflow = json.loads(workflow_path.read_text(encoding="utf-8"))
    ui_workflow = json.loads(ui_path.read_text(encoding="utf-8"))
    workflow["1"]["inputs"]["image"] = uploaded
    next(node for node in ui_workflow["nodes"] if node["id"] == 1)["widgets_values"][0] = uploaded
    workflow_path.write_text(json.dumps(workflow, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    ui_path.write_text(json.dumps(ui_workflow, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    client_id = str(uuid.uuid4())
    queued = request_json(f"{server}/prompt", {"prompt": workflow, "client_id": client_id, "extra_data": {"extra_pnginfo": {"workflow": ui_workflow}}}, timeout)
    prompt_id = queued["prompt_id"]
    deadline = time.monotonic() + timeout
    record = None
    while time.monotonic() < deadline:
        history = request_json(f"{server}/history/{prompt_id}", timeout=min(timeout, 30))
        if prompt_id in history:
            record = history[prompt_id]
            break
        time.sleep(poll_seconds)
    if record is None:
        raise TimeoutError(f"Qwen workflow did not finish within {timeout} seconds: {prompt_id}")
    result = {"job_id": job_id, "prompt_id": prompt_id, "client_id": client_id, "base_url": server, "uploaded_visual_brief": uploaded, "history": record}
    report = job_root / "report" / f"qwen-analysis-{prompt_id}.json"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return result


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Run Qwen-VL header localization and fallback prompt analysis.")
    parser.add_argument("--job", required=True)
    parser.add_argument("--base-url")
    parser.add_argument("--timeout", type=int, default=1800)
    parser.add_argument("--poll-seconds", type=float, default=1.0)
    args = parser.parse_args()
    run(args.job, args.base_url, args.timeout, args.poll_seconds)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (FileNotFoundError, RuntimeError, TimeoutError, urllib.error.URLError) as error:
        raise SystemExit(f"ERROR: {error}")
