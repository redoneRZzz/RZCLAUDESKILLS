---
name: rzsocialposte
description: Promote one be4tradingforex.com article on ALL socials in one run: Facebook article post + Instagram image post, then a new Reel published as a Facebook Reel, Instagram Reel, YouTube Short and TikTok video. Use when the user says "rzsocialposte", "publish on Facebook Instagram YouTube and TikTok", "post the article and the reel everywhere", or invokes /rzsocialposte with an article topic or URL.
---

# RZSOCIALPOSTE : un article sur Facebook, Instagram, YouTube et TikTok

Réponds à l'utilisateur en **français**. Tout le contenu publié (posts, légendes, vidéo, titres) est en **anglais**.
Ce skill enchaîne les skills existants ; leurs fichiers contiennent les détails de clic. **Lis chacun au moment de son étape** :
- `<SKILLS_DIR>\rzfacebook-post\SKILL.md` (post article FB + image IG)
- `<SKILLS_DIR>\rzfacebook-reel\SKILL.md` (rendu du Reel, Reel FB, Reel IG, musique)
- `<SKILLS_DIR>\rzyoutube-short\SKILL.md` (Short YouTube)
- TikTok : la méthode est ci-dessous (étape 7) et dans `memory/tiktok-account.md`.

## Navigateur
- Utiliser le profil Chrome où Facebook, Instagram, YouTube Studio et TikTok sont déjà connectés (`list_connected_browsers`, deviceId `<BROWSER_DEVICE_ID>`).
- S'il n'est pas dans la liste : `switch_browser` et demander au propriétaire de cliquer « Connect » dans l'extension Claude. Ne jamais saisir de mot de passe.
- Si un onglet renvoie « Cannot access a chrome-extension:// URL », en ouvrir un neuf.
- Instagram : garder l'onglet Instagram **au premier plan** pendant « Sharing », sinon l'envoi peut rester bloqué.
- Instagram : si l'URL devient `/accounts/suspended/` (« Confirm you're human to use your profile ») : **STOP Instagram**, ne jamais cliquer Continue ni faire le contrôle (anti-bot = propriétaire seulement). Finir FB/YouTube/TikTok, puis le dire au propriétaire. Rester vers 2 posts Instagram par jour (image + Reel).

## Étapes
0. **Choisir l'article** : celui donné par l'utilisateur, sinon le suivant de la file de promotion (CLAUDE.md, bloc le plus récent, et `memory/session-2026-11-28-social.md`). Lire le texte : fichier `posts_*/<slug>.html` local s'il existe (Python avec `PYTHONIOENCODING=utf-8`), sinon `get_page_text`. **Seulement les chiffres de l'article.**
1. **Brouillons, une seule validation** : écrire et montrer ensemble
   - le post Facebook (`posts_*/fb_<slug>.txt`, format rzfacebook-post étape 3) ;
   - la légende Instagram de l'image (`ig_<slug>.txt`, max ~1 000 caractères, "link in bio → search ...") ;
   - le Reel : scènes + aperçu (étape 2 ci-dessous) ;
   - la légende Reel FB + premier commentaire, le titre/description du Short, la légende TikTok.
   Attendre l'OK du propriétaire, sauf s'il a dit "sans validation" / "publie directement". Un message comme « use it » / « go » après le brouillon vaut OK.
2. **Rendre le Reel** (rzfacebook-reel étapes 2-4) dans `<PROJECT_DIR>\reel_<slug>_<date>\` :
   - fond ORIGINAL tiré de vraies données (`make_reel_<slug>_bg.py`, palette de la marque ; les données EUR/USD 1 min sont dans `s3_nfp_study_2026-11/raw_m1`, jours à 17 h ET = `resample("24h", offset="17h")`) ;
   - `make_reel.py` → `<VIDEOS_DIR>\reel_<slug>.mp4`, vérifier `reel_<slug>_contact.png` ;
   - musique originale `make_music.py` (changer de variante 0/1/2 à chaque fois) + mix ffmpeg → `ig_reel_<slug>.mp4`. **Ce fichier avec musique sert pour Instagram, YouTube et TikTok** ; Facebook prend `reel_<slug>.mp4` et on y ajoute une musique de la bibliothèque Facebook.
3. **Facebook, post article** : rzfacebook-post étapes 2b (débogueur de partage : Re-collecter, code 200 + og:image) puis 5-6 (basculer sur la Page, coller via `Set-Clipboard` + `ctrl+v`, Public, publier maintenant, boost désactivé, vérifier image + titre).
4. **Facebook, Reel** : rzfacebook-reel étapes 6-8 (musique choisie par Claude, instrumentale, **story ACTIVÉE**, premier commentaire avec le lien, vérification de la story).
5. **Instagram** : image de l'article (rzfacebook-post étape 7, recadrage Original) ET Reel (rzfacebook-reel étape 8c), le même jour. Rester vers 2 posts par jour.
6. **YouTube Short** : skill rzyoutube-short avec `ig_reel_<slug>.mp4` (titre ≤ 100 caractères finissant par `#shorts`, pas pour enfants, Public, vérifier "Publique" dans l'onglet Shorts).
7. **TikTok @forextrading309** :
   - Légende dans `instagram_2026-11-26/captions_tiktok.md` (section `## <slug> (<date>)`), copiée aussi dans `reel_<slug>_<date>/tiktok_caption.txt` avec l'outil Write (pas de heredoc dans une commande qui attend stdin) : accroche, chiffres, `📖 Full guide: search "<sujet>" on Be4TradingForex.com`, avertissement, hashtags dont `#forex #fyp #learnforex`.
   - `https://www.tiktok.com/tiktokstudio/upload` → `find` le file-input caché → `file_upload` de `ig_reel_<slug>.mp4`.
   - Description : `Set-Clipboard` + vérifier `Get-Clipboard` juste avant, cliquer la zone, `ctrl+a`, `ctrl+v`, vérifier le compteur.
   - Couverture : "Edit cover", glisser la bande (y≈525) vers une image avec texte, puis cliquer "Save" en JS (`[...document.querySelectorAll('button')].filter(x=>/^Save$/.test(x.innerText.trim())).pop().click()`).
   - Vérifier "Who can see" = Everyone, "Post now", puis Post. Juste après : "Only me / Content under review" est normal, ça passe en Everyone en quelques minutes.
8. **Enregistrer** :
   - ligne dans le journal de session (`SESSION_2026-11-21.md`, en bas) avec les liens (post FB, Reel FB, Short, TikTok, IG) ;
   - mémoire : `youtube-channel.md` (id du Short), `tiktok-account.md` (nombre de vidéos), `session-2026-11-28-social.md` ou le fichier social le plus récent (ce qui reste à promouvoir) ;
   - ajouter le Reel à "Déjà publié" dans rzfacebook-reel et le Short à la liste de rzyoutube-short.
9. **Résumé à l'utilisateur** : un tableau réseau → statut → lien, et ce qui a échoué ou manque.

## Règles qui ne changent pas
- Jamais de promesse de gains ; toujours "Educational content only, not financial advice."
- Jamais de boost ni de dépense.
- Coller les longs textes via le presse-papiers (l'action `type` fige les éditeurs Facebook) ; re-régler et vérifier le presse-papiers juste avant chaque collage.
- Un réseau qui échoue n'arrête pas les autres : finir le reste et dire clairement ce qui manque.
