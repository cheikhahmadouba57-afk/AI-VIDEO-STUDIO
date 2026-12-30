"""
Scénario vidéo IA : La fille qui sauve un chat dans la neige.
Ce fichier contient le prompt envoyé au modèle Wan 2.1 T2V.
Il ne dessine pas des images : le modèle vidéo génère les images animées.
"""

MODEL_ID = "Wan-AI/Wan2.1-T2V-1.3B-Diffusers"

PROMPT = (
    "A beautifully directed cinematic 3D animated feature-film scene, "
    "one continuous shot, vertical portrait framing. A young girl around "
    "12 years old, wearing the same bright red winter coat, knitted mustard "
    "yellow scarf, dark mittens and brown winter boots, walks slowly along "
    "a snowy city street at blue hour. Delicate snowflakes drift through "
    "the frame. Warm golden street lamps glow behind her, with softly blurred "
    "buildings and a snow-covered wooden bench. She hears a faint meow, "
    "turns her head, notices a tiny fluffy white kitten sitting alone beside "
    "the bench, stops in surprise, then gently kneels and reaches one gloved "
    "hand toward it. The kitten looks up and cautiously moves closer. "
    "Natural fluid body movement, expressive but believable facial animation, "
    "detailed knitted fabric and soft kitten fur, realistic falling snow, "
    "subtle cinematic camera dolly-in, shallow depth of field, polished "
    "high-quality animated movie lighting, emotional and heartwarming mood. "
    "Keep the girl, clothes, kitten and winter setting visually consistent. "
    "No cuts, no text, no captions, no logos."
)

NEGATIVE_PROMPT = (
    "still image, slideshow, frozen movement, jerky motion, flicker, "
    "low resolution, blurry, distorted face, malformed hands, extra fingers, "
    "duplicate people, duplicate kitten, inconsistent clothing, changing "
    "character, warped anatomy, text, subtitles, watermark, logo"
)

# Wan 2.1 T2V 1.3B : aperçu vertical court pour premier test sur GPU disponible.
HEIGHT = 832
WIDTH = 480
NUM_FRAMES = 49       # 4n+1 frames
FPS = 15
STEPS = 20
SEED = 2026
