#!/usr/bin/env python3
"""00. build.py - Build the single-file pages from the numbered files.

Reads the page files (01, 07-12), 02. styles.css, 03. reviews.js,
05. social.js, 06. header.js, 13. community.js, 14. brands.js,
15. blog.js and 16. texts.js from this folder and writes the assembled
single-file pages (CSS + JS inlined), which are what go live.

Clean URLs: the live site uses folder URLs, not .html files -
/home/, /blog/, /portfolio/, /work/, /contact/, /reviews/, /skill/
(each a folder with its own index.html), plus the root / which is the
same home page. build() rewrites the flat href="x.html" links in the
sources to those clean folder paths, depth-aware: depth 0 for the root
index.html, depth 1 for every page folder (links get a ../ prefix,
images too), so the pages also navigate correctly from a file://
preview. The sources keep their flat links; only the built output
is rewritten.

Usage:
    python3 00. build.py            (build all pages + stage copies)
    python3 00. build.py blog.html (build one page only, no staging)

Outputs (in this folder, intermediates):
    index.html   (Home, depth 0 - the site root)
    home.html    (Home, depth 1 - the /home/ folder page)
    blog.html, portfolio.html, work.html, skill.html, contact.html,
    reviews.html (depth 1 - the /blog/ etc. folder pages)

Staging (all-pages run only): the root Home is copied to ../files/
(the Drive main file) and to ../github-pages/index.html; each page
folder gets its own index.html under ../github-pages/<slug>/. Nothing
is pushed to the repo here - that is a separate step after he confirms
the preview.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GOAL = os.path.dirname(HERE)
# source -> (intermediate file, slug, depth). Home is built twice: once
# for the site root (depth 0) and once for the /home/ folder (depth 1).
PAGES = {
    '01. index.html': ('index.html', 'home', 0),
    '07. blog.html': ('blog.html', 'blog', 1),
    '08. portfolio.html': ('portfolio.html', 'portfolio', 1),
    '09. work.html': ('work.html', 'work', 1),
    '10. skill.html': ('skill.html', 'skill', 1),
    '11. contact.html': ('contact.html', 'contact', 1),
    '12. reviews.html': ('reviews.html', 'reviews', 1),
}


def read(name):
    with open(os.path.join(HERE, name), encoding='utf-8') as f:
        return f.read()


def clean_links(html, depth):
    """Rewrite flat href="x.html" links to clean folder URLs.

    depth 0 = the site root (index.html): href="blog.html" -> href="blog/".
    depth 1 = a page folder (x/index.html): the same links get a ../ prefix
    and the images do too, so the page still resolves from its folder.
    Same-page section anchors (#about, #brands, #experience, #tools) and
    the honest '#' placeholder are left alone. The nav Skills link
    (#skills on Home, index.html#skills elsewhere) becomes the /skill/ page.
    """
    prefix = '' if depth == 0 else '../'
    repl = [
        ('href="index.html#skills"', 'href="' + prefix + 'skill/"'),
        ('href="index.html#about"', 'href="' + prefix + 'home/#about"'),
        ('href="index.html"', 'href="' + prefix + 'home/"'),
        ('href="blog.html"', 'href="' + prefix + 'blog/"'),
        ('href="portfolio.html"', 'href="' + prefix + 'portfolio/"'),
        ('href="work.html"', 'href="' + prefix + 'work/"'),
        ('href="contact.html"', 'href="' + prefix + 'contact/"'),
        ('href="reviews.html"', 'href="' + prefix + 'reviews/"'),
        ('href="#skills"', 'href="' + prefix + 'skill/"'),
    ]
    for old, new in repl:
        html = html.replace(old, new)
    if depth == 1:
        html = html.replace('src="m-logo.png"', 'src="../m-logo.png"')
        html = html.replace('src="mehedi-portrait.jpg"', 'src="../mehedi-portrait.jpg"')
        html = html.replace('href="m-logo.png"', 'href="../m-logo.png"')
        # The inlined JS also resolves these images relative to the page
        # (03. reviews.js favicon/portrait defaults). Without this, every
        # folder page 404s on the settings favicon image.
        html = html.replace("'m-logo.png'", "'../m-logo.png'")
        html = html.replace("'mehedi-portrait.jpg'", "'../mehedi-portrait.jpg'")
    return html


def build(src_name, out_name, depth):
    html = read(src_name)
    css = read('02. styles.css')
    js = read('03. reviews.js')
    social_js = read('05. social.js')
    header_js = read('06. header.js')
    community_js = read('13. community.js')
    brands_js = read('14. brands.js')
    blog_js = read('15. blog.js')
    texts_js = read('16. texts.js')

    assert html.count('<link rel="stylesheet" href="02. styles.css">') == 1, \
        'stylesheet link not found exactly once in ' + src_name
    assert html.count('<script src="03. reviews.js"></script>') == 1, \
        'reviews script link not found exactly once in ' + src_name
    assert html.count('<script src="05. social.js"></script>') == 1, \
        'social script link not found exactly once in ' + src_name
    assert html.count('<script src="06. header.js"></script>') == 1, \
        'header script link not found exactly once in ' + src_name
    assert html.count('<script src="13. community.js"></script>') == 1, \
        'community script link not found exactly once in ' + src_name
    assert html.count('<script src="14. brands.js"></script>') == 1, \
        'brands script link not found exactly once in ' + src_name
    assert html.count('<script src="15. blog.js"></script>') == 1, \
        'blog script link not found exactly once in ' + src_name
    assert html.count('<script src="16. texts.js"></script>') == 1, \
        'texts script link not found exactly once in ' + src_name

    out = html.replace('<link rel="stylesheet" href="02. styles.css">',
                       '<style>' + css + '</style>')
    out = out.replace('<script src="03. reviews.js"></script>',
                      '<script>' + js + '</script>')
    out = out.replace('<script src="05. social.js"></script>',
                      '<script>' + social_js + '</script>')
    out = out.replace('<script src="06. header.js"></script>',
                      '<script>' + header_js + '</script>')
    out = out.replace('<script src="13. community.js"></script>',
                      '<script>' + community_js + '</script>')
    out = out.replace('<script src="14. brands.js"></script>',
                      '<script>' + brands_js + '</script>')
    out = out.replace('<script src="15. blog.js"></script>',
                      '<script>' + blog_js + '</script>')
    out = out.replace('<script src="16. texts.js"></script>',
                      '<script>' + texts_js + '</script>')

    out = clean_links(out, depth)

    target = os.path.join(HERE, out_name)
    with open(target, 'w', encoding='utf-8', newline='\n') as f:
        f.write(out)
    print(f'built {out_name} (depth {depth}): {len(out.encode())} bytes')
    return target


def stage():
    files_dir = os.path.join(GOAL, 'files')
    gh = os.path.join(GOAL, 'github-pages')
    os.makedirs(files_dir, exist_ok=True)
    os.makedirs(gh, exist_ok=True)
    home = os.path.join(HERE, PAGES['01. index.html'][0])
    shutil.copyfile(home, os.path.join(files_dir, 'Mehedi-H-All-Mubin-Personal-Website.html'))
    shutil.copyfile(home, os.path.join(gh, 'index.html'))
    for src, (out, slug, depth) in PAGES.items():
        dest_dir = os.path.join(gh, slug)
        os.makedirs(dest_dir, exist_ok=True)
        # Home's folder page is the depth-1 build (home.html); the rest use
        # their own intermediate file.
        inter = 'home.html' if src == '01. index.html' else out
        shutil.copyfile(os.path.join(HERE, inter), os.path.join(dest_dir, 'index.html'))
    print('staged: files/ (Home main) + github-pages/ (index + 7 folder pages)')


if __name__ == '__main__':
    if len(sys.argv) > 1:
        want = sys.argv[1]
        match = None
        for src, (out, slug, depth) in PAGES.items():
            if want in (src, out):
                match = (src, out, depth)
                break
        if not match:
            raise SystemExit('unknown page: ' + want)
        build(*match)
    else:
        for src, (out, slug, depth) in PAGES.items():
            build(src, out, depth)
        # Home also gets its depth-1 folder build.
        build('01. index.html', 'home.html', 1)
        stage()
