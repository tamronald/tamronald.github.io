"""Optional static generator. Python 3.10+; standard library only.

The generated HTML works directly on GitHub Pages or from disk. Update the
templates/content, then run this script to refresh every page consistently.
"""
import argparse
import json
import re
import shutil
import stat
from html import escape
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parents[1]
SECTIONS = [
    ('overview', 'Project overview'),
    ('objectives', 'Engineering objectives'),
    ('specifications', 'Technical specifications'),
    ('methodology', 'Design methodology'),
    ('schematics', 'Schematics & simulations'),
    ('hardware', 'Hardware implementation'),
    ('testing', 'Testing & validation'),
    ('results', 'Results & lessons learned'),
]


def read_json(name):
    return json.loads((ROOT / 'content' / name).read_text(encoding='utf-8'))


def render(name, **values):
    return Template((ROOT / 'templates' / name).read_text(encoding='utf-8')).substitute(values)


def write(name, text):
    path = ROOT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')


def tags(project):
    return ''.join('<li>{}</li>'.format(escape(tag)) for tag in project['tags'])


def social_links(site):
    # Never guess profile URLs. Missing URLs are visible text, not dead links.
    links = ['<a href="mailto:{0}"><svg class="social-icon" viewBox="0 0 20 20" aria-hidden="true"><rect x="2" y="4" width="16" height="12" rx="2"/><path d="m3 5 7 6 7-6"/></svg>Email</a>'.format(escape(site['email'], quote=True))]
    for key, label in [('linkedin', 'LinkedIn'), ('github', 'GitHub')]:
        if site.get(key):
            if not site[key].startswith('https://'):
                raise ValueError('{} must be an HTTPS URL'.format(key))
            links.append('<a href="{}" target="_blank" rel="noopener noreferrer">{}</a>'.format(escape(site[key], quote=True), label))
    return ''.join(links)


def project_image(project):
    return project.get('image', 'assets/images/projects/' + project['slug'] + '.svg')


def document_path(document, prefix=''):
    """Resource paths are relative to project pages; cards resolve from root."""
    return prefix + document['path'].removeprefix('../')


def featured_documents(project):
    return [document for document in project.get('documents', [])
            if document.get('type') in ('presentation', 'report', 'paper', 'source', 'archive')]


def document_labels(document):
    if document.get('type') == 'archive':
        return 'design files', 'design files', 'Design files'
    if document.get('type') == 'source':
        return 'C source', 'source', 'Source details'
    if document.get('type') == 'report':
        return 'lab report', 'report', 'Report details'
    if document.get('type') == 'paper':
        return 'paper', 'paper', 'Paper details'
    return 'presentation', 'slides', 'Presentation details'


def reference_groups_html(resources):
    """Supporting notes and literature remain distinct from authored materials."""
    groups = []
    for kind, heading in [('note', 'Project notes'), ('reference', 'Background references')]:
        entries = []
        for document in resources:
            if document.get('type') != kind:
                continue
            description = document.get('note', '')
            if document.get('pages'):
                unit = 'page' if document['pages'] == 1 else 'pages'
                description = '{} · {} {}'.format(description, document['pages'], unit).strip(' ·')
            entries.append('<li><a href="{href}" target="_blank" rel="noopener">{title} <span class="file-type">PDF</span></a><p>{description}</p></li>'.format(href=escape(document['path'], quote=True), title=escape(document['title']), description=escape(description)))
        if entries:
            groups.append('<div class="reference-group"><h3>{}</h3><ul class="reference-list">{}</ul></div>'.format(heading, ''.join(entries)))
    return ''.join(groups)


def has_additional_references(project):
    resources = project.get('documents', [])
    return (any(document.get('type') in ('note', 'reference') for document in resources)
            and any(document.get('type') not in ('note', 'reference') for document in resources))


