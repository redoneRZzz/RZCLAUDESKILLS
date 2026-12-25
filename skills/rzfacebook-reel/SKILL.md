---
name: rzfacebook-reel
description: Create an animated educational Reel video (1080x1920 MP4) from a be4tradingforex.com article and publish it on the Be4TradingForex Facebook page (Forex Trading) with the article link as first comment, then on Instagram @b4tradingforex (with original music) and as a YouTube Short. Use when the user says "publier un reel", "créer un reel", "reel sur X", or invokes /rzfacebook-reel with a topic or idea.
---

# Créer et publier un Reel Be4TradingForex

Réponds à l'utilisateur en **français**. Le contenu du Reel (vidéo, légende, commentaire) est en **anglais**.
Skill voisin pour les posts classiques : `rzfacebook-post`.

## Infos fixes
- Page : https://web.facebook.com/Be4TradingForex (nom affiché "Forex Trading"). Site : https://www.be4tradingforex.com/
- Navigateur : Claude in Chrome. L'utilisateur est déjà connecté. Ne jamais saisir de mot de passe.
- Paramètres : audience Public, **pas de boost**, pas de mention IA (vidéo graphique, pas réaliste), **story ACTIVÉE** (autorisé par l'utilisateur le 2026-11-10 : dans Paramètres, ligne "Partager dans la story" → activer Forex Trading → ←). Si oublié : sur la page du Reel, bouton Partager ↪ → "Votre story" (publie directement).
- Dossier de sortie des vidéos : `<VIDEOS_DIR>\`
- Script de rendu : `make_reel.py` dans ce dossier de skill. Exemple de scènes : `example_how_many_lots.json` (lis-le pour le format et les positions qui marchent).
- Dépendances : Python 3.13 + Pillow + `imageio-ffmpeg` (déjà installés ; si `import imageio_ffmpeg` échoue : `python -m pip install imageio-ffmpeg`). Ne pas lancer Python avec `-I` (les paquets sont dans le site-packages utilisateur).

## Étapes
1. **Choisir le sujet et l'article** : à partir de la demande (ex. "RSI: 3 mistakes", "Forex scam alert", "3-Candle Scalping"). Ouvrir l'article correspondant sur le site dans un nouvel onglet Chrome, le lire avec `get_page_text`, fermer l'onglet. Ne jamais inventer de chiffres : n'utiliser que ceux de l'article.
2. **Écrire les scènes** dans un JSON (scratchpad), 5-6 scènes, 25-35 s au total :
   - Scène 1 (≈4 s) : accroche forte en question ou chiffre choc.
   - Scènes 2-5 : une idée par écran, texte court (max ~22 caractères par ligne en taille 110-120 ; ~30 en taille 60-70).
   - Dernière scène : "link in comments" + flèche + `brand` + "Follow for more forex lessons" + disclaimer en petit (taille 32, y=1750).
   - Pas d'emoji dans la vidéo. Couleurs : `gold` pour l'accent, `red` pour l'erreur, `green` pour le bon résultat.
3. **Fond ORIGINAL (règle du propriétaire, 2026-11-14)** : ne plus utiliser le fond générique. Dessiner pour chaque Reel une image de fond propre au sujet (matplotlib, 1080 x ~2400 px, palette de la marque : graphique, niveaux, diagramme du concept), par ex. `reel_<slug>_bg.png` dans le dossier vidéos. Exemple : graphique EUR/USD avec ligne d'entrée et 4 stops pour le Reel stop-loss. `make_reel.py` la mélange à 30 % avec une dérive verticale lente et une bande sombre derrière le texte (zone y 400-1500) pour que les lignes ne traversent jamais les mots.
4. **Rendre la vidéo** :
   `python "<SKILLS_DIR>/rzfacebook-reel/make_reel.py" <scenes.json> "<VIDEOS_DIR>/reel_<slug>.mp4" "<VIDEOS_DIR>/reel_<slug>_bg.png"`
   Puis lire `reel_<slug>_contact.png` (Read) pour vérifier qu'aucun texte ne déborde ou ne se chevauche ; corriger le JSON et relancer si besoin.
4. **Rédiger la légende** (anglais) : 2 lignes d'accroche, l'idée clé, "Full guide in the first comment.", `⚠️ Educational content only, not financial advice.`, 5-6 hashtags dont `#Forex` et `#Be4TradingForex`. Préparer le premier commentaire : `👉 Full guide: <URL de l'article>`.
5. **Montrer à l'utilisateur** : envoyer l'aperçu (contact sheet) et la vidéo avec `SendUserFile`, plus la légende et le commentaire. Attendre son **OK** (sauf s'il a dit "sans validation"). Ne pas lui demander de musique : c'est Claude qui la choisit (étape 6).
6. **Publier** :
   - Naviguer vers `https://web.facebook.com/reels/create` (ne pas passer par le bouton "Reel" de la page : il ouvre un sélecteur de fichier natif).
   - `find` le champ `input type=file`, puis `file_upload` avec le chemin du MP4. Attendre ~6 s.
   - Cliquer dans la zone "Quoi de neuf, Forex Trading ?", taper la légende, appuyer sur Escape pour fermer la suggestion de hashtag.
   - **Musique : TOUJOURS la choisir soi-même, sans demander à l'utilisateur** (règle de l'utilisateur depuis le 2026-11-06 ; Facebook ne permet pas d'en ajouter après publication) :
     1. `find` "+ Ajouter de la musique" sous l'aperçu et cliquer ; la liste "Pour vous" s'ouvre.
     2. Choisir de préférence un titre **instrumental, sans paroles** (ex. "(Instrumental)" dans le titre), au ton calme ou sérieux, qui ne couvre pas le texte. Ne pas réutiliser la musique du dernier Reel (voir "Déjà publié"). Si rien ne convient, utiliser la recherche audio ("instrumental", "lofi", "corporate").
     3. Cliquer sur le titre (pas sur ▶), vérifier que la piste apparaît sous la timeline et couvre toute la durée, puis cliquer "Terminé".
     4. Noter le titre et l'artiste choisis dans "Déjà publié".
   - Cliquer "Suivant", vérifier Audience = Public, **activer "Partager dans la story"** (choisir "Partager ce/cette reel uniquement", pas "Toujours" qui change un réglage permanent), boost désactivé.
   - **STORY OBLIGATOIRE (règle du propriétaire, redite le 2026-11-17)** : avant de cliquer "Publier", prendre une capture et vérifier que la ligne "Partager dans la story" affiche bien **Forex Trading / activé** (pas "Désactivé"). Si elle reste grisée ou désactivée, publier quand même puis, juste après, sur la page du Reel : bouton Partager ↪ → "Votre story". Un Reel n'est jamais terminé sans sa story.
   - Cliquer "Publier".
7. **Premier commentaire** : aller sur `https://web.facebook.com/professional_dashboard/content/content_library`, cliquer le Reel en tête de liste, puis sur son horodatage pour ouvrir le Reel (`/reel/<id>`). Cliquer dans "Commenter en tant que Forex Trading", taper le commentaire, Entrée.
8. **Vérifier et confirmer** : capture d'écran du Reel avec le commentaire visible ; **vérifier que la story est en ligne** (photo de profil de la Page entourée d'un cercle bleu, ou Bibliothèque de contenu → onglet Stories) et la rattraper via Partager ↪ → "Votre story" si elle manque ; puis donner à l'utilisateur le lien `https://web.facebook.com/reel/<id>` et l'emplacement du MP4.
8b. **YouTube Short** : après la publication Facebook, publier le même MP4 en Short sur la chaîne avec le skill `rzyoutube-short` (règle du propriétaire du 2026-11-08).
8c. **Instagram Reel (règle du propriétaire du 2026-11-26)** : publier aussi le Reel sur Instagram **@b4tradingforex** (Chrome, déjà connecté ; ne jamais saisir de mot de passe).
   - **Musique** : Instagram sur ordinateur ne permet PAS d'ajouter de la musique, et le MP4 de `make_reel.py` n'a qu'une piste silencieuse. Choix du propriétaire : une **musique originale synthétisée** (pas de droits d'auteur), mixée dans le fichier :
     1. `python "<SKILLS_DIR>/rzfacebook-reel/make_music.py" <dossier>/music_<slug>.wav <durée_s> <variante 0|1|2>`. La durée vient de `ffmpeg -i` (ligne "Duration"). Changer de variante à chaque Reel (noter laquelle dans "Déjà publié").
     2. `ffmpeg -y -i reel_<slug>.mp4 -i music_<slug>.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -shortest -movflags +faststart ig_reel_<slug>.mp4` (ffmpeg = `imageio_ffmpeg.get_ffmpeg_exe()`). Le placer dans `<VIDEOS_DIR>\`.
   - **Légende Instagram** : la même que Facebook, mais remplacer "Full guide in the first comment." par `📖 Full guide: link in bio → search "<sujet>".` (les liens dans les légendes ne sont pas cliquables). 5-7 hashtags en minuscules dont `#forex`. Garder `⚠️ Educational content only, not financial advice.` Pas de premier commentaire.
   - **Publier** sur instagram.com :
     1. Cliquer "Create" (lien "New post Create" dans la barre de gauche), puis `find` les `file-input` cachés et faire `file_upload` sur le plus récent (le plus grand numéro de ref). Si la fenêtre "Video posts are now shared as reels" apparaît, cliquer OK.
     2. Étape Crop : cliquer l'icône de cadrage en bas à gauche (~533,438 en 1366 px de large), choisir **Original** (~560,235) pour garder le 9:16, puis Next (~817,101).
     3. Étape Edit : **couverture** = faire glisser le sélecteur de la bande "Cover photo" (de ~733,228 vers ~775-810) jusqu'à une image avec du texte (la 1re image est presque vide). Faire défiler et vérifier **"Sound on" activé**. Next (~987,101).
     4. Légende : `Set-Clipboard` puis vérifier avec `Get-Clipboard` **juste avant** de coller (règle du presse-papiers), cliquer la zone (~840,260), `ctrl+v`, cliquer ~840,155 pour fermer la liste de hashtags, vérifier le compteur (max 2 200).
     5. Cliquer **Share** (~985,101), attendre ~30 s jusqu'à "Your reel has been shared.", puis Done.
   - Vérifier sur https://www.instagram.com/b4tradingforex/ que le Reel est en tête de la grille. Ajouter "IG ✔ (variante n)" dans la ligne "Déjà publié".
   - Rythme : pas de limite par jour (règle supprimée par le propriétaire le 2026-11-29). Avant de reposter un ancien Reel, vérifier que ses chiffres sont encore exacts.


