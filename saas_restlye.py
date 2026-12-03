#!/usr/bin/env python3
"""saas_restlye.py - Restyle 02. styles.css from Crimson Glass (dark) to SaaS Light Glassmorphism.

Reads the current 02. styles.css, applies the SaaS design system
(design-system/mehedi-personal-website/MASTER.md: Light Glassmorphism,
Primary #2563EB, Secondary #3B82F6, Accent/CTA #EA580C, Background #F8FAFC,
Foreground #1E293B, Card #FFFFFF, Muted #E9EFF8, Muted Foreground #475569,
Border #E2E8F0, Plus Jakarta Sans) and writes the new file back.

Method (keeps every selector the pages and JS rely on):
  1. TARGETED exact replacements for rules that need structural change
     (dark surfaces -> light, orange CTA, light tiles, dividers, etc.).
  2. Global font swaps + CSS-variable renames (safe everywhere).
  3. Global colour-literal swaps + a property-aware white-glass mapping,
     applied ONLY outside PROTECTED rules (brand tiles, photo overlays,
     flags, tool tiles - their colours stay as designed).
  4. Small colour-token edits in 03. reviews.js (admin donut chart colours
     + empty-donut background) so the admin charts match the theme.
  5. Verification: selector set identical, no crimson/Cormorant left,
     no dark surfaces left, remaining white-text rules listed for review.

Usage: python3 saas_restlye.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CSS_PATH = os.path.join(HERE, '02. styles.css')
JS_PATH = os.path.join(HERE, '03. reviews.js')

# ---------------------------------------------------------------------------
# 1. TARGETED exact replacements (old -> new). Applied first, in order.
#    Each old string must occur at least once; the script reports counts.
# ---------------------------------------------------------------------------
TARGETED = [
    # Header comment.
    ("""/* 02. styles.css - Mehedi H. All Mubin personal website: design system.
   Red glass interim design (Nov 2026). Vantablack background, blood red
   glow, crimson highlight, glass cards with 16px backdrop blur.
   Design tokens live in :root.
   Sections: base, header, hero, portrait, sections, timeline, cards,
   contact, connect, reviews, toast, admin, responsive. */""",
     """/* 02. styles.css - Mehedi H. All Mubin personal website: design system.
   SaaS Light Glassmorphism (Dec 2026). Light background #F8FAFC, blue
   primary #2563EB, orange CTA #EA580C, white glass cards, Plus Jakarta
   Sans. Design tokens live in :root. Every selector is kept so the pages
   and JS keep working; only colours, fonts and shadows changed.
   Sections: base, header, hero, portrait, sections, timeline, cards,
   contact, connect, reviews, toast, admin, responsive. */"""),
    # Design tokens.
    ("""  :root{
    --bg:#000000; --blood:#8B0000; --crimson:#DC143C;
    --glass:rgba(255,255,255,.06); --glass-border:rgba(255,255,255,.12);
    --text:#F5F5F4; --muted:#A1A1AA; --muted2:#D4D4D8;
    --crimson-soft:rgba(220,20,60,.35); --blood-soft:rgba(139,0,0,.25);
    --amber:#FBBF24; --green:#22C55E;
    --radius:18px;
  }""",
     """  :root{
    --bg:#F8FAFC; --primary:#2563EB; --primary-deep:#1D4ED8;
    --primary-soft:rgba(37,99,235,.14);
    --accent:#EA580C; --accent-deep:#C2410C; --accent-soft:rgba(234,88,12,.12);
    --glass:rgba(255,255,255,.72); --glass-border:#E2E8F0;
    --text:#1E293B; --muted:#475569; --muted2:#334155;
    --amber:#F59E0B; --green:#16A34A;
    --radius:16px;
    --color-primary:#2563EB; --color-on-primary:#FFFFFF; --color-secondary:#3B82F6;
    --color-on-secondary:#FFFFFF; --color-accent:#EA580C; --color-on-accent:#1E293B;
    --color-background:#F8FAFC; --color-foreground:#1E293B; --color-card:#FFFFFF;
    --color-card-foreground:#1E293B; --color-muted:#E9EFF8; --color-muted-foreground:#475569;
    --color-border:#E2E8F0; --color-destructive:#DC2626; --color-on-destructive:#FFFFFF;
    --color-ring:#2563EB;
    --shadow-sm:0 1px 2px rgba(15,23,42,.05);
    --shadow-md:0 4px 6px rgba(15,23,42,.06),0 2px 4px rgba(15,23,42,.04);
    --shadow-lg:0 10px 15px rgba(15,23,42,.08),0 4px 6px rgba(15,23,42,.05);
    --shadow-xl:0 20px 25px rgba(15,23,42,.10),0 8px 10px rgba(15,23,42,.05);
    --space-xs:4px; --space-sm:8px; --space-md:16px; --space-lg:24px;
    --space-xl:32px; --space-2xl:48px; --space-3xl:64px;
  }"""),
    # Soft background glows: blue + orange wash instead of dark red.
    (".glow-a{width:520px;height:520px;top:-180px;right:-120px;background:rgba(139,0,0,.22)}",
     ".glow-a{width:520px;height:520px;top:-180px;right:-120px;background:rgba(37,99,235,.14)}"),
    (".glow-b{width:420px;height:420px;bottom:-140px;left:-140px;background:rgba(139,0,0,.14)}",
     ".glow-b{width:420px;height:420px;bottom:-140px;left:-140px;background:rgba(234,88,12,.10)}"),
    # Sticky header: add a soft SaaS shadow.
    ("""  .head{display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:60px;
    background:var(--glass);border:1px solid var(--glass-border);border-radius:16px;
    backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);padding:10px 22px}""",
     """  .head{display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:60px;
    background:var(--glass);border:1px solid var(--glass-border);border-radius:16px;
    backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);box-shadow:var(--shadow-sm);padding:10px 22px}"""),
    # Panels and cards: soft shadow so white cards read on the light page.
    (".panel{background:var(--glass);border:1px solid var(--glass-border);border-radius:20px;padding:28px;margin:28px 0}",
     ".panel{background:var(--glass);border:1px solid var(--glass-border);border-radius:20px;padding:28px;margin:28px 0;box-shadow:var(--shadow-sm)}"),
    (""".card{background:var(--glass);border:1px solid var(--glass-border);border-radius:18px;padding:26px 24px;
    backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);transition:border-color .25s,transform .25s}""",
     """.card{background:var(--glass);border:1px solid var(--glass-border);border-radius:18px;padding:26px 24px;box-shadow:var(--shadow-sm);
    backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);transition:border-color .25s,transform .25s,box-shadow .25s}"""),
    # Icon button hover: light blue tint, blue icon (was white on dark red).
    (".icon-btn:hover{border-color:var(--crimson-soft);background:rgba(139,0,0,.25);color:#fff}",
     ".icon-btn:hover{border-color:var(--primary-soft);background:rgba(37,99,235,.10);color:var(--primary)}"),
    # Glass button hover.
    (".btn-glass:hover{background:rgba(139,0,0,.25)}",
     ".btn-glass:hover{background:rgba(37,99,235,.10)}"),
    # Hero social icon hover.
    (".hero-social a:hover{border-color:var(--crimson-soft);background:rgba(139,0,0,.25)}",
     ".hero-social a:hover{border-color:var(--primary-soft);background:rgba(37,99,235,.10)}"),
    # Role ribbon: blue tint pill with blue text (was white on dark red).
    (""".role-ribbon{display:inline-block;background:rgba(255,255,255,.05);border:1px solid rgba(220,20,60,.55);color:#fff;
    font-size:clamp(14px,1.6vw,19px);font-weight:700;padding:11px 24px;margin-bottom:22px;border-radius:999px}""",
     """.role-ribbon{display:inline-block;background:rgba(37,99,235,.08);border:1px solid rgba(37,99,235,.35);color:#1D4ED8;
    font-size:clamp(14px,1.6vw,19px);font-weight:700;padding:11px 24px;margin-bottom:22px;border-radius:999px}"""),
    # Name accent gradient: blue instead of red.
    (".name-red{background:linear-gradient(90deg,#FF5C7A,#DC143C 60%,#FF2E4D);-webkit-background-clip:text;background-clip:text;color:transparent}",
     ".name-red{background:linear-gradient(90deg,#60A5FA,#2563EB 60%,#3B82F6);-webkit-background-clip:text;background-clip:text;color:transparent}"),
    # Primary CTA button: orange fill (design system Accent/CTA) with dark text for 4.5:1 contrast.
    (".btn-red{background:linear-gradient(180deg,#E8112D,#B8001F);color:#fff;border-color:rgba(255,255,255,.22);box-shadow:0 10px 28px rgba(220,20,60,.4)}",
     ".btn-red{background:#EA580C;color:#1E293B;border-color:transparent;box-shadow:0 10px 28px rgba(234,88,12,.35)}"),
    (".btn-red:hover{transform:translateY(-2px);box-shadow:0 14px 34px rgba(220,20,60,.5)}",
     ".btn-red:hover{transform:translateY(-2px);box-shadow:0 14px 34px rgba(234,88,12,.45)}"),
    # Project cover tiles: light blue gradient with dark text (were near-black).
    (""".tile{height:150px;border-radius:18px;overflow:hidden;border:1px solid var(--glass-border);
    background:linear-gradient(135deg,#0a0a0a 0%,#1a0505 55%,#2b0000 100%);
    color:#fff;display:flex;align-items:flex-end;justify-content:space-between;padding:16px 20px;font-weight:900;font-size:28px;letter-spacing:-.02em;margin-bottom:18px}""",
     """.tile{height:150px;border-radius:18px;overflow:hidden;border:1px solid var(--glass-border);
    background:linear-gradient(135deg,#FFFFFF 0%,#EFF6FF 55%,#DBEAFE 100%);
    color:#1E293B;display:flex;align-items:flex-end;justify-content:space-between;padding:16px 20px;font-weight:900;font-size:28px;letter-spacing:-.02em;margin-bottom:18px}"""),
    (".tile span{font-size:12px;font-weight:800;letter-spacing:.12em;color:#FCA5A5}",
     ".tile span{font-size:12px;font-weight:800;letter-spacing:.12em;color:#2563EB}"),
    (".tile.dark{background:linear-gradient(135deg,#0a0a0a,#1a0505)}",
     ".tile.dark{background:linear-gradient(135deg,#EFF6FF,#DBEAFE)}"),
    (".tile.light{background:linear-gradient(135deg,#1a0505,#2b0000)}",
     ".tile.light{background:linear-gradient(135deg,#FFFFFF,#EFF6FF)}"),
    # Toast: dark slate pill (intentional, readable on light pages).
    (".toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);background:#0A0A0A;border:1px solid var(--glass-border);color:var(--text);padding:13px 22px;border-radius:999px;box-shadow:0 16px 40px rgba(0,0,0,.65);z-index:60;font-size:14px;font-weight:600;max-width:92vw;text-align:center}",
     ".toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);background:#1E293B;border:1px solid #334155;color:#fff;padding:13px 22px;border-radius:999px;box-shadow:0 16px 40px rgba(15,23,42,.25);z-index:60;font-size:14px;font-weight:600;max-width:92vw;text-align:center}"),
    # Navigation drawer: white glass (was near-black).
    ("background:rgba(10,10,10,.97);border-right:1px solid var(--glass-border);",
     "background:rgba(255,255,255,.94);border-right:1px solid var(--glass-border);"),
    # Search box: white (was near-black).
    (".search-box{width:100%;max-width:560px;background:#0A0A0A;border:1px solid var(--glass-border);border-radius:20px;",
     ".search-box{width:100%;max-width:560px;background:#FFFFFF;border:1px solid var(--glass-border);border-radius:20px;"),
    # Admin modal box: white (was near-black).
    (".modal-box{width:100%;max-width:560px;background:#0A0A0A;border:1px solid var(--glass-border);border-radius:22px;padding:26px;box-shadow:0 30px 80px rgba(0,0,0,.6)}",
     ".modal-box{width:100%;max-width:560px;background:#FFFFFF;border:1px solid var(--glass-border);border-radius:22px;padding:26px;box-shadow:0 30px 80px rgba(15,23,42,.18)}"),
    # Admin login overlay: light blue gradient (was near-black).
    (".mawa-login{position:fixed;inset:0;z-index:2000;background:#050101;display:flex;align-items:center;justify-content:center;padding:20px}",
     ".mawa-login{position:fixed;inset:0;z-index:2000;background:linear-gradient(180deg,#EFF6FF,#F8FAFC);display:flex;align-items:center;justify-content:center;padding:20px}"),
    (".mawa-error{margin:0;color:#ff6b6b;font-size:13.5px;text-align:center}",
     ".mawa-error{margin:0;color:#DC2626;font-size:13.5px;text-align:center}"),
    # Admin dashboard shell: light (was near-black with red glows).
    ("#admin-modal.admin-dash-modal{padding:0;align-items:stretch;justify-content:stretch;background:#050101;backdrop-filter:none;-webkit-backdrop-filter:none}",
     "#admin-modal.admin-dash-modal{padding:0;align-items:stretch;justify-content:stretch;background:#F8FAFC;backdrop-filter:none;-webkit-backdrop-filter:none}"),
    (""".admin-dash{display:grid;grid-template-columns:272px minmax(0,1fr);width:100%;height:100%;min-height:0;background:
    radial-gradient(900px 500px at 85% -10%,rgba(220,20,60,.16),transparent 60%),
    radial-gradient(700px 500px at -10% 110%,rgba(139,0,0,.22),transparent 60%),
    #070101;color:var(--text);text-align:left}""",
     """.admin-dash{display:grid;grid-template-columns:272px minmax(0,1fr);width:100%;height:100%;min-height:0;background:
    radial-gradient(900px 500px at 85% -10%,rgba(37,99,235,.08),transparent 60%),
    radial-gradient(700px 500px at -10% 110%,rgba(234,88,12,.06),transparent 60%),
    #F8FAFC;color:var(--text);text-align:left}"""),
    # Admin side panel (phone) and overflow menu: white (were near-black).
    (".admin-side.open{display:flex;position:fixed;left:0;top:0;bottom:0;width:280px;max-width:84vw;z-index:55;background:#0D0202;box-shadow:30px 0 60px rgba(0,0,0,.6)}",
     ".admin-side.open{display:flex;position:fixed;left:0;top:0;bottom:0;width:280px;max-width:84vw;z-index:55;background:#FFFFFF;box-shadow:30px 0 60px rgba(15,23,42,.18)}"),
    (".admin-more-menu{position:absolute;top:calc(100% + 6px);right:8px;z-index:5;background:#160404;border:1px solid var(--glass-border);border-radius:12px;padding:6px;min-width:170px;box-shadow:0 18px 40px rgba(0,0,0,.6)}",
     ".admin-more-menu{position:absolute;top:calc(100% + 6px);right:8px;z-index:5;background:#FFFFFF;border:1px solid var(--glass-border);border-radius:12px;padding:6px;min-width:170px;box-shadow:0 18px 40px rgba(15,23,42,.18)}"),
    # Donut hole: white (was near-black).
    (".admin-donut::after{content:\"\";position:absolute;inset:22px;border-radius:50%;background:#120404}",
     ".admin-donut::after{content:\"\";position:absolute;inset:22px;border-radius:50%;background:#FFFFFF}"),
    # Home hero portrait card: light blue (was near-black).
    (".home-hero-card{position:relative;border-radius:20px;overflow:hidden;border:1px solid rgba(255,255,255,.12);background:#120404;min-height:640px;box-shadow:0 18px 50px rgba(0,0,0,.45)}",
     ".home-hero-card{position:relative;border-radius:20px;overflow:hidden;border:1px solid var(--glass-border);background:#DBEAFE;min-height:640px;box-shadow:var(--shadow-lg)}"),
    # Floating cards over the portrait: white glass (were dark).
    (".float-card{position:absolute;z-index:2;display:flex;align-items:center;gap:12px;background:rgba(20,10,12,.72);border:1px solid rgba(220,20,60,.4);border-radius:16px;padding:14px 18px;backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);box-shadow:0 16px 40px rgba(0,0,0,.5)}",
     ".float-card{position:absolute;z-index:2;display:flex;align-items:center;gap:12px;background:rgba(255,255,255,.88);border:1px solid rgba(37,99,235,.35);border-radius:16px;padding:14px 18px;backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);box-shadow:var(--shadow-lg)}"),
    # Settings hero: blue gradient (was red).
    (".set-hero{display:flex;align-items:center;gap:18px;border-radius:18px;padding:26px 28px;margin-bottom:16px;color:#fff;position:relative;overflow:hidden;background:linear-gradient(120deg,#4a0000 0%,#8B0000 45%,#DC143C 78%,#ff2d55 100%)}",
     ".set-hero{display:flex;align-items:center;gap:18px;border-radius:18px;padding:26px 28px;margin-bottom:16px;color:#fff;position:relative;overflow:hidden;background:linear-gradient(120deg,#1E3A8A 0%,#1D4ED8 45%,#2563EB 78%,#3B82F6 100%)}"),
    (".set-hero-ic{flex:none;width:58px;height:58px;border-radius:16px;background:rgba(0,0,0,.35);border:1px solid rgba(255,255,255,.25);display:flex;align-items:center;justify-content:center;color:#ff5c7a;position:relative;z-index:1}",
     ".set-hero-ic{flex:none;width:58px;height:58px;border-radius:16px;background:rgba(0,0,0,.25);border:1px solid rgba(255,255,255,.25);display:flex;align-items:center;justify-content:center;color:#BFDBFE;position:relative;z-index:1}"),
    # Home "Hi, I'm" pill: blue tint with blue text (was pink on dark red).
    (".hp-hi{display:inline-block;align-self:flex-start;background:rgba(220,20,60,.18);border:1px solid rgba(220,20,60,.35);color:#ffb3c0;font-size:12.5px;font-weight:700;padding:4px 12px;border-radius:999px;margin-bottom:10px}",
     ".hp-hi{display:inline-block;align-self:flex-start;background:rgba(37,99,235,.10);border:1px solid rgba(37,99,235,.35);color:#1D4ED8;font-size:12.5px;font-weight:700;padding:4px 12px;border-radius:999px;margin-bottom:10px}"),
    # Dividers: light slate (were white on black).
    (".brand-div{width:1px;align-self:stretch;background:linear-gradient(180deg,transparent,rgba(255,255,255,.25),transparent)}",
     ".brand-div{width:1px;align-self:stretch;background:linear-gradient(180deg,transparent,#CBD5E1,transparent)}"),
    (".home-foot-div{width:1px;height:18px;background:rgba(255,255,255,.2)}",
     ".home-foot-div{width:1px;height:18px;background:#CBD5E1}"),
    (".panel-div{width:1px;height:26px;background:rgba(255,255,255,.18)}",
     ".panel-div{width:1px;height:26px;background:#E2E8F0}"),
    (".hero-social-div{width:32px;height:1px;background:rgba(255,255,255,.25)}",
     ".hero-social-div{width:32px;height:1px;background:#CBD5E1}"),
    # Skill card bottom accent: blue (also fixes the invalid rgba(220,60,.8) typo).
    (""".skill::after{content:"";position:absolute;left:12%;right:12%;bottom:0;height:2px;
    background:linear-gradient(90deg,transparent,rgba(220,60,.8),transparent);border-radius:2px}""",
     """.skill::after{content:"";position:absolute;left:12%;right:12%;bottom:0;height:2px;
    background:linear-gradient(90deg,transparent,rgba(37,99,235,.8),transparent);border-radius:2px}"""),
    # Footer link hover: blue (was white).
    (".home-foot a:hover{color:#fff}",
     ".home-foot a:hover{color:var(--primary)}"),
    # Contact email link: dark text on light (was white).
    (".contact-box a.mail{color:#fff;font-weight:800;font-size:clamp(17px,3vw,22px);text-decoration:none;border-bottom:3px solid var(--crimson);word-break:break-all}",
     ".contact-box a.mail{color:#1E293B;font-weight:800;font-size:clamp(17px,3vw,22px);text-decoration:none;border-bottom:3px solid var(--primary);word-break:break-all}"),
    # Contact icon chip: light blue tint (was white glass).
    (".contact-icon{display:inline-flex;align-items:center;justify-content:center;width:52px;height:52px;border-radius:14px;background:rgba(255,255,255,.06);border:1px solid var(--glass-border)}",
     ".contact-icon{display:inline-flex;align-items:center;justify-content:center;width:52px;height:52px;border-radius:14px;background:#EFF6FF;border:1px solid var(--glass-border)}"),
    # Analytics bars and storage bars: light grey tracks (were white on black).
    (".an-bar{flex:1;display:block;height:6px;border-radius:99px;background:rgba(255,255,255,.08);overflow:hidden;min-width:60px}",
     ".an-bar{flex:1;display:block;height:6px;border-radius:99px;background:#E2E8F0;overflow:hidden;min-width:60px}"),
    (".set-storage-bar{height:8px;border-radius:99px;background:rgba(255,255,255,.1);overflow:hidden;margin:2px 0 0}",
     ".set-storage-bar{height:8px;border-radius:99px;background:#E2E8F0;overflow:hidden;margin:2px 0 0}"),
    # Settings toggle track: light grey (was white on black).
    (".set-toggle{flex:none;width:52px;height:30px;border-radius:999px;border:0;background:rgba(255,255,255,.16);cursor:pointer;position:relative;padding:0}",
     ".set-toggle{flex:none;width:52px;height:30px;border-radius:999px;border:0;background:#CBD5E1;cursor:pointer;position:relative;padding:0}"),
    # Notification dots: white ring (was black ring, invisible on light).
    (".admin-bell-dot{position:absolute;top:9px;right:10px;width:8px;height:8px;border-radius:50%;background:var(--crimson);border:2px solid #0A0A0A}",
     ".admin-bell-dot{position:absolute;top:9px;right:10px;width:8px;height:8px;border-radius:50%;background:var(--primary);border:2px solid #FFFFFF}"),
    (".hp-bell-dot{position:absolute;top:7px;right:8px;width:8px;height:8px;border-radius:50%;background:var(--crimson);border:2px solid #0a0a0a}",
     ".hp-bell-dot{position:absolute;top:7px;right:8px;width:8px;height:8px;border-radius:50%;background:var(--primary);border:2px solid #FFFFFF}"),
    # Default brand tile (admin): blue tint (was red tint).
    (".bt-default{background:rgba(220,20,60,.16);color:var(--crimson);border:1px solid rgba(220,20,60,.3)}",
     ".bt-default{background:rgba(37,99,235,.12);color:var(--primary);border:1px solid rgba(37,99,235,.3)}"),
    # Custom platform tile: blue gradient (was red).
    (".bl-custom{background:linear-gradient(135deg,#DC143C,#8B0000);font-size:26px}",
     ".bl-custom{background:linear-gradient(135deg,#2563EB,#1D4ED8);font-size:26px}"),
    # Maintenance banner: blue (was dark red).
    (".maint-banner{position:fixed;top:0;left:0;right:0;z-index:9999;background:#8B0000;color:#fff;text-align:center;font-size:13.5px;font-weight:700;padding:10px 14px}",
     ".maint-banner{position:fixed;top:0;left:0;right:0;z-index:9999;background:#1D4ED8;color:#fff;text-align:center;font-size:13.5px;font-weight:700;padding:10px 14px}"),
    # Settings light-mode override now matches the new light base tokens.
    ("html.light{--bg:#FAFAF9;--text:#0C0A09;--muted:#57534E;--muted2:#44403C;--glass:rgba(0,0,0,.04);--glass-border:rgba(0,0,0,.12)}",
     "html.light{--bg:#F8FAFC;--text:#1E293B;--muted:#475569;--muted2:#334155;--glass:rgba(255,255,255,.72);--glass-border:#E2E8F0}"),
    # Location pin emoji removed (design system: no emojis as icons).
    ('content:"\\1F4CD  "', 'content:""'),
]

