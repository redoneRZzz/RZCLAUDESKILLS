# rzplaystore-listing

Generates a complete Google Play listing in every language the app supports.

## How to use

```text
cd my-app
/rzplaystore-listing
```

## You need

- Python with `playwright` and `pillow`
- A Flutter, FlutterFlow, Android or React Native project

## What it does

1. Detects the app's languages, colours and icon.
2. Writes the title and descriptions.
3. Renders the icon, feature graphic and screenshots.
4. Validates sizes and creates one zip per language.

## Result

A `play_store_listing/` folder ready to upload.

## Good to know

The app's source code is not modified. Google requires screenshots to show the real app.

Replace the `<PLACEHOLDERS>` before the first run: see the [main README](../../README.md#configure). Full instructions: [SKILL.md](SKILL.md).