def resources_html(project):
    resources = project.get('documents', [])
    if not resources:
        return ''
    references = reference_groups_html(resources)
    if all(document.get('type') in ('note', 'reference') for document in resources):
        heading = escape(project.get('documents_title', 'Notes & references'))
        return '<section class="project-section" id="documents"><h2>{}</h2>{}</section>'.format(heading, references)
    items = []
    for document in resources:
        if document.get('type') in ('note', 'reference'):
            continue
        href = escape(document['path'], quote=True)
        title = escape(document['title'])
        if document.get('type') == 'archive':
            note = '<p class="muted">{}</p>'.format(escape(document['note'])) if document.get('note') else ''
            items.append('<article class="document-resource"><h3>{title}</h3><p class="muted">KiCad project archive</p>{note}<div class="button-group"><a class="button button-primary" href="{href}" download>Download design files <span class="file-type">ZIP</span></a></div></article>'.format(title=title, note=note, href=href))
        elif document.get('type') == 'file':
            note = '<p class="muted">{}</p>'.format(escape(document['note'])) if document.get('note') else ''
            items.append('<article class="document-resource"><h3>{title}</h3>{note}<a class="text-link" href="{href}" target="_blank" rel="noopener">View {title}</a></article>'.format(title=title, note=note, href=href))
        elif document.get('type') == 'source':
            note = '<p class="muted">{}</p>'.format(escape(document['note'])) if document.get('note') else ''
            items.append('<article class="document-resource"><h3>{title}</h3><p class="muted">Embedded C firmware</p>{note}<div class="button-group"><a class="button button-primary" href="{href}" download>Download C source <span class="file-type">C</span></a></div></article>'.format(title=title, note=note, href=href))
        elif document.get('type') in ('presentation', 'report', 'paper'):
            label, download_label, _ = document_labels(document)
            count = document.get('slides') if document['type'] == 'presentation' else document.get('pages')
            unit = 'slides' if document['type'] == 'presentation' else 'pages'
            metadata = '{} {} · PDF'.format(count, unit) if count else 'PDF document'
            note = '<p class="muted">{}</p>'.format(escape(document['note'])) if document.get('note') else ''
            items.append('''<article class="document-resource"><h3>{title}</h3><p class="muted">{metadata}</p>{note}
              <div class="button-group"><a class="button button-primary" href="{href}" target="_blank" rel="noopener">View {label} <span class="file-type">PDF</span></a><a class="button button-secondary" href="{href}" download>Download {download_label}</a></div>
              <details class="document-preview"><summary>Preview {download_label}</summary><object data="{href}#view=FitH" type="application/pdf" aria-label="{title}"><p><a href="{href}" target="_blank" rel="noopener">Open the {label} PDF</a> to view it in your browser.</p></object></details></article>'''.format(title=title, metadata=metadata, href=href, label=label, download_label=download_label, note=note))
        else:
            items.append('<p><a class="text-link" href="{}" target="_blank" rel="noopener">{}</a></p>'.format(href, title))
    output = '<section class="project-section" id="documents"><h2>{}</h2>{}</section>'.format(escape(project.get('documents_title', 'Project documents')), ''.join(items))
    if references:
        output += '<section class="project-section" id="notes-references"><h2>{}</h2>{}</section>'.format(escape(project.get('references_title', 'Additional notes & references')), references)
    return output


def section_evidence(project, section):
    """Render authentic project figures and optional measured results from data."""
    evidence = []
    if section == 'results' and project.get('measurements'):
        rows = ''.join('<tr><th scope="row">{}</th><td>{}</td><td>{}</td><td>{}</td></tr>'.format(
            *(escape(row[key]) for key in ['frequency', 'measured', 'required', 'check']))
            for row in project['measurements'])
        evidence.append('<div class="table-scroll" role="region" aria-label="Measured gain results" tabindex="0"><table class="results-table"><caption>Specification checkpoints reported in the lab report</caption><thead><tr><th scope="col">Frequency</th><th scope="col">Measured gain</th><th scope="col">Required gain</th><th scope="col">Check</th></tr></thead><tbody>{}</tbody></table></div>'.format(rows))
    for figure in project.get('figures', []):
        if figure['section'] != section:
            continue
        href = escape('../' + figure['path'], quote=True)
        alt = escape(figure['alt'], quote=True)
        caption = escape(figure['caption'])
        evidence.append('<figure class="evidence-figure"><a href="{href}" target="_blank" rel="noopener" aria-label="Open full-size image: {alt}"><img src="{href}" width="{width}" height="{height}" loading="lazy" alt="{alt}"></a><figcaption>{caption}</figcaption></figure>'.format(
            href=href, alt=alt, caption=caption, width=figure['width'], height=figure['height']))
    return ''.join(evidence)


def base(site, main, title, description, is_project=False):
    return render('base.html', main=main, title=escape(title), description=escape(description, quote=True),
                  prefix='../' if is_project else '', home='../index.html' if is_project else '',
                  home_current='' if is_project else 'aria-current="location"',
                  projects_current='aria-current="page"' if is_project else '')


