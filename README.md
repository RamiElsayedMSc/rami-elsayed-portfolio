# Rami Elsayed | Software engineering portfolio

A static portfolio covering retail and warehouse systems, SQL performance tuning,
Azure services and my MSc in Data Science and Artificial Intelligence.

## Preview

Run `python -m http.server 8000 --directory public` from the repository root.
Open http://localhost:8000. No build step or JavaScript dependencies are required.

## Maintain the site

- Edit content and links in `public/index.html`.
- Change colours, spacing and responsive layouts in `public/css/styles.css`.
- The portfolio is plain HTML and CSS. The introduction cards stack on
  narrow screens and the experience table stays readable without scrolling sideways.
- Replace `public/assets/documents/Rami_Elsayed_CV.pdf` with the public CV.
  Check the PDF for private contact details before committing it.

## Test

Use Python 3.12 in a virtual environment. From the repo root run:

```sh
python -m pip install -r tests/requirements.txt
python -m playwright install chromium
python tests/smoke.py
```

To check a deployment, append its full HTTPS URL to the final command.
The suite checks six viewport widths, section navigation, keyboard interaction,
JavaScript errors and the downloaded PDF against the repository copy.

## Deploy

Connect the repository to Netlify and select `main` for production.
Leave the build command empty. The publish directory and redirect for the
original CV address are defined in `netlify.toml`. Only `public/` is served.
