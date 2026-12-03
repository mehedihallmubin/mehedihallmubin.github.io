#!/usr/bin/env python3
"""make_dark_home.py - Build a Dark SaaS variant of the home page (preview only).

Reads the built light home page (github-pages/home/index.html), swaps the
:root design tokens for a dark premium palette, appends an override <style>
that re-themes the hardcoded light surfaces, fixes the depth-1 ../ prefixes
(the variant lives at the site root), and writes github-pages/home-dark.html.

The light CSS is token-driven (var(--bg), var(--text), var(--glass), ...),
so the token swap flips most of the page; the override block covers the
surfaces whose colours were baked in as literals by the light restyle.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GOAL = os.path.dirname(HERE)
SRC = os.path.join(GOAL, 'github-pages', 'home', 'index.html')
DST = os.path.join(GOAL, 'github-pages', 'home-dark.html')

DARK_ROOT = """:root{
    --bg:#0B1220; --primary:#3B82F6; --primary-deep:#2563EB;
    --primary-soft:rgba(59,130,246,.16);
    --accent:#F97316; --accent-deep:#EA580C; --accent-soft:rgba(249,115,22,.14);
    --glass:rgba(255,255,255,.06); --glass-border:rgba(255,255,255,.12);
    --text:#F1F5F9; --muted:#94A3B8; --muted2:#CBD5E1;
    --amber:#FBBF24; --green:#22C55E;
    --radius:16px;
    --color-primary:#3B82F6; --color-on-primary:#FFFFFF; --color-secondary:#60A5FA;
    --color-on-secondary:#0B1220; --color-accent:#F97316; --color-on-accent:#1E293B;
    --color-background:#0B1220; --color-foreground:#F1F5F9; --color-card:#0F172A;
    --color-card-foreground:#F1F5F9; --color-muted:#1E293B; --color-muted-foreground:#94A3B8;
    --color-border:rgba(255,255,255,.12); --color-destructive:#EF4444; --color-on-destructive:#FFFFFF;
    --color-ring:#3B82F6;
    --shadow-sm:0 1px 2px rgba(0,0,0,.3);
    --shadow-md:0 4px 6px rgba(0,0,0,.35),0 2px 4px rgba(0,0,0,.3);
    --shadow-lg:0 10px 15px rgba(0,0,0,.4),0 4px 6px rgba(0,0,0,.3);
    --shadow-xl:0 20px 25px rgba(0,0,0,.45),0 8px 10px rgba(0,0,0,.35);
    --space-xs:4px; --space-sm:8px; --space-md:16px; --space-lg:24px;
    --space-xl:32px; --space-2xl:48px; --space-3xl:64px;
  }"""

# Surfaces whose colours were baked in as light literals by the restyle.
DARK_OVERRIDES = """
/* Dark SaaS variant overrides (comparison preview only). */
body{background:#0B1220;color:#F1F5F9}
.glow-a{background:rgba(59,130,246,.20)}
.glow-b{background:rgba(249,115,22,.14)}
/* White-glass surfaces -> dark glass. */
.brand-tile,.hp-brand,.hp-svc-grid div,.hp-about-pills span,.hp-tool-more,.hp-tool-wheel,
.admin-stat,.admin-panel,.admin-qa,.admin-glance-row,.admin-social-row,.admin-add-form,
.admin-tabs,.admin-side,.an-pill,.set-tab,.set-qa,.set-fav-btn,.set-media-preview,
.admin-nav-item:hover,.admin-logout:hover,.admin-more-menu button:hover,.admin-qa:hover,
.admin-icon-btn,.admin-avatar,.act-ic,.an-stat-ic,.admin-stat-ic,.admin-mcard-ic,.sl-ic,
.an-card-ic,.set-card-ic,.set-pref-ic,.set-clear-ic,.an-src-ic,.social-icon,.skill-icon,
.contact-icon,.an-stat,.an-card,.admin-donut-legend .dot
{background:rgba(255,255,255,.06);border-color:rgba(255,255,255,.12)}
.hp-panel,.hp-hero-main,.hp-skills,.hp-connect,.home-social-bar,.home-panel,.hp-work,
.an-stat,.admin-donut
{background:linear-gradient(135deg,rgba(255,255,255,.07),rgba(255,255,255,.02));border-color:rgba(255,255,255,.12)}
.hp-stat{background:linear-gradient(135deg,rgba(59,130,246,.16),rgba(255,255,255,.03) 60%);border-color:rgba(59,130,246,.30)}
/* White modal/drawer/menu surfaces -> dark. */
.search-box,.modal-box,.drawer,.admin-side.open,.admin-more-menu{background:rgba(15,23,42,.96);border-color:rgba(255,255,255,.12);color:#F1F5F9}
.admin-donut::after{background:#0B1220}
#admin-modal.admin-dash-modal,.admin-dash,.mawa-login{background:#0B1220}
.mawa-login-card input,.modal input[type=url],.modal input[type=text],.modal textarea,.modal select,
.admin-form-panel input[type=url],.admin-form-panel input[type=text],.admin-form-panel textarea,.admin-form-panel select,
.set-card input[type=text],.set-card input[type=url],.set-card textarea,.admin-panel-head select
{background:rgba(255,255,255,.06);border-color:rgba(255,255,255,.14);color:#F1F5F9}
/* Project tiles -> dark. */
.tile{background:linear-gradient(135deg,#1E293B 0%,#0F172A 55%,#111C33 100%);color:#F1F5F9}
.tile span{color:#93C5FD}
.tile.dark{background:linear-gradient(135deg,#0F172A,#1E293B)}
.tile.light{background:linear-gradient(135deg,#1E293B,#0F172A)}
/* Tracks and dividers -> dark. */
.an-bar,.set-storage-bar{background:rgba(255,255,255,.12)}
.set-toggle{background:rgba(255,255,255,.16)}
.brand-div{background:linear-gradient(180deg,transparent,rgba(255,255,255,.20),transparent)}
.home-foot-div,.panel-div,.hero-social-div{background:rgba(255,255,255,.20)}
/* Pills and accents that used dark-blue text on light. */
.role-ribbon{background:rgba(59,130,246,.16);border-color:rgba(59,130,246,.40);color:#BFDBFE}
.hp-hi{background:rgba(59,130,246,.16);border-color:rgba(59,130,246,.35);color:#BFDBFE}
.contact-box a.mail{color:#F1F5F9}
.home-hero-card{background:#1E293B;border-color:rgba(255,255,255,.12)}
.float-card{background:rgba(15,23,42,.85);border-color:rgba(59,130,246,.35)}
.bl-more{background:rgba(255,255,255,.08);border-color:rgba(255,255,255,.14)}
.admin-bell-dot,.hp-bell-dot{border-color:#0B1220}
"""

BADGE = ('<div style="position:fixed;bottom:10px;right:10px;z-index:9999;'
         'background:#F97316;color:#1E293B;font:700 12px '
         "'Plus Jakarta Sans',sans-serif;padding:7px 13px;border-radius:999px;"
         'box-shadow:0 8px 24px rgba(0,0,0,.4)">Dark preview</div>')


def main():
    with open(SRC, encoding='utf-8') as f:
        html = f.read()
    # 1. Swap the :root token block (first occurrence) for dark tokens.
    m = re.search(r':root\s*\{[^}]*\}', html)
    if not m:
        print('ERROR: no :root block found in', SRC)
        return 1
    html = html[:m.start()] + DARK_ROOT + html[m.end():]
    # 2. Append the override <style> right after the main inlined <style>.
    idx = html.find('</style>')
    if idx < 0:
        print('ERROR: no </style> found in', SRC)
        return 1
    html = html[:idx + len('</style>')] + '\n<style>' + DARK_OVERRIDES + '</style>' + html[idx + len('</style>'):]
    # 3. The variant lives at the site root: drop the depth-1 ../ prefixes,
    #    including the single-quoted JS literals (favicon/portrait defaults).
    html = html.replace('href="../', 'href="').replace('src="../', 'src="')
    html = html.replace("'../m-logo.png'", "'m-logo.png'")
    html = html.replace("'../mehedi-portrait.jpg'", "'mehedi-portrait.jpg'")
    # 4. Mark it as the dark preview.
    html = html.replace('<title>', '<title>Dark — ', 1)
    html = html.replace('<body>', '<body>\n' + BADGE, 1)
    with open(DST, 'w', encoding='utf-8', newline='\n') as f:
        f.write(html)
    print('wrote %s: %d bytes' % (DST, len(html.encode())))
    return 0


if __name__ == '__main__':
    sys.exit(main())
