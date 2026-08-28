from __future__ import annotations

import argparse
import json
import mimetypes
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

from prepare_display_composite import load_job, prepare


def request_json(url: str, payload: dict | None = None, timeout: int = 30) -> dict:
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def upload_image(base_url: str, image_path: Path, timeout: int, subfolder: str = "") -> str:
    boundary = f"----image-edit-studio-{uuid.uuid4().hex}"
    mime = mimetypes.guess_type(image_path.name)[0] or "application/octet-stream"
    parts = [
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"type\"\r\n\r\ninput\r\n".encode(),
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n".encode(),
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"subfolder\"\r\n\r\n{subfolder}\r\n".encode(),
        (f"--{boundary}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{image_path.name}\"\r\nContent-Type: {mime}\r\n\r\n").encode(),
        image_path.read_bytes(),
        f"\r\n--{boundary}--\r\n".encode(),
    ]
    request = urllib.request.Request(f"{base_url}/upload/image", data=b"".join(parts), headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        result = json.loads(response.read().decode("utf-8"))
    name = result["name"]
    subfolder = result.get("subfolder", "")
    return f"{subfolder}/{name}" if subfolder else name


def download_outputs(base_url: str, history: dict, destination: Path, timeout: int) -> list[str]:
    destination.mkdir(parents=True, exist_ok=True)
    downloaded = []
    for node_output in history.get("outputs", {}).values():
        for image in node_output.get("images", []):
            query = urllib.parse.urlencode({"filename": image["filename"], "subfolder": image.get("subfolder", ""), "type": image.get("type", "output")})
            with urllib.request.urlopen(f"{base_url}/view?{query}", timeout=timeout) as response:
                target = destination / image["filename"]
                target.write_bytes(response.read())
                downloaded.append(str(target))
    return downloaded


def execute(job_id: str, base_url: str | None, timeout: int, poll_seconds: float) -> dict:
    job_root, job = load_job(job_id)
    warped = prepare(job_id)
    base = job_root / job["inputs"]["base"]
    mask = job_root / job["inputs"]["mask"]
    for required in (base, mask):
        if not required.is_file():
            raise FileNotFoundError(f"Required input not found: {required}")
    server = (base_url or job["comfyui"]["base_url"]).rstrip("/")
    request_json(f"{server}/system_stats", timeout=timeout)
    upload_subfolder = job["comfyui"].get("upload_subfolder", f"image-edit-studio/{job_id}")
    base_name = upload_image(server, base, timeout, upload_subfolder)
    warped_name = upload_image(server, warped, timeout, upload_subfolder)
    mask_name = upload_image(server, mask, timeout, upload_subfolder)

    api_path = job_root / job["comfyui"]["workflow_api"]
    ui_path = job_root / job["comfyui"]["workflow_ui"]
    api_workflow = json.loads(api_path.read_text(encoding="utf-8"))
    ui_workflow = json.loads(ui_path.read_text(encoding="utf-8"))
    api_workflow["1"]["inputs"]["image"] = base_name
    api_workflow["2"]["inputs"]["image"] = warped_name
    api_workflow["3"]["inputs"]["image"] = mask_name
    next(node for node in ui_workflow["nodes"] if node["id"] == 1)["widgets_values"][0] = base_name
    next(node for node in ui_workflow["nodes"] if node["id"] == 2)["widgets_values"][0] = warped_name
    next(node for node in ui_workflow["nodes"] if node["id"] == 3)["widgets_values"][0] = mask_name
    api_path.write_text(json.dumps(api_workflow, indent=2) + "\n", encoding="utf-8")
    ui_path.write_text(json.dumps(ui_workflow, indent=2) + "\n", encoding="utf-8")

    client_id = str(uuid.uuid4())
    queued = request_json(f"{server}/prompt", {"prompt": api_workflow, "client_id": client_id, "extra_data": {"extra_pnginfo": {"workflow": ui_workflow}}}, timeout)
    prompt_id = queued["prompt_id"]
    deadline = time.monotonic() + timeout
    history_record = None
    while time.monotonic() < deadline:
        history = request_json(f"{server}/history/{prompt_id}", timeout=min(timeout, 30))
        if prompt_id in history:
            history_record = history[prompt_id]
            break
        time.sleep(poll_seconds)
    if history_record is None:
        raise TimeoutError(f"ComfyUI job did not finish within {timeout} seconds: {prompt_id}")
    downloaded = download_outputs(server, history_record, job_root / "output" / "final", timeout)
    execution = {"job_id": job_id, "prompt_id": prompt_id, "client_id": client_id, "base_url": server, "downloaded": downloaded, "history": history_record}
    report_path = job_root / "report" / f"execution-{prompt_id}.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(execution, indent=2) + "\n", encoding="utf-8")
    return execution


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare or execute the deterministic display composition workflow.")
    parser.add_argument("--job", required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--prepare-only", action="store_true")
    mode.add_argument("--execute", action="store_true")
    parser.add_argument("--base-url")
    parser.add_argument("--timeout", type=int, default=900)
    parser.add_argument("--poll-seconds", type=float, default=1.0)
    args = parser.parse_args()
    if args.prepare_only:
        print(prepare(args.job))
        return 0
    print(json.dumps(execute(args.job, args.base_url, args.timeout, args.poll_seconds), indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (FileNotFoundError, RuntimeError, TimeoutError, urllib.error.URLError) as error:
        raise SystemExit(f"ERROR: {error}")
