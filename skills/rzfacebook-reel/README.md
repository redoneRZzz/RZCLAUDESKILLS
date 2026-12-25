# rzfacebook-reel

Turns an article into an animated 1080x1920 Reel and publishes it.

## How to use

```text
/rzfacebook-reel stop-loss mistakes
/rzfacebook-reel https://example.com/my-article/
```

## You need

- Python 3 with `pillow`, `numpy`, `imageio-ffmpeg` and `matplotlib`
- Windows fonts (Segoe UI)
- Claude in Chrome, signed in to Facebook and Instagram

## What it does

1. Writes the scenes as JSON (see `example_how_many_lots.json`).
2. Renders the video with `make_reel.py`.
3. Creates original music with `make_music.py`.
4. Publishes after your OK and adds the article link as first comment.

## Result

An MP4, a preview contact sheet and a published Reel.

## Good to know

The preview and caption are shown before publishing.

Replace the `<PLACEHOLDERS>` before the first run: see the [main README](../../README.md#configure). Full instructions: [SKILL.md](SKILL.md).
