from __future__ import annotations

import argparse
import hashlib
import json
import mimetypes
import struct
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def image_dimensions(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return struct.unpack(">II", data[16:24])
    if data.startswith(b"\xff\xd8"):
        offset = 2
        sof_markers = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
        while offset + 9 < len(data):
            if data[offset] != 0xFF:
                offset += 1
                continue
            marker = data[offset + 1]
            offset += 2
            if marker in {0xD8, 0xD9}:
                continue
            segment_length = int.from_bytes(data[offset : offset + 2], "big")
            if marker in sof_markers:
                height = int.from_bytes(data[offset + 3 : offset + 5], "big")
                width = int.from_bytes(data[offset + 5 : offset + 7], "big")
                return width, height
            offset += segment_length
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        chunk = data[12:16]
        if chunk == b"VP8X":
            return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
        if chunk == b"VP8L":
            bits = int.from_bytes(data[21:25], "little")
            return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
        if chunk == b"VP8 ":
            return int.from_bytes(data[26:28], "little") & 0x3FFF, int.from_bytes(data[28:30], "little") & 0x3FFF
    raise ValueError(f"Não foi possível ler as dimensões de {path.name}")


def request_json(base_url: str, endpoint: str, payload: Any | None = None, timeout: int = 60) -> Any:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"} if data is not None else {}
    request = urllib.request.Request(base_url.rstrip("/") + endpoint, data=data, headers=headers)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def upload_image(base_url: str, image_path: Path, subfolder: str, timeout: int) -> str:
    boundary = "----text-symbol-remover-" + uuid.uuid4().hex
    mime = mimetypes.guess_type(image_path.name)[0] or "application/octet-stream"
    parts = [
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"type\"\r\n\r\ninput\r\n".encode(),
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\nfalse\r\n".encode(),
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"subfolder\"\r\n\r\n{subfolder}\r\n".encode(),
        (
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"image\"; "
            f"filename=\"{image_path.name}\"\r\nContent-Type: {mime}\r\n\r\n"
        ).encode(),
        image_path.read_bytes(),
        f"\r\n--{boundary}--\r\n".encode(),
    ]
    request = urllib.request.Request(
        base_url.rstrip("/") + "/upload/image",
        data=b"".join(parts),
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        uploaded = json.loads(response.read().decode("utf-8"))
    return f"{uploaded.get('subfolder', '')}/{uploaded['name']}".lstrip("/")


def preflight(config: dict[str, Any], workflow: dict[str, Any]) -> dict[str, Any]:
    base_url = config["server_url"].rstrip("/")
    system_stats = request_json(base_url, "/system_stats", timeout=config["request_timeout_seconds"])
    object_info = request_json(base_url, "/object_info", timeout=config["request_timeout_seconds"])
    required_nodes = sorted({node["class_type"] for node in workflow.values()})
    missing_nodes = [name for name in required_nodes if name not in object_info]
    if missing_nodes:
        raise RuntimeError("Nós ausentes no ComfyUI: " + ", ".join(missing_nodes))

    expected_models = config["expected_models"]
    model_checks = {
        "unet": expected_models["unet"] in object_info["UNETLoader"]["input"]["required"]["unet_name"][0],
        "clip": expected_models["clip"] in object_info["CLIPLoader"]["input"]["required"]["clip_name"][0],
        "vae": expected_models["vae"] in object_info["VAELoader"]["input"]["required"]["vae_name"][0],
        "lora": expected_models["lora"] in object_info["LoraLoaderModelOnly"]["input"]["required"]["lora_name"][0],
    }
    missing_models = [key for key, available in model_checks.items() if not available]
    if missing_models:
        raise RuntimeError("Modelos esperados não disponíveis: " + ", ".join(missing_models))

    return {
        "server_url": base_url,
        "comfyui_version": system_stats.get("system", {}).get("comfyui_version"),
        "required_nodes": required_nodes,
        "model_checks": model_checks,
    }


def configure_workflow(
    template: dict[str, Any],
    config: dict[str, Any],
    uploaded_name: str,
    seed: int,
    output_prefix: str,
    width: int,
    height: int,
) -> dict[str, Any]:
    workflow = json.loads(json.dumps(template))
    node_map = config["node_map"]
    workflow[node_map["input_image"]]["inputs"]["image"] = uploaded_name
    workflow[node_map["positive_prompt"]]["inputs"]["prompt"] = config["prompt"]
    workflow[node_map["negative_prompt"]]["inputs"]["prompt"] = config["negative_prompt"]
    workflow[node_map["sampler"]]["inputs"]["seed"] = seed
    workflow[node_map["resize"]]["inputs"]["width"] = width
    workflow[node_map["resize"]]["inputs"]["height"] = height
    workflow[node_map["output"]]["inputs"]["filename_prefix"] = output_prefix
    return workflow


def wait_for_history(base_url: str, prompt_id: str, poll_seconds: int, timeout_seconds: int) -> dict[str, Any]:
    deadline = time.time() + timeout_seconds
    while time.time() < deadline:
        history = request_json(base_url, f"/history/{prompt_id}", timeout=60)
        if prompt_id in history:
            record = history[prompt_id]
            status = record.get("status", {})
            if status.get("status_str") == "error":
                raise RuntimeError("ComfyUI retornou erro: " + json.dumps(status, ensure_ascii=False))
            return record
        time.sleep(poll_seconds)
    raise TimeoutError(f"Tempo limite de {timeout_seconds}s excedido para {prompt_id}")


def download_outputs(base_url: str, history: dict[str, Any], target_dir: Path, stem: str, run_id: str) -> list[str]:
    downloaded: list[str] = []
    target_dir.mkdir(parents=True, exist_ok=True)
    image_index = 0
    for node_output in history.get("outputs", {}).values():
        for image in node_output.get("images", []):
            image_index += 1
            query = urllib.parse.urlencode(
                {
                    "filename": image["filename"],
                    "subfolder": image.get("subfolder", ""),
                    "type": image.get("type", "output"),
                }
            )
            suffix = "" if image_index == 1 else f"__{image_index:02d}"
            target = target_dir / f"{stem}__cleaned__{run_id}{suffix}.png"
            with urllib.request.urlopen(base_url.rstrip("/") + "/view?" + query, timeout=120) as response:
                target.write_bytes(response.read())
            downloaded.append(str(target))
    if not downloaded:
        raise RuntimeError("Execução terminou sem produzir imagem")
    return downloaded


def process_image(
    image_path: Path,
    index: int,
    run_id: str,
    config: dict[str, Any],
    template: dict[str, Any],
    output_dir: Path,
    manifest_dir: Path,
) -> dict[str, Any]:
    seed = int(config["seed_base"]) + index
    width, height = image_dimensions(image_path)
    manifest: dict[str, Any] = {
        "run_id": run_id,
        "status": "running",
        "started_at": datetime.now().astimezone().isoformat(),
        "input": {"path": str(image_path), "sha256": sha256(image_path)},
        "input_dimensions": {"width": width, "height": height},
        "workflow_template": str(PROJECT_ROOT / config["workflow_template"]),
        "models": config["expected_models"],
        "prompt": config["prompt"],
        "negative_prompt": config["negative_prompt"],
        "seed": seed,
        "outputs": [],
        "visual_approval": "pending",
    }
    manifest_path = manifest_dir / f"{image_path.stem}__{run_id}.json"
    try:
        uploaded_name = upload_image(
            config["server_url"], image_path, f"text-symbol-remover/{run_id}", config["request_timeout_seconds"]
        )
        workflow = configure_workflow(
            template,
            config,
            uploaded_name,
            seed,
            f"text-symbol-remover/{run_id}/{image_path.stem}",
            width,
            height,
        )
        queued = request_json(
            config["server_url"],
            "/prompt",
            {"prompt": workflow, "client_id": str(uuid.uuid4())},
            timeout=config["request_timeout_seconds"],
        )
        prompt_id = queued["prompt_id"]
        manifest["prompt_id"] = prompt_id
        manifest["uploaded_name"] = uploaded_name
        write_json(manifest_path, manifest)
        history = wait_for_history(
            config["server_url"], prompt_id, config["poll_seconds"], config["job_timeout_seconds"]
        )
        manifest["outputs"] = download_outputs(
            config["server_url"], history, output_dir, image_path.stem, run_id
        )
        manifest["status"] = "success"
        manifest["technical_validation"] = "output_downloaded"
    except Exception as exc:
        manifest["status"] = "error"
        manifest["error"] = repr(exc)
    manifest["finished_at"] = datetime.now().astimezone().isoformat()
    write_json(manifest_path, manifest)
    return manifest


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Remove textos, logos e símbolos em lote via ComfyUI/Qwen Image Edit.")
    parser.add_argument("--input", type=Path, default=PROJECT_ROOT / "input", help="Pasta de imagens de entrada")
    parser.add_argument("--output", type=Path, default=PROJECT_ROOT / "output" / "final", help="Pasta de saída")
    parser.add_argument("--limit", type=int, default=None, help="Processa apenas as primeiras N imagens")
    parser.add_argument("--dry-run", action="store_true", help="Executa somente o preflight")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    config = read_json(PROJECT_ROOT / "config" / "settings.json")
    workflow = read_json(PROJECT_ROOT / config["workflow_template"])

    try:
        check = preflight(config, workflow)
    except (OSError, urllib.error.URLError, ValueError, RuntimeError) as exc:
        print(f"[ERRO] Preflight falhou: {exc}", file=sys.stderr)
        return 2

    print(f"[OK] ComfyUI {check['comfyui_version']} em {check['server_url']}")
    print("[OK] Nós e modelos necessários disponíveis")
    if args.dry_run:
        return 0

    input_dir = args.input.resolve()
    images = sorted(path for path in input_dir.iterdir() if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS)
    if args.limit is not None:
        images = images[: max(args.limit, 0)]
    if not images:
        print(f"[ERRO] Nenhuma imagem compatível em {input_dir}", file=sys.stderr)
        return 3

    run_id = datetime.now().strftime("%Y%m%d-%H%M%S")
    manifest_dir = PROJECT_ROOT / "manifests" / "jobs" / run_id
    print(f"[INFO] Run {run_id}: {len(images)} imagem(ns)")
    results = []
    for index, image_path in enumerate(images):
        print(f"[{index + 1}/{len(images)}] {image_path.name}")
        result = process_image(image_path, index, run_id, config, workflow, args.output.resolve(), manifest_dir)
        results.append(result)
        print(f"  -> {result['status']}")

    summary = {
        "run_id": run_id,
        "input_dir": str(input_dir),
        "output_dir": str(args.output.resolve()),
        "total": len(results),
        "success": sum(item["status"] == "success" for item in results),
        "errors": sum(item["status"] == "error" for item in results),
        "visual_approval": "pending",
        "results": results,
    }
    write_json(manifest_dir / "summary.json", summary)
    write_json(PROJECT_ROOT / "manifests" / "latest-run.json", summary)
    print(f"[FIM] {summary['success']} sucesso(s), {summary['errors']} erro(s)")
    print(f"[SAÍDA] {args.output.resolve()}")
    return 0 if summary["errors"] == 0 else 4


if __name__ == "__main__":
    raise SystemExit(main())
