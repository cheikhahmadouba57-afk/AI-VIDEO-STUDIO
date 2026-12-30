---
title: AI Video Studio - Wan 2.2
emoji: 🎬
colorFrom: purple
colorTo: blue
sdk: gradio
sdk_version: 6.15.1
python_version: "3.12"
app_file: app.py
short_description: Text-to-video with the open Wan 2.2 TI2V-5B model
startup_duration_timeout: 30m
models:
  - Wan-AI/Wan2.2-TI2V-5B-Diffusers
---

# AI Video Studio — Wan 2.2

A small French-language Gradio studio for **text-to-video** using the open Wan 2.2 TI2V-5B Diffusers model.

## What this repository contains

- `app.py`: Gradio interface and video-generation pipeline.
- `requirements.txt`: dependencies for the Hugging Face Space.
- `.github/workflows/check.yml`: lightweight syntax checks on GitHub Actions.
- `.github/workflows/sync-to-hf.yml`: optional manual/push synchronization to a Hugging Face Space.

## Important: GitHub stores the code; it does not provide the GPU

Wan 2.2 is too demanding for this project's 4 GB RAM / CPU-only computer and for standard GitHub Actions runners. The intended free experiment is to run the Gradio app on **Hugging Face Spaces ZeroGPU**, not on GitHub Actions.

The official Wan 2.2 TI2V-5B model supports text-to-video and image-to-video at 720p/24 fps. The official instructions list at least 24 GB of GPU memory for single-GPU inference. ZeroGPU currently provides a 48 GB GPU for the standard `large` allocation, but free accounts have a limited daily GPU quota (currently 5 minutes). A full 5-second, 50-step generation can take longer than that; this app starts with a deliberately short preview configuration and may still hit the quota or runtime limit. Results are not guaranteed until the first live test.

## Deploy to Hugging Face ZeroGPU

1. Sign in to [Hugging Face](https://huggingface.co/).
2. Create a **new Space** named `ai-video-studio`, choose **Gradio**, and make it public.
3. In the Space settings, select **ZeroGPU** hardware. Free personal accounts must be eligible to host ZeroGPU Spaces (the account must be in good standing and over 30 days old).
4. In the GitHub repository settings, add an Actions variable named `HF_SPACE_ID` with the exact value `YOUR_HF_USERNAME/ai-video-studio`.
5. Create a Hugging Face write token scoped to that Space, then add it in GitHub as an Actions secret named `HF_TOKEN`. Never put the token in a file or chat.
6. In GitHub, open **Actions → Sync to Hugging Face Space → Run workflow**. The workflow mirrors the source files to the Space; Hugging Face then builds the Gradio app.

The sync workflow excludes `.github/` from the Space upload. The main README carries the Hugging Face Space metadata.

## Use the app

Enter a detailed prompt in French or English, choose a short preview length and inference-step count, then click **Générer la vidéo**. The first start may take a long time because the model weights must be downloaded and loaded. Do not repeatedly launch the same job while it is still running.

## Official references

- [Wan 2.2 source code](https://github.com/Wan-Video/Wan2.2)
- [Wan 2.2 TI2V-5B Diffusers model](https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B-Diffusers)
- [Hugging Face ZeroGPU documentation](https://huggingface.co/docs/hub/spaces-zerogpu)
- [Sync a GitHub repository to Hugging Face](https://huggingface.co/docs/hub/spaces-github-actions)

## License

The app glue code in this repository is MIT-licensed. The model weights are distributed separately by Wan-AI under the license stated on the model card (Apache-2.0 at the time this README was prepared).