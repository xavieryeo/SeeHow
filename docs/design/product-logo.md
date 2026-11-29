# Product logo

The lets-see mark pairs a right-facing A with an O above a horizontal I. Use the [source SVG](../../frontend/public/lets-see.svg) for product screens, the browser favicon and documentation.

Scale the entire square, including the transparent margins inside the 256 × 256 viewBox. The artwork uses salmon (`#FA8072`), 14-unit strokes, butt caps and miter joins. When the mark appears beside the product name, use empty alt text. When it identifies the product on its own, use “lets-see”.

## Desktop icon

Tauri uses a transparent RGBA PNG exported from the same SVG. To refresh it with Inkscape, run this command from the repository root and commit both assets together.

```sh
inkscape frontend/public/lets-see.svg --export-area-page --export-png-color-mode=RGBA_8 \
  --export-filename=src-tauri/icons/icon.png
```
