---
name: rzyoutube-short
description: Upload a rendered Be4TradingForex Reel (MP4 in <VIDEOS_DIR>\) to the YouTube channel @forextrading2713 as a public Short, with an English title, a description that links the matching be4tradingforex.com article, and "not made for kids". Use when the user says "send the reel to YouTube", "post it as a Short", "youtube short", "upload to the channel", or invokes /rzyoutube-short with a Reel file or topic. Run it after every new Facebook Reel.
---

# Upload a Reel as a YouTube Short

The Short text is in English. Talk to the user in the language they use.

## Fixed facts
- Channel: "Forex Trading", https://www.youtube.com/@forextrading2713, channel id `<YOUTUBE_CHANNEL_ID>`.
- The user is already signed in to YouTube Studio in Chrome (Claude in Chrome). Never type a password.
- Videos: `<VIDEOS_DIR>\reel_<slug>.mp4` (made by the `rzfacebook-reel` skill, 1080x1920, under 60 s, so YouTube treats it as a Short).
- Owner rule (2026-11-08): every new Facebook Reel is also posted as a Short. Asking to "send the reel to YouTube" is the OK for that upload; otherwise ask once before uploading.
- Do not reuse a file that is already a Short: check the list in `memory/youtube-channel.md` and the channel's Shorts tab first.

## Steps
1. **Pick the file and the article.** Usually the latest Reel MP4. Take the numbers and the link from the Reel's caption or article (never invent numbers).
2. **Write the title and description** (English):
   - Title, 100 characters or fewer, ending with `#shorts`, e.g. `Do Chart Patterns Really Work? We Tested 15+ on EUR/USD #shorts`.
   - Description: a 1-2 sentence hook, 3 bullet facts from the article, `Full results/guide: <article URL>`, the line `Educational content only, not financial advice.`, then 4-5 hashtags including `#Forex` and `#Shorts`.
3. **Open the upload dialog:** load the Chrome tools in one ToolSearch call, then navigate to
   `https://studio.youtube.com/channel/<YOUTUBE_CHANNEL_ID>/videos/upload?d=ud`
   and wait about 10-15 s. The dialog can take a few seconds after the page loads.
4. **Upload:** `find` "hidden file-input in upload dialog" (usually `ref_205`), then `file_upload` with the MP4 path. Wait about 6 s.
5. **Fill everything with ONE `javascript_exec`** (fast and reliable; clicking refs + ctrl+v once pasted the description into the title because the refs went stale):
   ```js
   const T="<title> #shorts";
   const D=`<description>`;
   function setBox(el, txt){ el.focus(); document.execCommand('selectAll',false,null); document.execCommand('insertText',false,txt); el.dispatchEvent(new Event('input',{bubbles:true})); }
   const boxes=[...document.querySelectorAll('ytcp-uploads-dialog #textbox')];   // [0]=title, [1]=description
   setBox(boxes[0],T); setBox(boxes[1],D);
   document.querySelector('tp-yt-paper-radio-button[name="VIDEO_MADE_FOR_KIDS_NOT_MFK"]').click();
   await new Promise(r=>setTimeout(r,800));
   const res={t:boxes.map(b=>b.innerText.slice(0,60)+' |'+b.innerText.length), kids:document.querySelector('tp-yt-paper-radio-button[name="VIDEO_MADE_FOR_KIDS_NOT_MFK"]').getAttribute('aria-checked')};
   const nx=()=>document.querySelector('ytcp-uploads-dialog #next-button');
   for(let i=0;i<3;i++){ nx().click(); await new Promise(r=>setTimeout(r,1500)); }
   document.querySelector('ytcp-uploads-dialog tp-yt-paper-radio-button[name="PUBLIC"]').click();
   await new Promise(r=>setTimeout(r,800));
   res.pub=document.querySelector('ytcp-uploads-dialog tp-yt-paper-radio-button[name="PUBLIC"]').getAttribute('aria-checked');
   res
   ```
   Check the result: title and description start with the right text, `kids: "true"` (= "not made for kids" selected), `pub: "true"`. Read the kids radio before clicking Next: after the steps change it no longer exists, so reading it later throws a null error.
6. **Publish** with a second `javascript_exec`:
   ```js
   await new Promise(r=>setTimeout(r,8000));
   document.querySelector('ytcp-uploads-dialog #done-button').click();
   await new Promise(r=>setTimeout(r,7000));
   [...new Set([...document.querySelectorAll('a[href*="youtube.com/shorts/"]')].map(a=>a.href.split('?')[0]))]
   ```
   It returns the Short URL. Publishing while the copyright check still runs is fine; YouTube keeps checking.
7. **Verify** on `https://studio.youtube.com/channel/<YOUTUBE_CHANNEL_ID>/videos/short`:
   `[...document.querySelectorAll('ytcp-video-row')].slice(0,3).map(r=>r.querySelector('#video-title')?.innerText+' | '+r.querySelector('.tablecell-visibility')?.innerText)`
   The new Short must be first and "Publique". Close the tab.
8. **Record** the Short id in `<MEMORY_DIR>\youtube-channel.md` (Shorts list) and add a line to the session log `SESSION_<date>.md`. Give the user the link `https://youtube.com/shorts/<id>`.

## Troubleshooting
- `find` returns only "Opération en cours": the dialog has not loaded yet; wait 3-5 s and `find` again.
- If the dialog does not open, click "Créer" (top right), then the file input appears.
- A `find` on the YouTube Studio page can be slow; the `javascript_exec` steps do not need refs.
- If a ref click lands in the wrong box, fix it with the `setBox` function (it selects all and replaces).

## Already uploaded (Shorts)
(empty: add one line per Short: date, topic, link, file)
