# 🎬 AI VIDEO STUDIO

Ce dépôt contient le scénario et le code nécessaires pour générer une **vraie courte vidéo IA** à partir d'un texte avec le modèle open source Wan 2.1 T2V 1.3B.

## Fichiers principaux

- `story_chat_neige.py` : prompt et paramètres du film « La fille qui sauve un chat dans la neige ».
- `wan21_t2v_colab.ipynb` : notebook qui télécharge le modèle Wan 2.1, lit le scénario depuis ce dépôt, génère les images animées par le modèle vidéo et exporte un MP4.
- `.github/workflows/check.yml` : vérifie la syntaxe du scénario et la validité du notebook.

## Lancer une génération vidéo IA

**[Ouvrir le notebook dans Google Colab](https://colab.research.google.com/github/cheikhahmadouba57-afk/AI-VIDEO-STUDIO/blob/main/wan21_t2v_colab.ipynb)**

1. Dans Colab, sélectionne **Exécution → Modifier le type d'exécution → GPU**.
2. Reste sur l'offre gratuite. Si aucun GPU gratuit n'est disponible, arrête-toi et réessaie à un autre moment. Ne souscris à aucun abonnement.
3. Exécute les cellules dans l'ordre.
4. Le notebook télécharge le modèle public Wan 2.1 T2V 1.3B, lit `story_chat_neige.py`, puis génère `fille_sauve_chat_wan21.mp4`.

Le premier rendu est volontairement court (environ 3,3 secondes), en format vertical 480p à 15 images/s, pour tenter un premier essai avec un GPU gratuit limité.

## Important : ce que GitHub fait et ne fait pas

GitHub héberge le code et exécute les vérifications automatiques. Les runners standards gratuits de dépôts publics disposent de CPU/RAM, mais pas du GPU adapté pour faire tourner Wan. Le workflow GitHub ne prétend donc pas avoir généré la vidéo.

La génération native doit s'exécuter dans un environnement GPU. Le notebook utilise Colab uniquement si le GPU gratuit est disponible. Colab confirme que ses ressources gratuites, dont les GPU, ne sont ni garanties ni illimitées. Si l'interface propose un achat ou un forfait, n'achète rien.

## Modèle et exigences

- Modèle : [Wan-AI/Wan2.1-T2V-1.3B-Diffusers](https://huggingface.co/Wan-AI/Wan2.1-T2V-1.3B-Diffusers)
- Code officiel : [Wan-Video/Wan2.1](https://github.com/Wan-Video/Wan2.1)
- Le modèle 1.3B requiert environ 8,19 Go de VRAM selon sa fiche officielle. Un GPU gratuit compatible n'est pas garanti.
- Le modèle génère la vidéo à partir du texte : ce n'est pas une animation de diaporama.

## Coût

Le code du projet et les poids publics du modèle sont accessibles sans frais. En revanche, le calcul vidéo nécessite un GPU : l'accès gratuit dépend du fournisseur et de sa disponibilité. Ce dépôt ne promet pas de rendu vidéo illimité ou garanti à 0 FCFA.
