# Rami Elsayed | Software engineering portfolio

A static portfolio covering retail and warehouse systems, SQL performance tuning,
Azure services and my MSc in Data Science and Artificial Intelligence.

## Preview

Run these commands from the repository root, then open http://localhost:8000.

```sh
node build.mjs
python -m http.server 8000 --directory dist
```

The build uses Node.js and its standard library. The browser receives plain HTML and CSS.

## Maintain the site

- Edit the page structure in `src/index.html` and the copy in `src/components/`.
- Edit colours, spacing and layout in `src/styles/`. Flexbox places the case-study
  illustrations alongside the text when there is room and stacks them on small screens.
- Replace `src/assets/documents/Rami_Elsayed_CV.pdf` with the public CV.
  Check the PDF for private contact details before committing it.
- Run the build after editing the source. The generated site is in `dist/`.

## Test

Use Python 3.12 in a virtual environment. From the repo root run:

```sh
node build.mjs
python -m pip install -r tests/requirements.txt
python -m playwright install chromium
python tests/smoke.py
```

To check a deployment, append its full HTTPS URL to the final command.
The suite checks eight viewport widths, the sample shipping report, section navigation, keyboard interaction,
JavaScript errors and the downloaded PDF against the repository copy.

## Deploy

Connect the repository to Netlify and select `main` for production.
`netlify.toml` defines the build command, the `dist/` publish directory and the
redirect for the original CV address.
