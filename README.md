# Ronald Tam — Engineering Portfolio

A engineering portfolio built with HTML, CSS, and vanilla JavaScript. Open `index.html` locally, or serve the project folder with a static web server.


## Project files

```text
ronald-tam-portfolio/
├── index.html          # Generated home page
├── .nojekyll           # Serve files directly on GitHub Pages
├── .gitignore          # Excludes local QA and private hosting output
├── assets/
│   ├── css/            # Stylesheet
│   ├── js/             # Navigation and project filters
│   ├── images/         # Portrait and project images
│   └── documents/      # Resume and project downloads
├── projects/           # Eight generated project pages
├── content/            # Site settings and project registry
├── templates/          # Shared page templates
└── tools/              # Python generator and checks
```

## Edit and rebuild

Edit `content/site.json` for profile settings, `content/projects.json` for project details, and `templates/` for shared page content. Change `assets/css/styles.css` for appearance and `assets/js/main.js` for interactive behavior.

Run these commands from this folder with Python 3.10 or newer:

```powershell
python tools/build.py
python tools/check_links.py
python -m unittest discover -s tools -p 'test_*.py'
```

No pip packages are required. On Windows, `py` can be used instead of `python`.

Generated HTML is overwritten by the generator, so make persistent content changes in the templates and JSON files.

To preview over HTTP:

```powershell
python -m http.server 8000 --bind 127.0.0.1
```

Then open `http://127.0.0.1:8000/`.




