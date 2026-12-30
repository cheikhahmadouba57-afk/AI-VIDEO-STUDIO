import os
import tempfile
import traceback
from pathlib import Path

import spaces  # Import before torch/diffusers so ZeroGPU can patch CUDA.
import gradio as gr
import torch
from diffusers import AutoencoderKLWan, WanPipeline
from diffusers.utils import export_to_video

MODEL_ID = "Wan-AI/Wan2.2-TI2V-5B-Diffusers"
FPS = 24
NEGATIVE_DEFAULT = (
    "blurry, low quality, flicker, distorted anatomy, deformed hands, "
    "extra fingers, duplicate subjects, text, subtitles, watermark, "
    "static image, inconsistent character, poor composition"
)

# ZeroGPU expects the model to be placed on CUDA at module startup.
# Its CUDA emulation layer allows this even though a physical GPU is only
# allocated while a function decorated with @spaces.GPU is running.
pipe = None
MODEL_LOAD_ERROR = None

try:
    vae = AutoencoderKLWan.from_pretrained(
        MODEL_ID,
        subfolder="vae",
        torch_dtype=torch.float32,
    )
    pipe = WanPipeline.from_pretrained(
        MODEL_ID,
        vae=vae,
        torch_dtype=torch.bfloat16,
    )
    pipe.to("cuda")
except Exception as exc:  # Keep the UI available so startup errors are visible.
    MODEL_LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    print("Wan model could not be loaded:")
    traceback.print_exc()


@spaces.GPU(duration=240)
def generate_video(
    prompt: str,
    negative_prompt: str,
    duration_preset: str,
    resolution_preset: str,
    steps: int,
    seed: int,
    progress=gr.Progress(track_tqdm=True),
):
    if not prompt or not prompt.strip():
        raise gr.Error("Écris d'abord une description de la vidéo.")
    if pipe is None:
        raise gr.Error(
            "Le modèle Wan 2.2 n'a pas pu être chargé. "
            f"Détail technique : {MODEL_LOAD_ERROR or 'erreur inconnue'}"
        )

    # Keep the free-tier first test short. Wan uses frame counts of 4n+1.
    frame_options = {
        "Très court (17 images, environ 0,7 s)": 17,
        "Court (33 images, environ 1,4 s)": 33,
        "Test plus long (49 images, environ 2 s)": 49,
    }
    size_options = {
        "Aperçu vertical (448 × 768)": (768, 448),
        "Standard vertical (512 × 896)": (896, 512),
        "720p vertical (704 × 1280)": (1280, 704),
    }
    num_frames = frame_options[duration_preset]
    height, width = size_options[resolution_preset]

    try:
        generator = torch.Generator(device="cuda").manual_seed(int(seed))
        with torch.inference_mode():
            output = pipe(
                prompt=prompt.strip(),
                negative_prompt=(negative_prompt or NEGATIVE_DEFAULT).strip(),
                height=height,
                width=width,
                num_frames=num_frames,
                num_inference_steps=int(steps),
                guidance_scale=5.0,
                generator=generator,
            )

        frames = output.frames[0]
        output_path = Path(tempfile.gettempdir()) / f"wan22_{seed}_{num_frames}.mp4"
        export_to_video(frames, str(output_path), fps=FPS)

        if not output_path.exists() or output_path.stat().st_size == 0:
            raise RuntimeError("Le fichier MP4 n'a pas été créé.")
        return str(output_path), (
            f"Vidéo créée : {num_frames} images à {FPS} images/s, "
            f"{width} × {height}, {steps} étapes."
        )
    except Exception as exc:
        traceback.print_exc()
        raise gr.Error(
            f"La génération a échoué : {type(exc).__name__}: {exc}. "
            "Vérifie les quotas ZeroGPU et les journaux du Space avant de relancer."
        ) from exc


with gr.Blocks(title="AI Video Studio — Wan 2.2", theme=gr.themes.Soft()) as demo:
    gr.Markdown(
        """
        # 🎬 AI Video Studio — Wan 2.2
        **Génère un clip vidéo à partir d'une description.**
        
        Le modèle est open source. La génération tourne sur le GPU du Space Hugging Face,
        pas sur ton ordinateur.
        """
    )
    with gr.Row():
        with gr.Column(scale=3):
            prompt = gr.Textbox(
                label="Décris la vidéo",
                placeholder=(
                    "Exemple : Un petit chat blanc traverse lentement une rue enneigée "
                    "la nuit, lumière cinématographique, caméra fluide..."
                ),
                lines=5,
                max_lines=10,
            )
            negative = gr.Textbox(
                label="Éléments à éviter (facultatif)",
                value=NEGATIVE_DEFAULT,
                lines=2,
            )
            duration = gr.Dropdown(
                choices=[
                    "Très court (17 images, environ 0,7 s)",
                    "Court (33 images, environ 1,4 s)",
                    "Test plus long (49 images, environ 2 s)",
                ],
                value="Très court (17 images, environ 0,7 s)",
                label="Durée du premier test",
            )
            resolution = gr.Dropdown(
                choices=[
                    "Aperçu vertical (448 × 768)",
                    "Standard vertical (512 × 896)",
                    "720p vertical (704 × 1280)",
                ],
                value="Aperçu vertical (448 × 768)",
                label="Résolution",
            )
            steps = gr.Slider(
                minimum=8,
                maximum=30,
                value=8,
                step=1,
                label="Étapes de génération (plus = plus lent, souvent plus détaillé)",
            )
            seed = gr.Number(value=42, precision=0, label="Graine (seed)")
            run = gr.Button("✨ Générer la vidéo", variant="primary")
        with gr.Column(scale=2):
            video = gr.Video(label="Résultat MP4")
            status = gr.Textbox(label="État", interactive=False)

    gr.Markdown(
        """
        ### À savoir avant de lancer
        - Le premier démarrage télécharge plusieurs gigaoctets de poids du modèle.
        - Le quota ZeroGPU gratuit est limité à **5 minutes de GPU par jour**.
        - Commence avec le préréglage très court et l'aperçu vertical.
        - Les rendus 720p de plusieurs secondes peuvent dépasser le quota gratuit.
        - Une erreur ou une interruption ne signifie pas qu'il faut cliquer plusieurs fois :
          vérifie d'abord l'état et les journaux du Space.
        """
    )
    run.click(
        fn=generate_video,
        inputs=[prompt, negative, duration, resolution, steps, seed],
        outputs=[video, status],
    )

if __name__ == "__main__":
    demo.queue(max_size=1).launch()