def build():
    site, all_projects = read_json('site.json'), read_json('projects.json')
    slugs = [project['slug'] for project in all_projects]
    if len(slugs) != len(set(slugs)):
        raise ValueError('Project slugs must be unique')
    for project in all_projects:
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', project['slug']):
            raise ValueError('Use lowercase hyphen-separated project slugs')
    projects = [project for project in all_projects if project.get('visible', True)]
    if not projects:
        raise ValueError('At least one visible project is required')
    for project in projects:
        for key in ['title', 'category', 'description', 'overview']:
            if not project.get(key):
                raise ValueError('{} is missing {}'.format(project['slug'], key))
        if not (ROOT / project_image(project)).exists():
            raise ValueError('Missing image for ' + project['slug'])

    # Hide unfinished entries without losing their editable source. Remove only
    # their known generated HTML files, including copies from earlier builds.
    for project in all_projects:
        if not project.get('visible', True):
            for directory in [ROOT / 'projects', ROOT / 'dist/projects']:
                output = directory / (project['slug'] + '.html')
                if output.exists():
                    output.unlink()

    categories = list(dict.fromkeys(project['category'] for project in projects))
    filters = '<button class="filter-button" type="button" data-filter="all" aria-pressed="true">All projects</button>'
    filters += ''.join('<button class="filter-button" type="button" data-filter="{0}" aria-pressed="false">{0}</button>'.format(escape(category, quote=True)) for category in categories)
    cards = []
    for project in projects:
        p = {key: escape(project[key], quote=True) for key in ['slug', 'title', 'category', 'description', 'status']}
        image = escape(project_image(project), quote=True)
        image_alt = escape(project.get('image_alt', 'Concept illustration for ' + project['title']), quote=True)
        image_label = '' if project.get('image') else '<span class="illustration-label">CONCEPT ILLUSTRATION</span>'
        image_fit = ' card-visual--contain' if project.get('image_fit') == 'contain' else ''
        featured = featured_documents(project)
        if featured:
            links = []
            for document in featured:
                label, _, _ = document_labels(document)
                if document.get('type') == 'archive':
                    links.append('<a class="card-open" href="{href}" download aria-label="{title} — Download design files">Download design files <span class="file-type">ZIP</span></a>'.format(href=escape(document_path(document), quote=True), title=escape(project['title'], quote=True)))
                    continue
                if document.get('type') == 'source':
                    links.append('<a class="card-open" href="{href}" download aria-label="{title} — Download C source">Download C source <span class="file-type">C</span></a>'.format(href=escape(document_path(document), quote=True), title=escape(project['title'], quote=True)))
                    continue
                link_text = 'Read paper' if document.get('type') == 'paper' else 'View ' + label
                links.append('<a class="card-open" href="{href}" target="_blank" rel="noopener" aria-label="{title} — {label} (PDF)">{link_text} <span class="file-type">PDF</span></a>'.format(href=escape(document_path(document), quote=True), title=escape(project['title'], quote=True), label=label, link_text=link_text))
            footer = '<div class="card-document-links">{}</div><a class="card-overview" href="projects/{}.html">Project overview</a>'.format(''.join(links), project['slug'])
        else:
            footer = '<span class="card-status">{}</span><a class="card-open" href="projects/{}.html">View project</a>'.format(escape(project['status']), project['slug'])
        cards.append('''<article class="project-card" data-category="{category}" aria-labelledby="card-{slug}"><a class="card-main" href="projects/{slug}.html">
        <div class="card-visual{image_fit}"><img src="{image}" width="{image_width}" height="{image_height}" loading="lazy" alt="{image_alt}">{image_label}</div>
        <div class="card-body"><span class="card-category">{category}</span><h3 id="card-{slug}">{title}</h3><p class="card-description">{description}</p><ul class="tags" aria-label="Project topics">{tags}</ul></div></a><div class="card-footer">{footer}</div></article>'''.format(**p, image=image, image_alt=image_alt, image_width=project.get('image_width', 640), image_height=project.get('image_height', 400), image_label=image_label, image_fit=image_fit, tags=tags(project), footer=footer))
    main = render('home.html', resume=escape(site['resume'], quote=True), email=escape(site['email'], quote=True),
                  social_links=social_links(site), filters=filters, project_cards='\n'.join(cards))
    write('index.html', base(site, main, site['name'] + ' | Electrical & Computer Engineering', site['description']))

    for index, project in enumerate(projects):
        next_project = projects[(index + 1) % len(projects)]
        available_sections = [(key, project.get('section_titles', {}).get(key, title))
                              for key, title in SECTIONS if project.get(key)]
        sections = ''.join('<section class="project-section" id="{key}"><h2>{title}</h2><p>{body}</p>{evidence}</section>'.format(key=key, title=escape(title), body=escape(project[key]), evidence=section_evidence(project, key)) for key, title in available_sections)
        toc = ''.join('<a href="#{key}">{title}</a>'.format(key=key, title=escape(title)) for key, title in available_sections)
        documents = resources_html(project)
        if documents:
            toc += '<a href="#documents">{}</a>'.format(escape(project.get('documents_title', 'Project documents')))
        if has_additional_references(project):
            toc += '<a href="#notes-references">{}</a>'.format(escape(project.get('references_title', 'Additional notes & references')))
        featured = featured_documents(project)
        document_actions = ''
        if featured:
            links = []
            for document_index, document in enumerate(featured):
                label, _, details = document_labels(document)
                link_text = 'Read paper' if document.get('type') == 'paper' else 'View ' + label
                style = 'button-primary' if document_index == 0 else 'button-secondary'
                if document.get('type') == 'archive':
                    links.append('<a class="button {style}" href="{href}" download>Download design files <span class="file-type">ZIP</span></a>'.format(style=style, href=escape(document['path'], quote=True)))
                    continue
                if document.get('type') == 'source':
                    links.append('<a class="button {style}" href="{href}" download>Download C source <span class="file-type">C</span></a>'.format(style=style, href=escape(document['path'], quote=True)))
                    continue
                links.append('<a class="button {style}" href="{href}" target="_blank" rel="noopener">{link_text} <span class="file-type">PDF</span></a>'.format(style=style, href=escape(document['path'], quote=True), link_text=link_text))
            if len(featured) == 1:
                links.append('<a class="button button-secondary" href="#documents">{}</a>'.format(details))
            document_actions = '<div class="button-group">{}</div>'.format(''.join(links))
        elif documents:
            document_actions = '<div class="button-group"><a class="button button-secondary" href="#documents">{}</a></div>'.format(escape(project.get('documents_title', 'Project documents')))
        project_context = ''
        if project.get('parent_project'):
            project_context = '<p class="project-context">Part of the {}</p>'.format(escape(project['parent_project']))
        main = render('project.html', category=escape(project['category']), project_title=escape(project['title']),
                      description=escape(project['description']), status=escape(project['status']), tags=tags(project),
                      image_path=escape('../' + project_image(project), quote=True),
                      image_alt=escape(project.get('image_alt', 'Concept illustration for ' + project['title']), quote=True),
                      image_width=project.get('image_width', 640), image_height=project.get('image_height', 400),
                      image_caption=escape(project.get('image_caption', 'Concept illustration · not project hardware or measured data')),
                      toc=toc, sections=sections, documents=documents, document_actions=document_actions, project_context=project_context,
                      next_slug=next_project['slug'], next_title=escape(next_project['title']))
        write('projects/' + project['slug'] + '.html', base(site, main, project['title'] + ' | ' + site['name'], project['description'], True))
        (ROOT / 'assets/images/projects' / project['slug']).mkdir(exist_ok=True)
        (ROOT / 'assets/documents/projects' / project['slug']).mkdir(exist_ok=True)
        for directory in ['assets/images/projects', 'assets/documents/projects']:
            placeholder = ROOT / directory / project['slug'] / '.gitkeep'
            if not placeholder.exists():
                placeholder.touch()
    write('.nojekyll', '')
    print('Generated index.html and {} dedicated project pages.'.format(len(projects)))


def stage_dist():
    """Package only public files for optional Sites hosting; never delete source."""
    dist = ROOT / 'dist'
    targets = [dist, dist / 'assets', dist / 'projects']
    targets.extend(dist.rglob('*'))
    for target in targets:
        if target.is_symlink() or target.resolve() != target:
            raise ValueError('Hosting output must not redirect outside its directory: ' + str(target))
    dist.mkdir(exist_ok=True)
    for filename in ['index.html', '.nojekyll']:
        shutil.copy2(ROOT / filename, dist / filename)
    for directory in ['assets', 'projects']:
        target = dist / directory
        shutil.copytree(ROOT / directory, target, dirs_exist_ok=True)
        obsolete = [output for output in target.rglob('*')
                    if not (ROOT / directory / output.relative_to(target)).exists()]
        for output in obsolete:
            output.chmod(output.stat().st_mode | stat.S_IWRITE)
        for output in sorted(obsolete, key=lambda path: len(path.parts), reverse=True):
            if output.is_dir():
                output.rmdir()
            else:
                output.unlink()
    print('Static hosting output staged in dist/.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dist', action='store_true', help='Also stage files for optional Sites hosting')
    args = parser.parse_args()
    build()
    if args.dist:
        stage_dist()
