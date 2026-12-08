# GitHub Sakura profile setup

This repository is the profile README for **MidNaiT02**.

## 1. Profile README

The profile repository is already created at https://github.com/MidNaiT02/MidNaiT02. The README and SVG artwork are published in the `main` branch. Keep the `assets/` and `.github/workflows/` folders in place.

## 2. Generate the contribution snake

The `.github/workflows/snake.yml` workflow generates light and dark sakura contribution snakes and publishes them to the `output` branch.

1. Open the repository's **Settings → Actions → General**.
2. Under **Workflow permissions**, allow workflows to have read and write permissions if repository policy requires it.
3. Open **Actions → Generate Sakura Snake** and run it once using **Run workflow**.
4. After the workflow succeeds, the snake images will appear in the README.

The workflow is also scheduled to refresh every 12 hours and runs after pushes to `main`.

## 3. Apply the Sakura theme to your own GitHub interface

GitHub README artwork is visible to visitors. The CSS userstyle is different: it changes GitHub's appearance only in the browser where you install it.

1. Install the Stylus browser extension.
2. Open `github-sakura.user.css` and copy its contents into a new Stylus style for `github.com`.
3. Set GitHub to a dark appearance for the intended palette.

The style recolors the contribution calendar and interface accents, rounds contribution cells into petal-like shapes, and adds a falling-petal overlay. Reduced-motion preferences disable its animations.

## 4. Account and social preview

Suggested profile bio:

`Information Systems @ KBTU 🌸 Python · Java · JavaScript · SQL ♪`

Pin the repositories that best represent your current work, especially `information-systems`, `AI-driven-software-engineering`, and `OOP`.

For the repository social preview, upload `assets/social-preview.png` manually under **Settings → General → Social preview**. The generator script can recreate the PNG and footer GIF locally:

```bash
python -m pip install pillow
python gen.py
```

The published README uses `assets/footer.svg` so it displays without a separate binary upload. The PNG/GIF outputs from `gen.py` are optional local assets.
