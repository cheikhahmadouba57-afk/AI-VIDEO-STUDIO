#!/usr/bin/env python3
"""Assemble un mini-documentaire animalier à partir de vidéos Pexels gratuites.

Le script télécharge des clips Pexels, crée une narration française avec Edge TTS,
grave les sous-titres et assemble un MP4 vertical. Il n'utilise aucun service payant.
"""
from __future__ import annotations

import html
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Iterable

import requests

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work_elephanteaux"
OUT = ROOT / "output"
WORK.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)

SOURCES = [
    {
        "id": 11760786,
        "title": "An African Elephant and its Baby",
        "page": "https://www.pexels.com/video/an-african-elephant-and-its-baby-11760786/",
        "creator": "Roman Odintsov",
        "start": 0.0,
        "segment": 8.5,
    },
    {
        "id": 11760785,
        "title": "An African Elephant Mother and her Baby in a Grassland",
        "page": "https://www.pexels.com/video/an-african-elephant-mother-and-her-baby-in-a-grassland-11760785/",
        "creator": "Roman Odintsov",
        "start": 2.0,
        "segment": 8.5,
    },
    {
        "id": 31337933,
        "title": "Playful Baby Elephant in Australian Zoo",
        "page": "https://www.pexels.com/video/playful-baby-elephant-in-australian-zoo-31337933/",
        "creator": "Joolsmagools",
        "start": 6.0,
        "segment": 8.5,
    },
    {
        "id": 35533013,
        "title": "Playful Elephant Calves Enjoying Water Fun",
        "page": "https://www.pexels.com/video/playful-elephant-calves-enjoying-water-fun-35533013/",
        "creator": "Joolsmagools",
        "start": 0.0,
        "segment": 8.5,
    },
    {
        "id": 31337933,
        "title": "Playful Baby Elephant in Australian Zoo (second excerpt)",
        "page": "https://www.pexels.com/video/playful-baby-elephant-in-australian-zoo-31337933/",
        "creator": "Joolsmagools",
        "start": 24.0,
        "segment": 8.5,
    },
    {
        "id": 11760786,
        "title": "An African Elephant and its Baby (closing excerpt)",
        "page": "https://www.pexels.com/video/an-african-elephant-and-its-baby-11760786/",
        "creator": "Roman Odintsov",
        "start": 10.0,
        "segment": 8.5,
    },
]

NARRATION = (
    "Chez les éléphanteaux, la trompe est un outil extraordinaire… "
    "mais il faut du temps pour la maîtriser. À la naissance, le petit "
    "ne sait pas encore la commander avec précision. Pour boire le lait "
    "de sa mère, il utilise sa bouche. Sa trompe, elle, se balance, se plie "
    "et explore tout ce qui l'entoure. En observant les adultes, il apprend "
    "peu à peu à saisir une feuille, à sentir et à manipuler les objets. "
    "Pour boire de l'eau, il aspire l'eau dans sa trompe, puis la verse "
    "dans sa bouche. Chaque essai compte. Les jeux et l'entraînement "
    "l'aident à gagner en coordination. Près de sa mère et du troupeau, "
    "le petit apprend un geste après l'autre. Une trompe maladroite au "
    "départ devient bientôt l'un de ses outils les plus étonnants."
)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Referer": "https://www.pexels.com/",
    "Accept": "video/mp4,video/*;q=0.9,*/*;q=0.8",
}


def run(command: list[str], *, cwd: Path | None = None) -> None:
    print("+", " ".join(str(part) for part in command), flush=True)
    subprocess.run(command, cwd=cwd, check=True)


def probe_duration(path: Path) -> float:
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ],
        check=True, capture_output=True, text=True,
    )
    return float(result.stdout.strip())


def valid_video(path: Path) -> bool:
    if not path.exists() or path.stat().st_size < 50_000:
        return False
    try:
        probe_duration(path)
        return True
    except Exception:
        return False


def try_download(session: requests.Session, url: str, destination: Path) -> bool:
    temporary = destination.with_suffix(".part")
    try:
        with session.get(url, headers=HEADERS, stream=True, timeout=(20, 120)) as response:
            response.raise_for_status()
            content_type = response.headers.get("content-type", "").lower()
            if "text/html" in content_type:
                return False
            with temporary.open("wb") as handle:
                for chunk in response.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        handle.write(chunk)
        if valid_video(temporary):
            temporary.replace(destination)
            print(f"Clip téléchargé : {destination.name} ({destination.stat().st_size // 1_000_000} Mo)")
            return True
    except Exception as exc:
        print(f"Téléchargement direct non disponible ({url}) : {exc}")
    temporary.unlink(missing_ok=True)
    return False


