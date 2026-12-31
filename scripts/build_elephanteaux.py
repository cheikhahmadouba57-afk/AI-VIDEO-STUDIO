#!/usr/bin/env python3
"""Create a Spanish elephant Short from real Pexels footage; no on-screen text."""
from pathlib import Path
import html
import re
import shutil
import subprocess
import sys
import requests

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work_elephanteaux"
OUT = ROOT / "output"
WORK.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)

SCENES = [
    {
        "id": 11760786,
        "page": "https://www.pexels.com/video/an-african-elephant-and-its-baby-11760786/",
        "start": 0,
        "text": "En una manada, las crías crecen cerca de los adultos y observan constantemente lo que ocurre a su alrededor.",
        "credit": "Roman Odintsov",
        "description": "Madre elefante y su cría en la sabana",
    },
    {
        "id": 35162269,
        "page": "https://www.pexels.com/video/elephant-eating-with-trunk-outdoors-35162269/",
        "start": 0,
        "text": "La trompa les permite explorar, alcanzar ramas y llevar alimento hasta la boca.",
        "credit": "Ravi Kant",
        "description": "Primer plano de un elefante sujetando una rama con la trompa",
    },
    {
        "id": 31337933,
        "page": "https://www.pexels.com/video/playful-baby-elephant-in-australian-zoo-31337933/",
        "start": 6,
        "text": "Durante el crecimiento, los pequeños exploran su entorno jugando y practicando nuevos movimientos.",
        "credit": "Joolsmagools",
        "description": "Elefante joven jugando en un zoológico",
    },
    {
        "id": 35516995,
        "page": "https://www.pexels.com/video/playful-baby-elephants-splashing-in-water-35516995/",
        "start": 8,
        "text": "En el agua, chapotean y descubren otra forma de jugar. Cada experiencia les ayuda a conocer mejor el mundo que los rodea.",
        "credit": "Joolsmagools",
        "description": "Elefantes jóvenes jugando en el agua, en un zoológico",
    },
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131 Safari/537.36",
    "Referer": "https://www.pexels.com/",
}

def run(args):
    print("+", " ".join(map(str, args)), flush=True)
    subprocess.run(args, check=True)

def duration(path):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ], text=True)
    return float(out.strip())

def is_video(path):
    if not path.exists() or path.stat().st_size < 50000:
        return False
    try:
        duration(path)
        return True
    except Exception:
        return False

def media_urls(page):
    page = html.unescape(page).replace("\\/", "/").replace("\\u0026", "&")
    pattern = r'https?://videos\.pexels\.com/video-files/[^"\'\s<>]+?\.mp4(?:\?[^"\'\s<>]*)?'
    return list(dict.fromkeys(re.findall(pattern, page)))

def get_clip(scene):
    dest = WORK / f"pexels_{scene['id']}.mp4"
    if is_video(dest):
        return dest

    # Pexels blocks ordinary page requests from GitHub runners (HTTP 403).
    # Try yt-dlp directly first; only then try the public download endpoint.
    ytdlp = shutil.which("yt-dlp")
    if ytdlp:
        try:
            run([ytdlp, "--no-warnings", "--no-playlist", "-f", "best[ext=mp4]/best",
                 "--merge-output-format", "mp4",
                 "-o", str(WORK / f"pexels_{scene['id']}.%(ext)s"), scene["page"]])
            for candidate in WORK.glob(f"pexels_{scene['id']}.*"):
                if candidate.suffix.lower() in (".mp4", ".mkv", ".webm") and is_video(candidate):
                    if candidate != dest:
                        candidate.replace(dest)
                    return dest
        except Exception as exc:
            print(f"yt-dlp could not retrieve {scene['id']}: {exc}", flush=True)

    session = requests.Session()
    urls = [f"https://www.pexels.com/download/video/{scene['id']}/"]
    for url in urls:
        try:
            temp = dest.with_suffix(".part")
            with session.get(url, headers=HEADERS, stream=True, timeout=(20, 120)) as r:
                r.raise_for_status()
                if "text/html" in r.headers.get("content-type", "").lower():
                    continue
                with temp.open("wb") as f:
                    for chunk in r.iter_content(1024 * 1024):
                        if chunk:
                            f.write(chunk)
            if is_video(temp):
                temp.replace(dest)
                return dest
            temp.unlink(missing_ok=True)
        except Exception as exc:
            print(f"Could not download {scene['id']} from {url}: {exc}", flush=True)

    raise RuntimeError(f"Cannot retrieve Pexels video {scene['id']}; no still-image fallback is allowed.")

def main():
    voice_files = []
    video_files = []
    credits = []
    for i, scene in enumerate(SCENES, 1):
        print(f"Scene {i}/{len(SCENES)}: {scene['description']}", flush=True)
        clip = get_clip(scene)
        voice = WORK / f"voice_{i:02d}.mp3"
        run([sys.executable, "-m", "edge_tts", "--voice", "es-ES-AlvaroNeural",
             "--rate=-5%", "--text", scene["text"], "--write-media", str(voice)])
        voice_len = duration(voice)
        clip_len = duration(clip)
        start = min(float(scene["start"]), max(0, clip_len - voice_len - 0.2))
        segment = WORK / f"scene_{i:02d}.mp4"
        vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30"
        run(["ffmpeg", "-y", "-ss", str(start), "-i", str(clip), "-t", f"{voice_len:.3f}",
             "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30", str(segment)])
        voice_files.append(voice)
        video_files.append(segment)
        credits.append(f"- {scene['description']} — {scene['credit']} — {scene['page']}")

    concat_list = WORK / "video_concat.txt"
    concat_list.write_text("".join(f"file '{p.as_posix()}'\n" for p in video_files), encoding="utf-8")
    video = WORK / "video_sin_texto.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list),
         "-c", "copy", "-movflags", "+faststart", str(video)])

    voice_list = WORK / "voice_concat.txt"
    voice_list.write_text("".join(f"file '{p.as_posix()}'\n" for p in voice_files), encoding="utf-8")
    narration = OUT / "narracion_espanol.mp3"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(voice_list),
         "-c:a", "libmp3lame", "-q:a", "3", str(narration)])

    final = OUT / "elefantes_aprendiendo_es.mp4"
    run(["ffmpeg", "-y", "-i", str(video), "-i", str(narration),
         "-map", "0:v:0", "-map", "1:a:0", "-shortest",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
         "-movflags", "+faststart", "-metadata", "title=Cómo aprenden los elefantes jóvenes",
         str(final)])

    (OUT / "creditos.txt").write_text(
        "Vídeos de Pexels, indicados como gratuitos en sus páginas de origen.\n"
        + "\n".join(credits) + "\n",
        encoding="utf-8",
    )
    if not final.exists() or final.stat().st_size < 300000:
        raise RuntimeError("El MP4 final no existe o es demasiado pequeño.")
    print(f"SUCCESS: {final} | {final.stat().st_size // 1000000} MB | {duration(final):.1f}s")

if __name__ == "__main__":
    main()