# ---------------------------------------------------------------------------
# 2. PROTECTED selectors: colour swaps and the white-glass mapping skip these
#    rules entirely. They sit on photos, gradients or brand colours, so their
#    white/red values are intentional and must stay.
# ---------------------------------------------------------------------------
PROTECT = [
    r'\.home-hero-card::after',   # dark gradient over the portrait photo
    r'\.home-exp\b',              # glass pill over the portrait photo
    r'\.home-role\b',             # white text over the portrait photo
    r'\.set-hero::before',       # white sheen over the blue settings hero
    r'\.set-hero::after',        # white stripes over the blue settings hero
    r'\.set-hero-ic\b',          # glass icon chip on the blue settings hero
    r'\.set-hero p\b',           # white text on the blue settings hero
    r'\.bl-[a-z]+',              # social brand logo tiles (Facebook, X, ...)
    r'\.bt-[a-z]+',              # brand tiles (Jax, QSN, LUXAUR, ...)
    r'\.hp-tool-(ps|ai|pr|ae|figma|capcut)\b',  # tool brand tiles
    r'\.an-flag-[a-z]+',         # country flags in analytics
]

# ---------------------------------------------------------------------------
# 3a. Global font swaps + CSS-variable renames (safe everywhere, including
#     protected rules - no protected rule uses these fonts or variables).
# ---------------------------------------------------------------------------
FONT_VAR_SWAPS = [
    ("font-family:'Cormorant',serif", "font-family:'Plus Jakarta Sans',sans-serif"),
    ("'Space Grotesk','Archivo',system-ui,-apple-system,'Segoe UI',sans-serif",
     "'Plus Jakarta Sans',system-ui,-apple-system,'Segoe UI',sans-serif"),
    ('var(--crimson-soft)', 'var(--primary-soft)'),
    ('var(--blood-soft)', 'var(--primary-soft)'),
    ('var(--crimson)', 'var(--primary)'),
    ('var(--blood)', 'var(--primary-deep)'),
]