def extract_video_urls(page_html: str) -> list[str]:
    decoded = html.unescape(page_html).replace("\\/", "/").replace("\\u0026", "&")
    patterns = [
        r'https?://videos\.pexels\.com/video-files/[^"\'\s<>]+?\.mp4(?:\?[^"\'\s<>]*)?',
        r'https?://images\.pexels\.com/[^"\'\s<>]+?\.mp4(?:\?[^"\'\s<>]*)?',
    ]
    found: list[str] = []
    for pattern in patterns:
        found.extend(re.findall(pattern, decoded))
    # Keep unique URLs while preserving their order.
    return list(dict.fromkeys(found))


def download_clip(source: dict) -> Path:
    destination = WORK / f"pexels_{source['id']}.mp4"
    if valid_video(destination):
        return destination

    session = requests.Session()
    download_page = f"https://www.pexels.com/download/video/{source['id']}/"
    if try_download(session, download_page, destination):
        return destination

    page_response = session.get(source["page"], headers=HEADERS, timeout=45)
    page_response.raise_for_status()
    for media_url in extract_video_urls(page_response.text):
        if try_download(session, media_url, destination):
            return destination

    # Last fallback: yt-dlp's generic extractor, if the public page exposes a media stream.
    ytdlp_path = shutil_which("yt-dlp")
    if ytdlp_path:
        template = WORK / f"pexels_{source['id']}.%(ext)s"
        command = [
            ytdlp_path, "--no-warnings", "--no-playlist",
            "-f", "best[ext=mp4]/best",
            "-o", str(template), source["page"],
        ]
        try:
            run(command)
            candidates = sorted(WORK.glob(f"pexels_{source['id']}.*"))
            for candidate in candidates:
                if candidate.suffix.lower() in {".mp4", ".mkv", ".webm"} and valid_video(candidate):
                    if candidate != destination:
                        candidate.replace(destination)
                    return destination
        except Exception as exc:
            print(f"yt-dlp n'a pas pu récupérer la vidéo {source['id']} : {exc}")

    raise RuntimeError(
        f"Impossible de récupérer le clip Pexels {source['id']}. "
        "Le site a peut-être bloqué le téléchargement automatisé. "
        "Aucune image fixe ne sera utilisée à la place."
    )


def shutil_which(program: str) -> str | None:
    import shutil
    return shutil.which(program)


