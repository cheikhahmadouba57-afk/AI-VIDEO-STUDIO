#!/usr/bin/env python3
"""Build a Spanish octopus documentary Short with MoneyPrinterTurbo + Auto-Editor.

Uses real Pexels footage, MoneyPrinterTurbo's Edge TTS narration/render pipeline,
and Auto-Editor's audio-based pacing pass. No paid API keys, no subtitles, no
on-screen text, and no AI-generated visual footage.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work_octopus"
OUT = ROOT / "output"
MPT_HOME = ROOT / "mpt_home"
WORK.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)
MPT_HOME.mkdir(parents=True, exist_ok=True)
os.environ["MPT_HOME"] = str(MPT_HOME)

SCENES = [
    {
        "id": 1312397,
        "url": "https://www.pexels.com/video/video-of-an-octopus-underwater-1312397/",
        "creator": "Tom Fisk",
        "description": "Octopus moving across the ocean floor",
    },
    {
        "id": 17841948,
        "url": "https://www.pexels.com/video/octopus-swimming-underwater-17841948/",
        "creator": "Adrien JACTA",
        "description": "Octopus swimming underwater",
    },
    {
        "id": 34138210,
        "url": "https://www.pexels.com/video/camouflaged-octopus-in-underwater-scene-34138210/",
        "creator": "JUN HO LEE",
        "description": "Camouflaged octopus on the seabed",
    },
    {
        "id": 34253273,
        "url": "https://www.pexels.com/video/captivating-octopus-in-underwater-habitat-34253273/",
        "creator": "JUN HO LEE",
        "description": "Octopus moving through its reef habitat",
    },
]

SUBJECT = "El pulpo: tres corazones y sangre azul"
SCRIPT = (
    "Parece una criatura de otro planeta, pero el pulpo vive en nuestros océanos. "
    "Y su cuerpo esconde un secreto extraordinario: tiene tres corazones. "
    "Dos de ellos envían la sangre hacia las branquias, donde recoge oxígeno. "
    "El tercero distribuye esa sangre por el resto del cuerpo. "
    "Pero hay otra sorpresa: su sangre es azul. "
    "En lugar de hemoglobina basada en hierro, utiliza hemocianina, "
    "una proteína que contiene cobre y transporta el oxígeno. "
    "Tres corazones y sangre azul: una de las anatomías más sorprendentes del océano."
)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131 Safari/537.36",
    "Referer": "https://www.pexels.com/",
}


def run(command: list[str], *, capture: bool = False) -> subprocess.CompletedProcess:
    print("+", " ".join(command), flush=True)
    return subprocess.run(
        command,
        check=True,
        text=True,
        capture_output=capture,
    )


def probe_duration(path: Path) -> float:
    result = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ],
        text=True,
    )
    return float(result.strip())


def is_video(path: Path) -> bool:
    if not path.exists() or path.stat().st_size < 50_000:
        return False
    try:
        return probe_duration(path) > 1
    except Exception:
        return False


def download_clip(scene: dict, index: int) -> Path:
    target = WORK / f"octopus_{index:02d}.mp4"
    if is_video(target):
        return target

    yt_dlp = shutil.which("yt-dlp")
    if not yt_dlp:
        raise RuntimeError("yt-dlp is not installed.")

    template = WORK / f"octopus_{index:02d}.%(ext)s"
    base_command = [
        yt_dlp, "--no-warnings", "--no-playlist",
        "-f", "best[ext=mp4]/best",
        "--merge-output-format", "mp4",
        "-o", str(template),
        scene["url"],
    ]
    # Pexels sometimes protects its page with Cloudflare. yt-dlp documents
    # curl_cffi browser impersonation for this case.
    attempts = [
        base_command,
        base_command[:-3] + ["--extractor-args", "generic:impersonate"] + base_command[-3:],
    ]
    for command in attempts:
        try:
            run(command)
            break
        except subprocess.CalledProcessError as exc:
            print(f"yt-dlp attempt failed for Pexels {scene['id']}: {exc}", flush=True)

    candidates = [
        p for p in WORK.glob(f"octopus_{index:02d}.*")
        if p.suffix.lower() in {".mp4", ".mkv", ".webm"} and is_video(p)
    ]
    if candidates:
        chosen = max(candidates, key=lambda p: p.stat().st_size)
        if chosen != target:
            chosen.replace(target)
        return target

    # Last fallback: download the public Pexels endpoint with a browser-like TLS
    # fingerprint. No login, cookies, or paid API are used.
    temp = target.with_suffix(".part")
    download_url = f"https://www.pexels.com/download/video/{scene['id']}/"
    try:
        from curl_cffi import requests as curl_requests

        response = curl_requests.get(
            download_url,
            headers=HEADERS,
            impersonate="chrome",
            stream=True,
            timeout=120,
        )
        try:
            response.raise_for_status()
            content_type = response.headers.get("content-type", "").lower()
            if "text/html" in content_type:
                raise RuntimeError(f"Pexels returned HTML for video {scene['id']}.")
            with temp.open("wb") as output:
                for chunk in response.iter_content(1024 * 1024):
                    if chunk:
                        output.write(chunk)
        finally:
            response.close()
    except Exception as exc:
        temp.unlink(missing_ok=True)
        raise RuntimeError(
            f"Could not download Pexels video {scene['id']} after browser-impersonated retries: {exc}"
        ) from exc

    if not is_video(temp):
        temp.unlink(missing_ok=True)
        raise RuntimeError(f"Downloaded Pexels asset {scene['id']} is not a valid video.")
    temp.replace(target)
    return target


def newest_video(search_roots: list[Path], exclude: set[Path]) -> Path:
    candidates: list[Path] = []
    for base in search_roots:
        if base.exists():
            candidates.extend(
                p for p in base.rglob("*.mp4")
                if p.resolve() not in exclude and is_video(p)
            )
    if not candidates:
        raise RuntimeError("MoneyPrinterTurbo finished but no MP4 output was found.")
    return max(candidates, key=lambda p: p.stat().st_mtime)


def generate_with_moneyprinter(materials: list[Path]) -> Path:
    command = [
        "mpt", "cli",
        "--video-subject", SUBJECT,
        "--video-script", SCRIPT,
        "--video-language", "es-ES",
        "--video-source", "local",
        "--video-materials", ",".join(str(p.resolve()) for p in materials),
        "--video-aspect", "9:16",
        "--video-fit-mode", "cover",
        "--video-concat-mode", "sequential",
        "--video-clip-duration", "8",
        "--voice-name", "es-ES-AlvaroNeural",
        "--voice-rate", "1.0",
        "--bgm-type", "none",
        "--no-subtitle-enabled",
        "--n-threads", "2",
    ]
    result = run(command, capture=True)
    if result.stderr:
        print(result.stderr[-12000:], file=sys.stderr, flush=True)
    if not result.stdout.strip():
        raise RuntimeError("MoneyPrinterTurbo returned no task result.")

    # The CLI prints one machine-readable JSON object after its log output.
    payload = None
    for line in reversed(result.stdout.splitlines()):
        try:
            payload = json.loads(line)
            break
        except json.JSONDecodeError:
            continue
    if not isinstance(payload, dict):
        raise RuntimeError("Could not read MoneyPrinterTurbo's task result.")
    task_result = payload.get("result", payload)
    if task_result.get("state") == "failed":
        raise RuntimeError(str(task_result.get("error", "MoneyPrinterTurbo task failed.")))

    paths = task_result.get("videos") or []
    for raw in paths:
        candidate = Path(raw)
        options = [candidate, ROOT / candidate, MPT_HOME / candidate]
        for option in options:
            if option.exists() and is_video(option):
                return option.resolve()

    task_id = payload.get("task_id")
    roots = [MPT_HOME / "storage" / "tasks", ROOT / "storage" / "tasks"]
    if task_id:
        roots = [root / str(task_id) for root in roots] + roots
    return newest_video(roots, set(material.resolve() for material in materials))


def main() -> None:
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("FFmpeg and FFprobe must be installed.")
    if not shutil.which("mpt"):
        raise RuntimeError("MoneyPrinterTurbo (mpt) is not installed.")
    if not shutil.which("auto-editor"):
        raise RuntimeError("Auto-Editor is not installed.")

    downloaded = []
    for index, scene in enumerate(SCENES, 1):
        print(f"Downloading footage {index}/{len(SCENES)}: {scene['description']}", flush=True)
        downloaded.append(download_clip(scene, index))

    raw_video = generate_with_moneyprinter(downloaded)
    final_video = OUT / "octopus_tres_corazones_es.mp4"

    # Tighten only near-silent gaps, retaining a small margin so narration remains natural.
    run(
        [
            "auto-editor", str(raw_video),
            "--edit", "audio:threshold=0.015",
            "--margin", "0.25sec",
            "--output", str(final_video),
        ]
    )

    if not is_video(final_video):
        raise RuntimeError("Auto-Editor did not produce a valid final MP4.")

    probe = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=codec_name,width,height,r_frame_rate",
            "-of", "json", str(final_video),
        ],
        text=True,
    )
    metadata = json.loads(probe)["streams"][0]
    if metadata["width"] != 1080 or metadata["height"] != 1920:
        raise RuntimeError(f"Unexpected video dimensions: {metadata['width']}x{metadata['height']}")

    (OUT / "narration_espanol.txt").write_text(SCRIPT + "\n", encoding="utf-8")
    credits = [
        "Short documentary: El pulpo: tres corazones y sangre azul",
        "Visuals: real Pexels stock footage. See each original page for the Pexels license and creator details.",
        "",
    ]
    credits += [
        f"- {scene['description']} — {scene['creator']} — {scene['url']}"
        for scene in SCENES
    ]
    credits += [
        "",
        "Scientific reference: Smithsonian Ocean, Cephalopods — Octopuses, Squids, Cuttlefish, and Nautilus:",
        "https://ocean.si.edu/ocean-life/invertebrates/octopuses-squids-and-relatives",
        "",
        "Production: MoneyPrinterTurbo (Edge TTS + video rendering) and Auto-Editor (audio-pacing pass).",
        "No subtitles or on-screen text. No AI-generated video imagery.",
    ]
    (OUT / "creditos.txt").write_text("\n".join(credits) + "\n", encoding="utf-8")

    print(
        f"SUCCESS: {final_video} | {final_video.stat().st_size // 1_000_000} MB "
        f"| {probe_duration(final_video):.1f}s | {metadata['width']}x{metadata['height']}",
        flush=True,
    )


if __name__ == "__main__":
    main()