# ---------------------------------------------------------------------------
# 3b. Global colour-literal swaps (applied ONLY outside protected spans).
# ---------------------------------------------------------------------------
COLOUR_SWAPS = [
    ('#DC143C', '#2563EB'),
    ('#8B0000', '#1D4ED8'),
    ('rgba(220,20,60,', 'rgba(37,99,235,'),
    ('rgba(139,0,0,', 'rgba(29,78,216,'),
    ('#F87171', '#DC2626'),
]

WHITE_RE = re.compile(r'rgba\(255,255,255,([0-9.]+)\)')


def protected_spans(css):
    """Byte ranges of protected rules (selector ... matching closing brace)."""
    spans = []
    for pat in PROTECT:
        for m in re.finditer(pat, css):
            brace = css.find('{', m.start())
            if brace < 0:
                continue
            depth = 0
            i = brace
            while i < len(css):
                if css[i] == '{':
                    depth += 1
                elif css[i] == '}':
                    depth -= 1
                    if depth == 0:
                        break
                i += 1
            spans.append((m.start(), i + 1))
    spans.sort()
    merged = []
    for s, e in spans:
        if merged and s <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))
    return merged


def split_segments(css, spans):
    """Split css into (text, is_protected) segments."""
    segs = []
    pos = 0
    for s, e in spans:
        if pos < s:
            segs.append((css[pos:s], False))
        segs.append((css[s:e], True))
        pos = e
    if pos < len(css):
        segs.append((css[pos:], False))
    return segs


