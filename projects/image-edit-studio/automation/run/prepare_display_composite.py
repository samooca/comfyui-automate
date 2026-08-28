from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def load_job(job_id: str) -> tuple[Path, dict]:
    job_root = PROJECT_ROOT / "jobs" / job_id
    job_file = job_root / "job.json"
    if not job_file.is_file():
        raise FileNotFoundError(f"Job not found: {job_file}")
    return job_root, json.loads(job_file.read_text(encoding="utf-8"))


def resolve_ffmpeg(explicit: str | None = None) -> str:
    if explicit:
        candidate = Path(explicit)
        if candidate.is_file():
            return str(candidate)
        raise FileNotFoundError(f"FFmpeg not found: {candidate}")
    found = shutil.which("ffmpeg.exe") or shutil.which("ffmpeg")
    if not found:
        raise FileNotFoundError("FFmpeg was not found in PATH. Use --ffmpeg with the full path.")
    return found


def prepare(job_id: str, ffmpeg: str | None = None, overwrite: bool = True) -> Path:
    job_root, job = load_job(job_id)
    paths = job["inputs"]
    artwork = job_root / paths["artwork"]
    mask = job_root / paths["mask"]
    output = job_root / paths["warped_artwork"]
    for required in (artwork, mask):
        if not required.is_file():
            raise FileNotFoundError(f"Required input not found: {required}")

    width = int(job["placement"]["canvas_width"])
    height = int(job["placement"]["canvas_height"])
    quad = job["placement"]["quad"]
    tl, tr = quad["top_left"], quad["top_right"]
    bl, br = quad["bottom_left"], quad["bottom_right"]
    perspective = (
        f"perspective=x0={tl[0]}:y0={tl[1]}:x1={tr[0]}:y1={tr[1]}:"
        f"x2={bl[0]}:y2={bl[1]}:x3={br[0]}:y3={br[1]}:"
        "sense=destination:interpolation=cubic"
    )
    graph = (
        f"[0:v]scale={width}:{height}:flags=lanczos,format=rgb24,{perspective}[warped];"
        f"[1:v]scale={width}:{height}:flags=lanczos,format=gray[alpha];"
        "[warped][alpha]alphamerge[out]"
    )

    output.parent.mkdir(parents=True, exist_ok=True)
    command = [
        resolve_ffmpeg(ffmpeg), "-hide_banner", "-loglevel", "error",
        "-y" if overwrite else "-n", "-i", str(artwork), "-i", str(mask),
        "-filter_complex", graph, "-map", "[out]", "-frames:v", "1", str(output),
    ]
    subprocess.run(command, check=True)
    if not output.is_file() or output.stat().st_size == 0:
        raise RuntimeError(f"FFmpeg did not create a valid output: {output}")
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare perspective-warped artwork for a display composite job.")
    parser.add_argument("--job", required=True, help="Job directory name under projects/image-edit-studio/jobs.")
    parser.add_argument("--ffmpeg", help="Optional full path to ffmpeg.exe.")
    args = parser.parse_args()
    print(prepare(args.job, args.ffmpeg))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
