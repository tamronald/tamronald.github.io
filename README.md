# Ronald Tam — Engineering Portfolio

A responsive engineering portfolio built with HTML, CSS, and vanilla JavaScript. The generated website has no runtime dependencies. Open `index.html` locally, or serve the project folder with a static web server.

This README was recreated after the original file went missing. It describes the recovered project and its current build workflow.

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

## Upload layout

Put `index.html`, `.nojekyll`, `assets/`, and `projects/` directly at the GitHub repository root. Include `content/`, `templates/`, `tools/`, `.gitignore`, and this README to preserve the editable source.

Keep paths such as `assets/documents/` and `assets/images/` intact. Numbered upload-batch folders are local wrappers and do not belong in the repository. When uploading a batch's `assets` folder, start from the repository root.

Leave out `.git/`, `.qa/`, `.openai/`, `dist/`, `debug.log`, and the complete portfolio backup ZIP. ZIP files linked as individual project downloads under `assets/documents/projects/` belong with the website.

The site's links are relative, so the same files support a domain root or a repository subpath.

## Optional hosting package

```powershell
python tools/build.py --dist
```

This refreshes `dist/` with the public website. Its asset and project folders are synchronized with the source, removing obsolete staged files while preserving source files. The packaging regression tests cover stale output, read-only output, and redirected output paths.

## Content and distribution

Project documents and images support the eight visible case studies. Keep original attribution and license notices. Distinguish research proposals, literature values, prototype work, and measured results when editing descriptions.

Before making the research documents public, review the Tokyo manuscript and annotated draft: both contain a submission footer stating "Do not distribute." Their presence in this local project does not establish distribution clearance.