## Idées de Reels
(vide : noter les idées ici, retirer une idée une fois publiée)

## Déjà publié
(vide : une ligne par Reel : date, titre, article, musique, lien, variante de musique)

## Notes pratiques
- **Légende : la coller, ne pas la taper** (2026-11-19/20). L'action `type` sur un texte long a figé les éditeurs Facebook. Utiliser PowerShell `Set-Clipboard`, cliquer le champ, puis `ctrl+v`.
- Dans la liste musicale, ne pas réutiliser une ref de `find` après un défilement ou un rechargement : une ref périmée a lancé l'écoute d'un autre titre. Cliquer le titre par coordonnées sur une capture fraîche.
- **Vérifier le profil actif AVANT l'upload** (2026-11-07) : si l'avatar en haut à droite est le profil personnel (audience "Ami(e)s"), cliquer l'avatar → "Forex Trading" pour basculer. Bon éditeur = colonne gauche "Créer un reel / Modifier › Paramètres" avec "+ Ajouter de la musique" sous la timeline.
- Juste après la publication, le Reel peut mettre ~30 s à apparaître dans la bibliothèque de contenu ("en cours de traitement") : attendre puis recharger.
- L'id du Reel se trouve aussi via `find` "timestamp link to the reel (href contains /reel/)" sur la page insights du contenu.
- Sur la page du Reel, cliquer l'icône bulle (commentaires) à droite de la vidéo pour ouvrir le panneau "Commenter en tant que Forex Trading".
- Le disclaimer à y=1750 passe sous la légende superposée par Facebook. Pour qu'il reste lisible, le placer plus haut (y≈1450).
