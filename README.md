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

### 1. Créer un Space Hugging Face

1. Connecte-toi à [Hugging Face](https://huggingface.co/).
2. Ouvre [Créer un Space](https://huggingface.co/new-space).
3. Nom : `ai-video-studio`.
4. SDK : **Gradio**.
5. Visibilité : **Public**.
6. Clique sur **Create Space**.
7. Dans **Settings → Hardware**, sélectionne **ZeroGPU** si cette option est disponible sur ton compte.

Si ZeroGPU n'est pas proposé à ton compte, ne sélectionne pas un matériel payant. Arrête-toi là et demande-moi conseil.

### 2. Ajouter la connexion sécurisée dans GitHub

Dans le dépôt GitHub, ouvre **Settings → Secrets and variables → Actions**.

Crée deux éléments :

- Dans **Variables**, ajoute `HF_SPACE_ID` avec cette valeur : `TON_NOM_HUGGING_FACE/ai-video-studio`.
- Dans **Secrets**, ajoute `HF_TOKEN` avec un jeton Hugging Face ayant uniquement le droit d'écriture sur ce Space.

Pour créer le jeton, ouvre [Hugging Face Access Tokens](https://huggingface.co/settings/tokens). Utilise un jeton limité au Space concerné lorsque l'option est disponible.

**Ne partage jamais le jeton dans le chat et ne le mets jamais dans un fichier du dépôt.** Colle-le uniquement dans le champ GitHub Secret.

### 3. Envoyer le code vers le Space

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
