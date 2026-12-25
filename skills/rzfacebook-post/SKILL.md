---
name: rzfacebook-post
description: Publish a Facebook post on the Be4TradingForex page (Forex Trading) promoting an article from be4tradingforex.com, then the same post (article image + short caption) on Instagram @b4tradingforex. Use when the user says "publier un post", "post facebook", "partager l'article X", or invokes /rzfacebook-post with an article topic or URL.
---

# Publier un post Facebook pour un article Be4TradingForex

Réponds à l'utilisateur en **français**. Le post lui-même est rédigé en **anglais**.

## Infos fixes
- Page Facebook : https://web.facebook.com/Be4TradingForex (nom affiché : "Forex Trading")
- Site : https://www.be4tradingforex.com/
- Navigateur : Claude in Chrome (l'utilisateur est déjà connecté à Facebook et admin de la page). Ne jamais saisir de mot de passe.
- Paramètres : audience Public, publier maintenant, **story activée si Facebook le permet** (autorisé par l'utilisateur le 2026-11-10 ; la ligne est souvent grisée pour les posts avec lien, dans ce cas laisser tel quel), **boost désactivé** (aucune dépense).

## Étapes
1. **Trouver l'article** : si l'utilisateur donne une URL, l'utiliser. S'il donne un sujet (ex. "RSI", "MACD", "leverage"), ouvrir la page d'accueil du site dans un nouvel onglet Chrome, trouver le lien correspondant avec `find`. Sans précision (ou si l'utilisateur demande de tenir compte des posts déjà publiés), relever d'abord les posts récents de la page (textes via `div[data-ad-preview="message"]`, le fil est virtualisé : remonter en haut puis descendre par paliers), puis choisir un article des "Latest Guides" / "Most Useful Guides" pas encore promu, de préférence dans la continuité des derniers posts.
2. **Lire l'article** avec `get_page_text`, puis fermer l'onglet.
2b. **Préparer l'aperçu Facebook (obligatoire avant de publier)** : ouvrir `https://developers.facebook.com/tools/debug/?q=<URL encodée>`, cliquer "Re-collecter" (pour une URL jamais collectée, le bouton s'appelle "Obtenir de nouvelles informations"), attendre ~5 s, **recharger la page**, puis vérifier "Code de réponse 200" et la présence de `og:image`. Sans cette étape, une URL jamais collectée part **sans image ni titre** (seulement "www.be4tradingforex.com"). Si le code est 418 / "Connexion au serveur impossible", c'est l'hébergeur qui bloque les robots de Meta : prévenir l'utilisateur (il doit contacter le support de l'hébergeur) et ne pas publier.
3. **Rédiger le post** en anglais, même format que les posts précédents :
   - Accroche avec un emoji
   - 1-2 phrases de contexte
   - 3-4 points clés concrets tirés de l'article (chiffres, règles, exemples)
   - Liste "✅" de ce qu'on trouve dans le guide complet
   - `👉 Read the full guide: <URL>`
   - Question pour les commentaires `👇`
   - `⚠️ Educational content only, not financial advice. Forex and CFDs carry a high risk of losing money. Always practise on a demo account first.`
   - 6-8 hashtags dont `#Forex` et `#Be4TradingForex`
   - Jamais de promesse de gains.
4. **Montrer le brouillon** à l'utilisateur et attendre son "OK" (ou ses modifications). Si l'utilisateur a déjà dit "publie directement sans validation" dans sa demande, passer à l'étape 5.
5. **Publier** :
   - Naviguer vers la page Facebook. Si un bandeau "Basculez sur la Page… / Basculer" apparaît, cliquer "Basculer" pour agir en tant que la Page. Puis cliquer le champ "Que voulez-vous dire ?" (si `find` ne le trouve pas, prendre une capture et cliquer par coordonnées).
   - Cliquer dans la zone de texte et **coller** le post : l'enregistrer dans un fichier .txt, puis PowerShell `Get-Content -Raw -Encoding UTF8 <fichier> | Set-Clipboard`, puis la touche `ctrl+v`. **Ne pas utiliser l'action `type` pour un texte long** : le 2026-11-19, elle a figé l'éditeur Facebook deux fois, alors que le collage a marché tout de suite et a quand même généré l'aperçu du lien.
   - Cliquer "Suivant", vérifier Public / Publier maintenant / boost désactivé.
   - Cliquer "Publier" (faire défiler la fenêtre jusqu'au bouton, le cliquer par coordonnées ou par une ref fraîche), puis **prendre une capture avant de quitter la page**.
   - Si une fenêtre « Vous organisez un évènement ? » apparaît : cliquer **« Publier la publication d'origine »**, jamais « Continuer ». Sans ce clic, le post n'est PAS publié, et naviguer ailleurs le perd (vu le 2026-11-10). Ne jamais recliquer « Publier » à l'aveugle : vérifier d'abord Bibliothèque de contenu → Publiée(s) / Brouillons / Programmé(e)s.
6. **Vérifier** que le post apparaît en tête des Publications ("À l'instant") avec l'aperçu de l'article (**image + titre**), puis confirmer à l'utilisateur.
7. **Instagram (règle du propriétaire du 2026-11-26)** : publier aussi le post sur Instagram **@b4tradingforex** (Chrome, déjà connecté ; ne jamais saisir de mot de passe). Pas de limite de publications Instagram par jour (règle supprimée par le propriétaire le 2026-11-29).
   - **Image** : l'illustration personnalisée de l'article (image mise en avant, 1200x630, dans `<PROJECT_DIR>\growth_state\media\<slug>.png` ; sinon la télécharger depuis l'`og:image` de l'article). Ne jamais utiliser une image d'une autre source.
   - **Légende** : le texte Facebook en version courte (max ~1 000 caractères) : accroche, 2-3 chiffres clés de l'article, `📖 Full guide: link in bio → search "<sujet>".` (les liens ne sont pas cliquables sur Instagram, retirer la ligne 👉 avec l'URL), la question 👇, `⚠️ Educational content only, not financial advice.`, 5-7 hashtags en minuscules dont `#forex`.
   - **Publier** : cliquer "Create" (barre de gauche), `find` les `file-input` cachés et faire `file_upload` de l'image sur le plus récent. Étape Crop : icône de cadrage en bas à gauche → **Original** (pour ne pas couper l'image paysage ; ou 1:1 si le texte de l'image reste entier), puis Next, puis Next (pas de filtre). Légende : `Set-Clipboard` + vérification `Get-Clipboard` juste avant, cliquer la zone, `ctrl+v`, cliquer hors de la liste de hashtags. Cliquer **Share**, attendre "Your post has been shared."
   - Vérifier sur https://www.instagram.com/b4tradingforex/ que le post est en tête de la grille, puis le dire à l'utilisateur.
   - Pour un Reel, utiliser l'étape 8c du skill `rzfacebook-reel` (musique originale obligatoire).

## Réparer un aperçu sans image (ou avec le logo de l'hébergeur)
Ne **jamais** supprimer puis republier : on perdrait les réactions.
1. Re-collecter l'URL dans le débogueur (étape 2b) et confirmer le code 200 avec la bonne image.
2. Sur la page Facebook, menu "…" du post → **"Actualiser la pièce jointe à partager"** → vérifier l'image dans la fenêtre → **"Enregistrer"**.
3. Recharger la page et vérifier que l'image et le titre s'affichent.
