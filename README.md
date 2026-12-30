---
title: AI Video Studio — Wan 2.2
emoji: 🎬
colorFrom: purple
colorTo: blue
sdk: gradio
sdk_version: 6.15.1
python_version: "3.12"
app_file: app.py
short_description: Générateur vidéo texte-vers-vidéo avec Wan 2.2
startup_duration_timeout: 30m
models:
  - Wan-AI/Wan2.2-TI2V-5B-Diffusers
---

# AI Video Studio — Wan 2.2

Un petit studio en français pour tester la génération de vidéos à partir d'un texte avec le modèle open source **Wan 2.2 TI2V-5B**.

## Générer une vraie vidéo IA gratuitement (notebook Colab)

Le dépôt contient maintenant `wan21_t2v_colab.ipynb`, un notebook qui lance le modèle open source **Wan 2.1 T2V 1.3B** pour créer une vidéo à partir d'un prompt. Le modèle génère le mouvement vidéo ; ce n'est pas un diaporama d'images.

**[Ouvrir directement le notebook dans Google Colab](https://colab.research.google.com/github/cheikhahmadouba57-afk/AI-VIDEO-STUDIO/blob/main/wan21_t2v_colab.ipynb)**

- Premier essai : clip vertical court, environ 3,3 secondes, 480p, 15 images/s.
- Le prompt de démonstration décrit la fille qui découvre un chat dans la neige ; il peut être remplacé dans le notebook.
- Le modèle est public et ses poids sont téléchargés depuis Hugging Face sans jeton.
- Le notebook utilise le GPU de Colab, **pas le GPU de GitHub ni celui de ton ordinateur**.

**Gratuité :** le niveau gratuit de Colab peut attribuer un GPU, mais sa disponibilité et ses limites varient. Aucun GPU n'est garanti. Choisis uniquement le runtime gratuit ; si Colab indique qu'aucun GPU gratuit n'est disponible ou propose de payer, arrête-toi et ne souscris à rien. La génération n'a pas encore été exécutée dans une session Colab à ton nom.

## Ce que contient le dépôt

- `app.py` : interface Gradio et pipeline de génération Wan 2.2.
- `requirements.txt` : bibliothèques nécessaires.
- `.github/workflows/check.yml` : vérification automatique de la syntaxe Python.
- `.github/workflows/sync-to-hf.yml` : synchronisation manuelle vers ton Space Hugging Face.

## Important : GitHub ne fournit pas le GPU nécessaire

GitHub héberge le code et peut vérifier que le programme est syntaxiquement correct. Les runners GitHub Actions standards ne disposent pas du GPU adapté à ce modèle.

La génération doit être exécutée dans un **Space Hugging Face configuré avec ZeroGPU**. Ton ordinateur (4 Go de RAM, sans carte graphique dédiée) ne télécharge ni ne fait tourner le modèle.

## Limites gratuites à connaître

- Le modèle Wan 2.2 TI2V-5B prend en charge la génération texte-vers-vidéo et image-vers-vidéo, jusqu'à 720p à 24 images/s.
- La documentation du modèle indique un besoin d'au moins 24 Go de mémoire GPU pour l'inférence sur une seule carte.
- Le quota ZeroGPU d'un compte gratuit est actuellement de **5 minutes de GPU par jour**.
- L'application commence donc avec un aperçu très court (17 images, environ 0,7 seconde) et une résolution réduite. Les vidéos plus longues ou en 720p peuvent dépasser le quota ou le temps maximal d'une tâche.
- Le premier démarrage doit télécharger plusieurs gigaoctets de poids du modèle. Le premier essai peut donc être lent.
- Un rendu réussi n'est pas garanti tant que le Space n'a pas été lancé et testé en conditions réelles.

Le quota quotidien est réinitialisé 24 heures après la première utilisation GPU. Consulte la documentation Hugging Face pour les limites actuelles.

## Mise en service : à faire une seule fois

### 1. Space Hugging Face déjà créé

Tu m'as transmis la commande `git clone https://huggingface.co/spaces/cheikh1960/cheikh221`. Le dépôt cible de la synchronisation est donc fixé à **`cheikh1960/cheikh221`**. Il n'est pas nécessaire de créer un deuxième Space.

Ouvre [ton Space Hugging Face](https://huggingface.co/spaces/cheikh1960/cheikh221) et vérifie dans **Settings → Hardware** si **ZeroGPU** est disponible. Si un matériel payant est affiché, ne le sélectionne pas. Le code de ce projet est prévu pour un Space Gradio avec ZeroGPU.

### 2. Ajouter la connexion sécurisée dans GitHub

Dans le dépôt GitHub, ouvre **Settings → Secrets and variables → Actions**.

Crée uniquement un **Secret** nommé `HF_TOKEN`, avec un jeton Hugging Face ayant le droit d'écriture sur le Space `cheikh1960/cheikh221`. Le nom du Space est déjà configuré dans le workflow GitHub ; aucune variable `HF_SPACE_ID` n'est nécessaire.

Pour créer le jeton, ouvre [Hugging Face Access Tokens](https://huggingface.co/settings/tokens). Utilise un jeton limité au Space concerné lorsque l'option est disponible.

**Ne partage jamais le jeton dans le chat et ne le mets jamais dans un fichier du dépôt.** Colle-le uniquement dans le champ GitHub Secret.

### 3. Envoyer le code vers ton Space

1. Ouvre l'onglet **Actions** du dépôt GitHub.
2. Choisis **Sync to Hugging Face Space**.
3. Clique sur **Run workflow**.
4. Attends que le transfert et la construction du Space soient terminés.

### 4. Créer une première vidéo

Ouvre la page du Space Hugging Face. Pour le premier essai, conserve les paramètres les plus légers : durée « Très court », résolution « Aperçu vertical » et 8 étapes. Écris une description de la scène, puis clique une seule fois sur **Générer la vidéo**.

Si une erreur apparaît, consulte d'abord les journaux du Space et le quota GPU avant de relancer.

## Sources officielles

- [Modèle Wan 2.2 TI2V-5B sur Hugging Face](https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B-Diffusers)
- [Code source officiel Wan 2.2](https://github.com/Wan-Video/Wan2.2)
- [Documentation ZeroGPU](https://huggingface.co/docs/hub/spaces-zerogpu)
- [Synchroniser GitHub avec un Space](https://huggingface.co/docs/hub/spaces-github-actions)

## Licences

Le code d'intégration de ce dépôt est sous licence MIT. Les poids du modèle Wan 2.2 TI2V-5B sont distribués séparément sous la licence indiquée sur sa fiche (Apache-2.0 au moment de la rédaction).
