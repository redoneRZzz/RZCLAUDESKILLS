---
name: rzmql5-codebase
description: Publish an original MT5/MT4 program (indicator, EA, script) to the MQL5.com Code Base under the owner's account (<MQL5_USERNAME>), from draft to "under proofreading" to Publish. Use when the user says "publish on MQL5", "post to Code Base", "mql5 codebase", "submit my indicator/EA to MQL5", or asks for the status of MQL5 submissions.
---

# Publish to the MQL5 Code Base (Be4TradingForex)

Owner account: **<MQL5_USERNAME>**. They are already logged in on mql5.com in Chrome (Claude in Chrome). **Never ask for or type the MQL5 password.** If the session is logged out, ask the owner to log in themselves.
Pack folder: `<PROJECT_DIR>\mql5_codebase_pack\` (README with texts, cleaned `.mq5` files, `img_bw/` images, `make_charts_bw.py`).
Already submitted: (empty: add one line per code: id, title, status)

## Rules (from the MQL5 guidelines and Terms of Use)
- **Original code only.** MetaQuotes stock files can never be published, and the owner's private EAs only with explicit consent for each robot. Never publish code that does not compile.
- **No promotion** (ToU §4.3): no links to be4tradingforex.com and no "visit my site" in the title or descriptions. Keeping `#property copyright "Be4TradingForex"` and `#property link` in the source is normal. Remove extra promotional URLs from comment headers (for example "Same formulas as the online calculator: URL").
- **Source code:** `.mq5`/`.mq4` source, not `.ex5`. Latin, meaningful English file names. Format with MetaEditor **Styler** (Ctrl+,) when possible. Comments in English.
- **Real author:** leave it empty if the idea and the code are ours. Fill it if the algorithm belongs to someone else (for example "Olivier Seban (SuperTrend concept)").
- **Text:** explain the idea, how to read the signals, **every input with its default** (check the defaults against the source), and for an EA the most suitable symbol and timeframe. Use short paragraphs and lists.
- **Images:**
  - PNG, **max 750 px wide** (750x394 recommended).
  - Charts must be **black-on-white**: black and white candles on a white background. Indicator lines can be coloured.
  - No site watermark.
  - At least one image must be **inserted inside the description**, not only attached.

## Image source (owner rule, choose without asking)
1. **A real MT5 screenshot first, taken by the OWNER.** **NEVER launch a local MT5 terminal yourself**: it can open a live account and start live EAs. Ask the owner for a capture: demo chart, black-on-white scheme, the program running, name/account number cropped. If they can't provide one, go on to option 2/3.
2. **Otherwise an existing image from be4tradingforex.com** that fits (media library / uploads).
3. **Otherwise create one:** `python <PROJECT_DIR>\mql5_codebase_pack\make_charts_bw.py` (real EUR/USD data, B/W candles), then resize to 750 px wide with PIL.

Always tell the owner which source was used.

## Steps in the browser (Claude in Chrome)
1. Go to `https://www.mql5.com/en/code/new`:
   - Type the **title**; it must not duplicate an existing code.
   - Language MQL5, account type Any.
   - **Category:** the radio inputs are styled, so click the circle by coordinate, then zoom to check that it is selected.
   - Real author if needed.
   - **Create a code.** This creates a private draft at `/en/code/<id>/<version>/edit`.
2. **Code step:** click "4. Code" in the **left menu**.
   - Don't navigate to `#!tab=code` and then save: the Save button belongs to a hidden form and nothing is saved.
   - **Short description:** set the textarea with placeholder "Short description".
   - **Source file:** use `file_upload` on the first `input[type=file]` (one file per input; a new empty input appears after each one).
   - **Description:** set both the rich-editor iframe body (`contentEditable`) innerHTML and the hidden textarea to the same HTML. Typing with the keyboard can leave a stray character at the start ("aA ..."), so check the beginning of the text after saving.
   - **Insert the image into the description:**
     1. Click inside the editor and press Ctrl+Home.
     2. Click the toolbar **Image (Alt+I)** button. It opens a hidden file input, so do **not** expect a visible dialog first.
     3. `find` the "hidden file input for image upload in the editor's image insertion dialog", then `file_upload` the PNG.
     4. Type an image title and click **Insert**. Verify with `iframe body.querySelectorAll('img').length` = 1.
   - Remove any old attached colour image (the "delete" link next to it) and don't attach the same image twice.
   - **Save:** use the only *visible* Save button (scroll it into view and click its coordinates). Each save creates a new draft version (`/edit` URL id changes).
3. **Guidelines (owner consent required):** tick these only when the owner has said they agree in chat.
   - Open "2. Code guidelines" from the left menu. The checkbox is a hidden input: click its **label** at the computed position (`label.getBoundingClientRect()`, x+10).
   - Verify `checkbox.checked === true`, then click the Save button **of that same form**.
   - Do the same for "3. Text guidelines".
   - Do it on the **latest** draft version: menu ticks only appear once both are saved.
4. When steps 1-3 are ticked and the image is in the description, the left panel shows "Now you can send your code for proofreading" and a **Ready** button. Click **Ready** only with the owner's OK. Status becomes "under proofreading".
5. MQL5's automatic validator and then a moderator review it, usually within a few days, and a message arrives in the owner's MQL5 account.
   - When **Publish** is active, publish (with the owner's OK).
   - Then add an "Also on MQL5 Code Base" line with the MQL5 URL to the matching be4tradingforex.com guide. Linking out from our site is allowed.
   - If the moderator asks for changes, fix them in the draft and resubmit.

## Check status
`https://www.mql5.com/en/code/my` lists each code with its state: draft, under proofreading or published.

## After each session
Log the IDs, states and any moderator feedback in the current `SESSION_*.md` and update the "Already submitted" line above.