def main() -> None:
    print("1/5 — Téléchargement des vidéos Pexels gratuites", flush=True)
    clip_paths: dict[int, Path] = {}
    for source in SOURCES:
        clip_paths[source["id"]] = download_clip(source)

    print("2/5 — Création de la narration française et des sous-titres", flush=True)
    narration = OUT / "narration.mp3"
    subtitles = OUT / "narration.srt"
    run([
        sys.executable, "-m", "edge_tts",
        "--voice", "fr-FR-HenriNeural",
        "--rate=-8%",
        "--text", NARRATION,
        "--write-media", str(narration),
        "--write-subtitles", str(subtitles),
    ])

    print("3/5 — Découpage et mise au format vertical 9:16", flush=True)
    segments: list[Path] = []
    font = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    for index, source in enumerate(SOURCES, start=1):
        segment_path = WORK / f"scene_{index:02d}.mp4"
        input_path = clip_paths[source["id"]]
        start = float(source["start"])
        duration = float(source["segment"])
        label = "DOCUMENTAIRE ANIMALIER"
        video_filter = (
            "scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920,setsar=1,fps=30,"
            "eq=contrast=1.03:saturation=1.06,"
            f"drawtext=fontfile={font}:text='{label}':"
            "fontcolor=white:fontsize=32:x=55:y=75:"
            "box=1:boxcolor=black@0.32:boxborderw=12"
        )
        run([
            "ffmpeg", "-y", "-ss", str(start), "-i", str(input_path),
            "-t", str(duration), "-vf", video_filter,
            "-an", "-c:v", "libx264", "-preset", "veryfast",
            "-crf", "21", "-pix_fmt", "yuv420p", "-r", "30",
            str(segment_path),
        ])
        segments.append(segment_path)

    print("4/5 — Assemblage des scènes avec transitions", flush=True)
    fade = 0.35
    segment_duration = float(SOURCES[0]["segment"])
    filters = []
    last_label = "[0:v]"
    for index in range(1, len(segments)):
        output_label = f"[v{index}]"
        offset = index * segment_duration - index * fade
        filters.append(
            f"{last_label}[{index}:v]xfade=transition=fade:"
            f"duration={fade}:offset={offset:.3f}{output_label}"
        )
        last_label = output_label

    video_only = WORK / "video_sans_son.mp4"
    run([
        "ffmpeg", "-y",
        *[item for path in segments for item in ("-i", str(path))],
        "-filter_complex", ";".join(filters),
        "-map", last_label,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-pix_fmt", "yuv420p", "-r", "30",
        str(video_only),
    ])

    voice_duration = probe_duration(narration)
    music = WORK / "ambiance_originale.m4a"
    # Petite nappe musicale originale, synthétisée localement par FFmpeg.
    music_filter = (
        "[0:a]volume=0.030[a0];"
        "[1:a]volume=0.022[a1];"
        "[2:a]volume=0.016[a2];"
        "[a0][a1][a2]amix=inputs=3:normalize=0,"
        "lowpass=f=1100,afade=t=in:st=0:d=2,"
        f"afade=t=out:st={max(2, voice_duration - 3):.2f}:d=3[a]"
    )
    run([
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", f"sine=frequency=146.83:sample_rate=48000:duration={voice_duration + 3}",
        "-f", "lavfi", "-i", f"sine=frequency=174.61:sample_rate=48000:duration={voice_duration + 3}",
        "-f", "lavfi", "-i", f"sine=frequency=220:sample_rate=48000:duration={voice_duration + 3}",
        "-filter_complex", music_filter, "-map", "[a]",
        "-c:a", "aac", str(music),
    ])

    final_video = OUT / "documentaire_elephanteaux.mp4"
    subtitle_path = str(subtitles).replace("\\", "/").replace(":", r"\:")
    subtitle_style = (
        "FontName=DejaVu Sans,FontSize=38,Bold=1,"
        "PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,"
        "BorderStyle=1,Outline=3,Shadow=1,Alignment=2,"
        "MarginL=75,MarginR=75,MarginV=190"
    )
    video_filter = (
        "drawtext=fontfile=" + font +
        ":text='LES ÉLÉPHANTEAUX':fontcolor=white:fontsize=58:"
        "borderw=3:bordercolor=black:x=(w-text_w)/2:y=150:"
        "enable='lt(t,3)',"
        f"subtitles='{subtitle_path}':force_style='{subtitle_style}'"
    )
    print("5/5 — Export MP4 avec narration, musique et sous-titres", flush=True)
    run([
        "ffmpeg", "-y", "-i", str(video_only), "-i", str(narration), "-i", str(music),
        "-vf", video_filter,
        "-filter_complex", "[1:a]volume=1.0[voice];[2:a]volume=0.65[bed];"
                           "[voice][bed]amix=inputs=2:duration=first:dropout_transition=2[aout]",
        "-map", "0:v", "-map", "[aout]", "-shortest",
        "-c:v", "libx264", "-preset", "fast", "-crf", "20",
        "-pix_fmt", "yuv420p", "-r", "30",
        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
        "-metadata", "title=Les éléphanteaux : apprendre à maîtriser sa trompe",
        "-metadata", "comment=Montage original avec séquences vidéo sous licence Pexels",
        str(final_video),
    ])

    credits = OUT / "credits.txt"
    credits.write_text(
        "SÉQUENCES VIDÉO — PEXELS (licence gratuite indiquée sur les pages sources)\n\n"
        + "\n".join(
            f"- {source['title']} — {source['creator']} — {source['page']}"
            for source in SOURCES
        )
        + "\n\nLes scènes de zoo sont des images de contexte et ne sont pas présentées comme des observations en milieu sauvage.\n",
        encoding="utf-8",
    )
    description = OUT / "description_youtube.txt"
    description.write_text(
        "Les éléphanteaux doivent apprendre à coordonner leur trompe et leurs mouvements. "
        "Ce court documentaire explique cet apprentissage, de la tétée aux premiers gestes "
        "pour saisir et boire.\n\n"
        "Séquences vidéo : Pexels. Crédits et liens : voir credits.txt.\n"
        "Les scènes de zoo sont signalées dans les crédits.\n",
        encoding="utf-8",
    )

    if not final_video.exists() or final_video.stat().st_size < 300_000:
        raise RuntimeError("Le MP4 final est absent ou anormalement petit.")
    print(
        f"SUCCÈS — {final_video} — {final_video.stat().st_size // 1_000_000} Mo — "
        f"{probe_duration(final_video):.1f} secondes",
        flush=True,
    )


if __name__ == "__main__":
    main()