def map_white(text):
    """Property-aware mapping for rgba(255,255,255,alpha) in light-theme CSS.

    border/outline -> light slate border; background -> frosted white glass;
    color -> dark text (a white label on a light page would be invisible).
    Anything else (shadows, gradients already handled) is left alone.
    """
    out = []
    pos = 0
    for m in WHITE_RE.finditer(text):
        start = max(text.rfind(';', 0, m.start()), text.rfind('{', 0, m.start()),
                    text.rfind('}', 0, m.start()))
        decl = text[start + 1:m.start()]
        prop = decl.split(':')[0].strip().lower() if ':' in decl else ''
        alpha = float(m.group(1))
        if 'border' in prop or 'outline' in prop:
            new = '#E2E8F0' if alpha <= .2 else '#CBD5E1'
        elif 'background' in prop:
            na = min(1.0, 0.55 + alpha)
            new = 'rgba(255,255,255,%s)' % ('%g' % na)
        elif prop == 'color':
            new = '#1E293B' if alpha >= .8 else '#475569'
        else:
            new = m.group(0)
        out.append(text[pos:m.start()])
        out.append(new)
        pos = m.end()
    out.append(text[pos:])
    return ''.join(out)


def selectors(css):
    """Set of rule selectors (top-level and inside @media). Comments stripped
    first so the header comment is never mistaken for a selector."""
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    css = re.sub(r"@import url\('[^']*'\);", '', css)
    found = set()
    for m in re.finditer(r'([^{}@]+)\{', css):
        sel = m.group(1).strip()
        if not sel or sel.startswith('@'):
            continue
        for part in sel.split(','):
            found.add(part.strip())
    return found


