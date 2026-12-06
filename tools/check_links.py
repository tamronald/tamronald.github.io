"""Check generated HTML links, fragments, SVG syntax, and document signatures.

Run after tools/build.py. No dependencies or network requests are required.
Add --git before uploading to check that Git will include every linked file.
"""
import argparse
from html.parser import HTMLParser
from os.path import abspath
from pathlib import Path
import subprocess
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--git', action='store_true', help='Also reject linked files excluded by .gitignore')
args = parser.parse_args()


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.ids, self.links, self.h1, self.errors = set(), [], 0, []
        self.feed(source)

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        if 'id' in attrs:
            if attrs['id'] in self.ids:
                self.errors.append('Duplicate ID: ' + attrs['id'])
            self.ids.add(attrs['id'])
        self.h1 += tag == 'h1'
        if tag == 'img' and 'alt' not in attrs:
            self.errors.append('Image missing alternative text')
        for attr in ('href', 'src', 'data'):
            if attr in attrs:
                self.links.append(attrs[attr])


files = [ROOT / 'index.html'] + sorted((ROOT / 'projects').glob('*.html'))
pages = {path.resolve(): Page(path.read_text(encoding='utf-8')) for path in files}
errors = []
link_count = 0
linked_files = set()
for path, page in pages.items():
    errors.extend('{}: {}'.format(path.name, error) for error in page.errors)
    if page.h1 != 1:
        errors.append('{}: expected exactly one h1'.format(path.name))
    for link in page.links:
        parts = urlsplit(link)
        if parts.scheme or parts.netloc:
            continue
        link_count += 1
        requested = Path(abspath(path.parent / unquote(parts.path))) if parts.path else path
        target = requested.resolve()
        if not target.is_relative_to(ROOT):
            errors.append('{}: link escapes site: {}'.format(path.name, link))
        elif not target.exists():
            errors.append('{}: missing target: {}'.format(path.name, link))
        else:
            if target.is_file():
                linked_files.add(target)
            # Windows resolves paths without regard to case; GitHub Pages does not.
            relative = requested.relative_to(ROOT)
            current = ROOT
            for part in relative.parts:
                if part not in {child.name for child in current.iterdir()}:
                    errors.append('{}: path capitalization differs from disk: {}'.format(path.name, link))
                    break
                current /= part
            if parts.fragment and target in pages and unquote(parts.fragment) not in pages[target].ids:
                errors.append('{}: missing fragment: {}'.format(path.name, link))
for path in linked_files:
    if path.suffix.lower() == '.pdf' and not path.read_bytes().startswith(b'%PDF-'):
        errors.append('{}: invalid PDF signature'.format(path.relative_to(ROOT)))
    if path.suffix.lower() == '.zip':
        try:
            with zipfile.ZipFile(path) as archive:
                if archive.testzip():
                    errors.append('{}: corrupt ZIP member'.format(path.relative_to(ROOT)))
        except zipfile.BadZipFile:
            errors.append('{}: invalid ZIP archive'.format(path.relative_to(ROOT)))
if args.git:
    names = sorted(path.relative_to(ROOT).as_posix() for path in linked_files)
    try:
        result = subprocess.run(['git', 'check-ignore', '--no-index', '--stdin', '-z'],
                                input='\0'.join(names) + '\0', capture_output=True,
                                text=True, cwd=ROOT, check=False)
        if result.returncode not in (0, 1):
            errors.append('Git readiness check failed: ' + result.stderr.strip())
        errors.extend('Linked file excluded by Git: ' + name for name in result.stdout.split('\0') if name)
    except FileNotFoundError:
        errors.append('Git is required for --git; install Git or omit this flag')
for path in (ROOT / 'assets/images').rglob('*.svg'):
    try:
        ET.parse(path)
    except ET.ParseError as error:
        errors.append('{}: {}'.format(path.name, error))
resume = ROOT / 'assets/documents/Ronald-Tam-Resume.pdf'
if not resume.is_file() or not resume.read_bytes().startswith(b'%PDF-'):
    errors.append('Resume is missing or not a PDF')
if errors:
    raise SystemExit('\n'.join(errors))
print('PASS: {} pages, {} local links/fragments, case-sensitive paths, SVG assets, and PDF/ZIP attachments{}.'.format(len(pages), link_count, ', plus Git inclusion' if args.git else ''))