def main():
    with open(CSS_PATH, encoding='utf-8') as f:
        css = f.read()
    orig = css
    orig_selectors = selectors(css)

    # 1. Targeted replacements.
    missing = []
    for old, new in TARGETED:
        n = css.count(old)
        if n == 0:
            missing.append(old[:70])
        else:
            css = css.replace(old, new)
    if missing:
        print('WARNING: %d targeted strings not found:' % len(missing))
        for s in missing:
            print('  NOT FOUND:', s)

    # 2. Font + variable renames (global).
    for old, new in FONT_VAR_SWAPS:
        css = css.replace(old, new)

    # 3. Colour swaps + white mapping, skipping protected rules.
    spans = protected_spans(css)
    segs = split_segments(css, spans)
    rebuilt = []
    for text, prot in segs:
        if prot:
            rebuilt.append(text)
            continue
        for old, new in COLOUR_SWAPS:
            text = text.replace(old, new)
        text = map_white(text)
        rebuilt.append(text)
    css = ''.join(rebuilt)

    # 4. Google Fonts import first (must precede all rules in the inlined <style>).
    font_import = ("@import url('https://fonts.googleapis.com/css2?"
                   "family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');\n")
    if '@import' not in css:
        css = font_import + css

    # 5. Verification.
    errors = []
    if selectors(css) != orig_selectors:
        gone = orig_selectors - selectors(css)
        added = selectors(css) - orig_selectors
        errors.append('selector set changed. removed=%s added=%s' % (sorted(gone)[:10], sorted(added)[:10]))
    for bad in ['Cormorant', 'Space Grotesk', 'Archivo', 'var(--crimson)',
                'var(--blood)', '#8B0000', '220,20,60', '139,0,0',
                '#0A0A0A', '#050101', '#070101', '#0D0202', '#160404',
                '#120404', '\\1F4CD']:
        if bad in css:
            errors.append('leftover %r' % bad)
    dc = [m.start() for m in re.finditer('#DC143C', css)]
    if dc:
        # Only the Jax brand tile may keep its red.
        for pos in dc:
            ctx = css[max(0, pos - 40):pos + 10]
            if '.bt-jax' not in ctx:
                errors.append('leftover #DC143C outside .bt-jax: ...%s...' % ctx.replace('\n', ' '))
    if css.count('{') != css.count('}'):
        errors.append('unbalanced braces: {=%d }=%d' % (css.count('{'), css.count('}')))
    if errors:
        print('VERIFICATION FAILED:')
        for e in errors:
            print(' -', e)
        return 1

    # Remaining white-text rules (review aid): list selectors that still set
    # white text, so a human can confirm each sits on a photo/gradient.
    print('--- white-text rules left (should all sit on photos/gradients) ---')
    for m in re.finditer(r'([^{}]+)\{[^}]*color:\s*(#fff|rgba\(255,255,255[^)]*\))', css):
        print('  ', m.group(1).strip().split('\n')[-1].strip(), '->', m.group(2))

    with open(CSS_PATH, 'w', encoding='utf-8', newline='\n') as f:
        f.write(css)
    print('wrote %s: %d bytes (was %d)' % (CSS_PATH, len(css.encode()), len(orig.encode())))

    # 6. Admin donut chart colours in 03. reviews.js (colour tokens only).
    with open(JS_PATH, encoding='utf-8') as f:
        js = f.read()
    js_old = ("var cats=[['Blog Posts',c.posts,'rgba(220,20,60,.35)'],['Brands',c.brands,'#8B0000'],"
              "['Reviews',c.reviews,'rgba(220,20,60,.25)'],['Community',c.community,'rgba(220,20,60,.6)'],"
              "['Texts',c.texts,'#DC143C']];")
    js_new = ("var cats=[['Blog Posts',c.posts,'#2563EB'],['Brands',c.brands,'#1D4ED8'],"
              "['Reviews',c.reviews,'#3B82F6'],['Community',c.community,'#EA580C'],"
              "['Texts',c.texts,'#60A5FA']];")
    if js_old in js:
        js = js.replace(js_old, js_new)
        print('03. reviews.js: donut category colours -> SaaS blue/orange')
    else:
        print('WARNING: donut colour line not found in 03. reviews.js')
    if "donut.style.background='rgba(255,255,255,.08)'" in js:
        js = js.replace("donut.style.background='rgba(255,255,255,.08)'",
                        "donut.style.background='#E2E8F0'")
        print('03. reviews.js: empty-donut background -> light grey')
    with open(JS_PATH, 'w', encoding='utf-8', newline='\n') as f:
        f.write(js)
    print('DONE')
    return 0


if __name__ == '__main__':
    sys.exit(main())
