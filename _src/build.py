"""
Builds the portfolio's HTML pages from the content below.
Run:  python _src/build.py     (from the portfolio folder)
Edit text here, re-run, and every page updates. Output is plain HTML in the folder root.
"""
import os, re, html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "assets"
try:
    from PIL import Image
except ImportError:
    Image = None

import time
VER = int(time.time())
RESUME = "Rhyan-Shah-Resume.pdf"
SHOW_DRAFTS = False   # True shows the [FILL IN: ...] prompts as dashed notes (for local editing only)
LINKEDIN = "https://www.linkedin.com/in/rhyan-shah-449252282/"

e = html.escape

# ---------------------------------------------------------------- helpers
def dims(rel):
    if not Image:
        return ""
    try:
        with Image.open(A / rel) as im:
            return f' width="{im.width}" height="{im.height}"'
    except Exception:
        return ""

def img(rel, alt="", cls="", zoom=True, lazy=True):
    c = " ".join(x for x in [cls, "zoom" if zoom else ""] if x)
    return (f'<img src="assets/{rel}" alt="{e(alt)}"{dims(rel)}'
            f'{" loading=\"lazy\"" if lazy else ""} decoding="async"{f" class=\"{c}\"" if c else ""}>')

def vid(rel, cls=""):
    poster = rel[:-4] + ".poster.jpg"
    p = f' poster="assets/{poster}"' if (A / poster).exists() else ""
    return (f'<video src="assets/{rel}"{p} controls{"" if "-sound" in rel else " muted"} playsinline preload="none"'
            f'{f" class=\"{cls}\"" if cls else ""}></video>')

def media(rel, alt="", cls=""):
    return vid(rel, cls) if rel.endswith(".mp4") else img(rel, alt, cls)

def para(t):
    """Paragraph; [FILL IN: ...] drafts become dashed notes."""
    parts = re.split(r"(\[FILL IN:[^\]]*\])", t)
    out = []
    for s in parts:
        s = s.strip()
        if not s:
            continue
        if s.startswith("[FILL IN"):
            if SHOW_DRAFTS:
                out.append(f'<p class="draft">{e(s[1:-1])}</p>')
        else:
            out.append(f"<p>{e(s)}</p>")
    return "".join(out)

def blocks(items):
    """items: list of (LABEL, text) or (LABEL, [award, ...])"""
    out = []
    for label, body in items:
        if isinstance(body, str) and not para(body):
            continue   # block is only an unfinished draft prompt
        out.append(f"<h4>{e(label)}</h4>")
        if isinstance(body, list):
            out.append('<ul class="awards">' + "".join(f"<li>{e(a)}</li>" for a in body) + "</ul>")
        else:
            out.append(para(body))
    return "".join(out)

def mosaic(files, alt):
    if not files:
        return ""
    cells = []
    for i, f in enumerate(files):
        cls = "full wide" if (i == 0 and len(files) % 2 == 1) else ("tall" if f.endswith(".mp4") else "wide")
        cells.append(media(f, alt, cls))
    return '<div class="mosaic">' + "".join(cells) + "</div>"

def st(title, meta="", id_=""):
    i = f' id="{id_}"' if id_ else ""
    m = f'<p class="meta">{e(meta)}</p>' if meta else ""
    return f'<div class="st"{i}><h2>{e(title)}</h2>{m}</div>'

def split(text_html, media_html, flip=False, extra=""):
    return (f'<div class="split{" flip" if flip else ""}"><div class="text">{text_html}</div>'
            f'<div class="media">{media_html}{extra}</div></div>')

def section(inner, id_=""):
    i = f' id="{id_}"' if id_ else ""
    return f'<section class="sec"{i}><div class="wrap">{inner}</div></section>'

def gallery(files, alt):
    return '<div class="gallery">' + "".join(media(f, alt) for f in files) + "</div>"

def banner(file, title, kicker="", back=None, lead="", facts=None):
    """Page header: back link, kicker, big title, lead, optional key facts, then a wide photo."""
    b = f'<a class="back" href="{back[0]}">&larr; {e(back[1])}</a>' if back else ""
    k = f'<p class="kicker">{e(kicker)}</p>' if kicker else ""
    l = f'<p class="lead">{e(lead)}</p>' if lead else ""
    f = ""
    if facts:
        f = '<dl class="facts">' + "".join(f"<div><dt>{e(a)}</dt><dd>{e(v)}</dd></div>" for a, v in facts) + "</dl>"
    pic = f'<div class="wrap"><div class="ph-img">{img(file, "", zoom=False, lazy=False)}</div></div>' if file else ""
    return f'<header class="ph"><div class="wrap">{b}{k}<h1>{e(title)}</h1>{l}{f}</div>{pic}</header>'

def pager(prev=None, nxt=None):
    """Prev / next links at the bottom of a detail page. Each is (href, label, title)."""
    def one(x, cls, arrow_l, arrow_r):
        if not x:
            return "<span></span>"
        return (f'<a class="pg {cls}" href="{x[0]}"><span class="pg-k">{arrow_l}{e(x[1])}{arrow_r}</span>'
                f'<span class="pg-t">{e(x[2])}</span></a>')
    return ('<section class="sec"><div class="wrap"><nav class="pager" aria-label="More">'
            + one(prev, "prev", "&larr; ", "") + one(nxt, "next", "", " &rarr;") + "</nav></div></section>")

def intro(text, sub=""):
    s = f" {e(sub)}" if sub else ""
    return f'<div class="wrap intro"><p>{e(text)}{s}</p></div>'

def overview(role, paras):
    return section(st("Overview") + '<div class="overview">' +
                   "".join(f"<p>{e(p)}</p>" for p in paras) + "</div>")

# Pages already redesigned in the homey style (cream, Fraunces + Figtree). The rest still use the older look.
HOMEY = {"index.html", "experience.html", "projects.html", "phillips-connect.html", "msi.html", "tusd-robotics.html", "tpsf-academy.html",
         "vex.html", "vex-iq.html", "vex-middle-school.html", "vex-high-school.html", "gallery-vex-iq.html", "gallery-middle-school.html",
         "gallery-tipping-point.html", "gallery-spin-up.html", "gallery-over-under.html", "gallery-high-stakes.html",
         "bfr.html", "gallery-bfr.html", "blinkr.html", "wind-turbine.html"}

# ---- homey detail-page helpers
def d_hero(title, sub, lead, chips, photo, back):
    ch = "".join(f"<li>{e(c)}</li>" for c in chips)
    return (f'<section class="d-hero"><div class="wrap"><div>'
            f'<a class="d-back" href="{back[0]}"><span>&larr;</span> {e(back[1])}</a>'
            f'<h1>{e(title)}</h1><p class="d-sub">{e(sub)}</p><p class="d-lead">{e(lead)}</p>'
            f'{f"<ul class=\"d-chips\">{ch}</ul>" if chips else ""}</div>'
            f'<figure class="snap tilt-r" style="--a:{min(1.7, max(1.25, 1 / ratio(photo))):.3f}">{img(photo, title, zoom=False, lazy=False)}</figure></div></section>')

def d_sec(title, inner, last=False, id_="", cls=""):
    return (f'<div class="wrap h-rule" aria-hidden="true"><span></span></div>'
            f'<section class="h-sec{" h-last" if last else ""}"{f" id=\"{id_}\"" if id_ else ""}><div class="wrap">'
            f'<div class="h-head{cls}"><h2>{e(title)}</h2></div>{inner}</div></section>')

def ratio(f):
    with Image.open(A / (f[:-4] + ".poster.jpg" if f.endswith(".mp4") else f)) as im:
        return im.height / im.width

CAPS = {}   # optional photo captions, by file

def d_rows(rows, alt, fit=True):
    """Photos in rows at their own proportions. fit: on desktop the block also matches the height of the
    text beside it, so pick photos whose natural height is already close (within about 10%)."""
    out = ""
    for r in rows:
        r = [r] if isinstance(r, str) else r
        tot = sum(1 / ratio(f) for f in r)
        out += f'<div class="m-row" style="--h:{10 / tot:.3f}">' + "".join(
            (f'<figure class="capd" style="flex:{1 / ratio(f):.4f} 1 0;--a:{1 / ratio(f):.4f}"><div class="cph">{media(f, CAPS[f])}</div><figcaption>{e(CAPS[f])}</figcaption></figure>' if f in CAPS else
             f'<figure style="flex:{1 / ratio(f):.4f} 1 0;--a:{1 / ratio(f):.4f}">{media(f, alt)}</figure>') for f in r) + "</div>"
    return f'<div class="d-media m-rows{" fit" if fit else ""}">{out}</div>'

def d_split(items, rows, alt, flip=False, fit=True, solo=False):
    text = "".join(f'<div class="d-blk"><h3>{e(t)}</h3><p>{e(p)}</p></div>' for t, p in items)
    pics = f'<div class="d-media solo">{media(rows[0], alt)}</div>' if solo else d_rows(rows, alt, fit)
    return f'<div class="d-split{" flip" if flip else ""}"><div class="d-text">{text}</div>{pics}</div>'

def d_pins(title, intro, pins, f, flip=False):
    """A photo with numbered markers and a matching key. pins: (x%, y%, name, text)."""
    dots = "".join(f'<span class="pin" style="left:{x}%;top:{y}%" aria-hidden="true">{n}</span>' for n, (x, y, _, _) in enumerate(pins, 1))
    key = "".join(f"<li><strong>{e(a)}</strong> {e(b)}</li>" for _, _, a, b in pins)
    return (f'<div class="d-split pinned{" flip" if flip else ""}"><div class="d-text"><div class="d-blk"><h3>{e(title)}</h3><p>{e(intro)}</p></div><ol class="pin-key">{key}</ol></div>'
            f'<div class="d-media"><figure class="pin-fig"><div class="cph">{media(f, CAPS.get(f, title))}{dots}</div><figcaption>{e(CAPS.get(f, ""))}</figcaption></figure></div></div>')

def d_strip(items, files):
    """Short text blocks side by side with one full-width row of photos under them."""
    text = "".join(f'<div class="d-blk"><h3>{e(t)}</h3><p>{e(x)}</p></div>' for t, x in items)
    return f'<div class="d-strip"><div class="cols">{text}</div>{d_rows([files], "", False) if files else ""}</div>'

def rows_gallery(files, alt, width=1032, target=300, gap=14):
    """Justified rows: every photo and video shows whole, and each row fills the width exactly."""
    import random
    asp = {f: 1 / ratio(f) for f in files}
    rng, best = random.Random(7), (1e18, None)
    for t in range(1500):
        o = list(files)
        if t:
            rng.shuffle(o)
        cost, cut = [0.0] + [1e18] * len(o), [0] * (len(o) + 1)
        for b in range(1, len(o) + 1):
            for a in range(max(0, b - 4), b - 1):
                h = (width - gap * (b - a - 1)) / sum(asp[f] for f in o[a:b])
                c = cost[a] + (h - target) ** 2
                if c < cost[b]:
                    cost[b], cut[b] = c, a
        moved = sum(abs(k - files.index(f)) for k, f in enumerate(o)) * 60   # stay close to the original order
        first = 0 if not o[0].endswith(".mp4") else 4000                     # open on a photo
        if cost[-1] + moved + first < best[0]:
            rows, b = [], len(o)
            while b:
                rows.insert(0, o[cut[b]:b]); b = cut[b]
            best = (cost[-1] + moved + first, rows)
    return '<div class="g-rows">' + "".join('<div class="g-row">' + "".join(
        f'<figure style="flex:{asp[f]:.4f} 1 0;aspect-ratio:{asp[f]:.4f}">{media(f, alt)}</figure>' for f in r) + "</div>" for r in best[1]) + "</div>"

def d_overview(paras, focus):
    ps = "".join(f"<p>{e(p)}</p>" for p in paras)
    cards = (f'<ul class="d-focus{" two" if len(focus) == 2 else ""}">' + "".join(f"<li><h3>{e(a)}</h3><p>{e(b)}</p></li>" for a, b in focus) + "</ul>") if focus else ""
    return f'<div class="d-over{" one" if len(paras) == 1 else ""}{" solo" if not focus else ""}">{ps}</div>' + cards

def d_pager(prev=None, nxt=None):
    def one(x, cls):
        if not x:
            return "<span></span>"
        arrow_l, arrow_r = ("&larr; ", "") if cls == "prev" else ("", " &rarr;")
        return f'<a class="d-pg {cls}" href="{x[0]}"><span class="k">{arrow_l}{e(x[1])}{arrow_r}</span><span class="t">{e(x[2])}</span></a>'
    return f'<nav class="d-pager" aria-label="More">{one(prev, "prev")}{one(nxt, "next")}</nav>'

NAV = [("index.html#about", "About Me"), ("experience.html", "Experiences"), ("projects.html", "Projects"), ("index.html#hobbies", "Hobbies")]

def page(fname, title, body, section_key, desc):
    links = "".join(
        f'<a href="{h}"{" aria-current=\"page\"" if section_key == t else ""}>{t}</a>' for h, t in NAV)
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<meta name="theme-color" content="#f6f4ef">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%23f6f4ef'/%3E%3Ctext x='32' y='44' font-family='Georgia,serif' font-style='italic' font-size='32' fill='%23161513' text-anchor='middle'%3ERS%3C/text%3E%3C/svg%3E">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Hanken+Grotesk:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&family=Fraunces:opsz,wght,SOFT@9..144,300..700,0..100&family=Figtree:wght@400;500;600&display=swap">
<link rel="stylesheet" href="styles.css?v={VER}">
</head>
<body class="{'home' if fname in HOMEY else ''}">
<header class="nav"><div class="wrap">
  <a class="brand" href="index.html">Rhyan Shah</a>
  <button class="menu" aria-label="Menu" aria-expanded="false"><span></span><span></span></button>
  <nav class="links" aria-label="Main">{links}</nav>
</div></header>
<main>
{body}
</main>
<footer class="foot"><div class="wrap foot-row">
  <span class="foot-c">&copy; 2026 Rhyan Shah</span>
  <nav><a href="index.html#about">About Me</a><a href="experience.html">Experiences</a><a href="projects.html">Projects</a><a href="index.html#hobbies">Hobbies</a></nav>
  <a class="foot-top-link" href="#" onclick="scrollTo({{top:0,behavior:'smooth'}});return false">Back to top &uarr;</a>
</div></footer>
<script src="script.js?v={VER}"></script>
</body>
</html>
"""
    (ROOT / fname).write_text(doc, encoding="utf-8")
    print("wrote", fname)

# ================================================================ HOME
# Hobbies. Drop a photo at assets/life/<slug>.jpg and its tile picks it up on the next build.
# The third field is an optional one-line caption in the user's own words.
LIFE = [
    ("surfing", "Surfing", ""),
    ("basketball", "Basketball", ""),
    ("hiking", "Hiking", ""),
    ("guitar", "Guitar", ""),
    ("food", "Food spots", ""),
]
def life_tile(slug, name, line):
    has = (A / "life" / f"{slug}.jpg").exists()
    if not has:
        return ""
    cap = f"<figcaption>{e(name)}{f' <span>{e(line)}</span>' if line else ''}</figcaption>"
    return f'<figure>{img(f"life/{slug}.jpg", name)}{cap}</figure>'
life_photos = "".join(life_tile(*x) for x in LIFE)
life_words = "".join(f"<li>{e(n)}</li>" for _, n, _ in LIFE)

XP_HOME = [
    ("SpaceX", "Mechanical Engineering Intern", "Summer 2027", "experience/spacex-icon.jpg", None),
    ("Tesla", "Mechanical Design Engineering Intern", "Spring 2027", "experience/tesla-icon.jpg", None),
    ("AEVEX Aerospace", "Aeromechanical Engineering Intern", "Summer 2026", "experience/aevex-icon.jpg", None),
    ("Phillips Connect", "Mechanical Engineering Intern", "Summer 2025", "experience/04.jpg", "phillips-connect.html"),
    ("MSI", "Business Innovation Intern", "Summer 2024", "experience/05.jpg", "msi.html"),
    ("Tustin Unified School District", "Robotics Coach", "2022–2025", "experience/07.jpg", "tusd-robotics.html"),
    ("Tustin Public Schools Foundation", "Lead Robotics Intern", "Summers 2021–2024", "experience/06.jpg", "tpsf-academy.html"),
]
def xp_row(org, role, when, logo, link):
    marks = {"Tesla": ("T", "tesla"), "SpaceX": ("X", "spacex")}
    letter, cls = marks.get(org, (org[0], ""))
    full = " full" if org in ("Tesla", "SpaceX") else ""
    badge = (f'<span class="logo{full}">{img(logo, org + " logo", zoom=False)}</span>' if logo
             else f'<span class="logo mono {cls}" aria-hidden="true">{e(letter)}</span>')
    inner = (f'{badge}<span class="org">{e(org)}</span>'
             f'<span class="role">{e(role)}</span><span class="when">{e(when)}</span>')
    return f'<li><a href="{link}">{inner}</a></li>' if link else f"<li>{inner}</li>"

home = f"""
<section class="h-hero"><div class="wrap">
  <div class="h-intro">
    <h1>Rhyan Shah</h1>
    <p class="h-welcome">Welcome to my website and engineering portfolio!</p>
    <p class="h-links"><a href="{RESUME}" target="_blank" rel="noopener">Resume</a><a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a></p>
  </div>
  <figure class="snap tilt-r">{img("home/02.jpg", "Rhyan in a dark suit and red tie on a garden path", zoom=False, lazy=False)}</figure>
</div></section>

<div class="wrap h-rule" aria-hidden="true"><span></span></div>

<section class="h-sec" id="about"><div class="wrap">
  <div class="h-about">
    <figure class="snap tilt-l">{img("home/01.jpg", "Rhyan smiling with arms crossed on a Berkeley rooftop", zoom=False)}</figure>
    <div class="h-about-text">
      <h2>About me</h2>
      <p class="h-lead">Hi! I’m Rhyan, a mechanical engineering student at UC Berkeley driven by three things:</p>
      <ul class="h-three"><li>Innovation</li><li>Community</li><li>Impact</li></ul>
      <p>I love turning ideas into things I can build, test, and make better, especially alongside people who are just as excited to make a difference.</p>
      <p id="hobbies">Outside of engineering, you’ll find me surfing, playing basketball, hiking, learning something new on guitar, or finding another excuse to try a new food spot!</p>
    </div>
  </div>
</div></section>

<div class="wrap h-rule" aria-hidden="true"><span></span></div>

<section class="h-sec"><div class="wrap">
  <div class="h-head"><h2>Where I’ve been</h2><a href="experience.html">Full timeline <span>&rarr;</span></a></div>
  <ul class="h-xp">{"".join(xp_row(*x) for x in XP_HOME)}</ul>
</div></section>

<div class="wrap h-rule" aria-hidden="true"><span></span></div>

<section class="h-sec h-last" id="work"><div class="wrap">
  <div class="h-head"><h2>Things I’ve worked on</h2><a href="projects.html">See everything <span>&rarr;</span></a></div>
  <div class="h-cards">
    <a class="h-card" href="bfr.html"><div class="img">{img("projects/11.jpg", "Formula SAE dashboard", zoom=False)}</div><div class="body"><p class="note">Berkeley Formula Racing</p><h3>Formula Racecar</h3><p>Designing the dashboard, driver impact defense system, sealed electronics enclosures and shifting system for our Formula SAE car.</p></div></a>
    <a class="h-card" href="vex.html"><div class="img">{img("projects/04.jpg", "VEX competition robot", zoom=False)}</div><div class="body"><p class="note">VEX Robotics</p><h3>Competition Robotics</h3><p>Nine seasons of designing, building, breaking and rebuilding robots, from elementary school through high school.</p></div></a>
    <a class="h-card" href="projects.html"><div class="img">{img("projects/13.jpg", "3D printed horizontal-axis wind turbine", zoom=False)}</div><div class="body"><p class="note">Mechanical design</p><h3>Wind Turbine</h3><p>Designed, simulated and 3D printed. Produced 2.216 W at 4,200 RPM, about 11% above target.</p></div></a>
  </div>
</div></section>
"""
page("index.html", "Rhyan Shah", home, "Home",
     "Rhyan Shah — mechanical engineering student at UC Berkeley. Engineering portfolio, experiences and projects.")

# ================================================================ EXPERIENCES
EXP = [
    ("Summer 2026", "AEVEX Aerospace", "Aeromechanical Engineering Intern",
     "I was one of two mechanical engineers on a jet-powered autonomous aircraft, taking it from early requirements and an outer shape to a design that could actually be manufactured. I owned the fuselage, payload and avionics bays, control surfaces, and engine interfaces. Most of the challenge was packaging: fitting everything in while protecting fuel volume, hitting mass targets, and keeping parts reachable.",
     "experience/aevex-icon.jpg", None, "Tampa, FL"),
    ("Summer 2025", "Phillips Connect", "Mechanical Engineering Intern",
     "I designed IP67 waterproof enclosures and silicone gaskets for telematics units that ride on trucks and trailers. I used NASTRAN simulations from −20 °C to 60 °C to see where the housings deformed, then ran immersion, vacuum, and pressure-decay tests to track down leaks and fix the design.",
     "experience/04.jpg", "phillips-connect.html", "Irvine, CA"),
    ("Summer 2024", "MSI", "Business Innovation Intern",
     "I programmed a 6-axis robotic arm to sort material samples, and designed the layout and emergency-stop system for a cart that moves stone slabs, with six distance sensors watching the front and back. I also built a voice-driven search tool that helps sales reps find products during demos.",
     "experience/05.jpg", "msi.html", "Orange, CA"),
    ("2022–2025", "Tustin Unified School District", "Robotics Coach",
     "I coached VEX teams on C++, PID control, autonomous routines, and CAD, from Title I schools building their first robot to World Championship qualifiers. I also helped run about 14 tournaments with 35+ teams each, as head referee, referee, head judge, and judge.",
     "experience/07.jpg", "tusd-robotics.html", "Tustin, CA"),
    ("Summers 2021–2024", "Tustin Public Schools Foundation", "Lead Robotics Intern",
     "I spent four summers teaching hands-on robotics across three class levels, from VEX IQ up to competition-ready VRC robots. As lead, I planned lessons, ran the daily mentor meetings, and coordinated about 50 mentors and instructors.",
     "experience/06.jpg", "tpsf-academy.html", "Tustin, CA"),
]
def x_logo(org, logo):
    full = " full" if org in ("Tesla", "SpaceX") else ""
    return f'<span class="x-logo{full}">{img(logo, org + " logo", zoom=False)}</span>'

items = "".join(
    f'<li><div class="x-c"><div class="x-h">{x_logo(org, logo)}'
    f'<div class="x-or"><h3 class="org">{e(org)}</h3><span class="role">{e(role)}</span></div>'
    f'<div class="x-wl"><span class="when">{e(when)}</span>{f"<span class=\"loc\">{e(loc)}</span>" if loc else ""}</div></div>'
    f'{f"<p>{e(txt)}</p>" if txt else ""}'
    f'{f"<a class=\"x-more\" href=\"{link}\">Read more <span>&rarr;</span></a>" if link else ""}</div></li>'
    for when, org, role, txt, logo, link, loc in EXP)
LEAD = [
    ("Aug 2025 – present", "Berkeley Formula Racing", "Lead Mechanical Engineer, Electrical Subteam",
     "Lead mechanical design and integration of the electrical subsystem on our combustion Formula SAE car: the dashboard, driver impact defense system, electrical enclosures, mounting, harness routing and sensors.",
     "bfr.html", "Project page"),
    ("Jun 2021 – May 2025", "Beckman Competitive Robotics", "Captain",
     "Captain and technical lead of a 48-member, six-team VEX program, directing mechanical, electrical and software work and keeping the program ranked in California’s top five.",
     "vex.html", "Project page"),
]
lead_html = '<div class="x-lead">' + "".join(
    f'<a class="x-card x-link" href="{h}"><p class="x-meta"><span class="when">{e(w)}</span></p><h3>{e(o)}</h3><p class="role">{e(r)}</p><p>{e(t)}</p><span class="x-more">{e(cta)} <span>&rarr;</span></span></a>'
    for w, o, r, t, h, cta in LEAD) + "</div>"
HONORS = [
    ("Formula SAE Michigan 2026", "10th place overall, with Berkeley Formula Racing"),
    ("VEX Robotics World Championship", "Build Award"),
    ("U.S. House of Representatives", "Congressional Recognition for Robotics"),
    ("VEX Robotics World Championship", "Four-time qualifier"),
    ("Google", "Community Award for Robotics"),
    ("Dr. Joseph Watson Award", "STEM Leadership"),
]
RULE = '<div class="wrap h-rule" aria-hidden="true"><span></span></div>'
def x_sec(title, inner, last=False):
    return (f'{RULE}<section class="h-sec{" h-last" if last else ""}"><div class="wrap">'
            f'<div class="h-head"><h2>{e(title)}</h2></div>{inner}</div></section>')
body = (f'''<section class="x-hero"><div class="wrap">
  <div><h1>Experiences</h1><p>Here are some of the places I’ve had the pleasure of pursuing my passion for engineering.</p></div>
  <figure class="snap tilt-r">{img("experience/02.jpg", "Engineering lab benches", zoom=False, lazy=False)}</figure>
</div></section>''' +
        x_sec("Work", f'<ol class="x-tl">{items}</ol>', last=True))
page("experience.html", "Experiences — Rhyan Shah", body, "Experiences",
     "Rhyan Shah's engineering experience: AEVEX Aerospace, Phillips Connect, MSI, and robotics coaching.")

BACK_EXP = ("experience.html", "All experiences")

# ---------------------------------------------------------------- Phillips Connect
PH_FOCUS = [
    ("Mechanical Design", "Enclosure components, assemblies, detailed part design, and manufacturing drawings"),
    ("Structural Analysis", "NASTRAN stress and deformation under fastener load, from −20 °C to 60 °C"),
    ("Environmental Validation", "Immersion, vacuum, and pressure-decay testing to find and localize microleaks"),
]
ph_over = ('<div class="d-over">'
    "<p>I worked on the enclosures and seals for Phillips Connect’s telematics hardware, the units that ride on trucks and trailers: the Megatron, SolarNet, Cyclops, and door sensor.</p>"
    "<p>My summer moved between three things: production CAD and drawings in Inventor, NASTRAN simulations from −20 °C to 60 °C, and IP67 leak testing. Each one fed the others.</p></div>"
    '<ul class="d-focus">' + "".join(f"<li><h3>{e(a)}</h3><p>{e(b)}</p></li>" for a, b in PH_FOCUS) + "</ul>")
body = (d_hero("Phillips Connect", "Mechanical Engineering Intern · Summer 2025 · Irvine, CA",
               "Enclosures and seals for telematics hardware that rides on trucks and trailers.",
               ["Autodesk Inventor", "NASTRAN", "IP67 sealing"], "phillips/02.jpg", BACK_EXP) +
    d_sec("Overview", ph_over) +
    d_sec("Mechanical Design", d_split([
        ("The CAD", "I built and maintained production CAD in Autodesk Inventor for several products, including the full Megatron assembly: part models, assemblies, and the manufacturing, assembly, and purchasing drawings. Fit issues and test results went back in as revisions, so the CAD matched the real hardware."),
        ("The Seal", "I designed the enclosure architecture, gasket geometry, and fastening features around IP67. The goal was even compression all the way around, since a seal is only as good as its weakest spot. I also worked with silicone directly, making gaskets in-house and testing them in real assemblies."),
        ("The Builds", "I machined test fixtures, retrofitted PCBs to compare spacing and wiring, and assembled units end to end. That led to changes in component spacing, wire routing, and ease of installation. I also made the rendered visuals and installation documents, and built the setups used to test camera accuracy across different units and distances.")],
        ["phillips/14.jpg", ["phillips/16.jpg", "phillips/04.jpg"]], "Phillips Connect CAD and drawings")) +
    d_sec("Structural Analysis", d_split([
        ("The Setup", "I used Autodesk NASTRAN to check enclosure stiffness, fastener loading, and deformation in the housings and gasket interfaces, under fastener preload and thermal expansion from −20 °C to 60 °C. Those units live outside on trailers, so the seal has to hold in freezing cold and summer heat."),
        ("What I Looked For", "Stress concentrations around the screws, and spots where the housing deformed enough to compress the gasket unevenly. An uneven gasket is where a leak starts."),
        ("What Changed", "The results drove adjustments to wall thickness, fillet geometry, and the features near the fasteners. I then checked the regions flagged in simulation against physical assemblies and environmental tests, to see if they lined up with the fit and sealing issues we were seeing.")],
        ["phillips/06.jpg", "phillips/07.jpg"], "NASTRAN simulation results", flip=True, fit=False)) +
    d_sec("Environmental Validation", d_split([
        ("The Tests", "I ran 30-minute water-dunk tests and vacuum tests on the Megatron, SolarNet, Cyclops, and door sensor to check IP67 sealing under both immersion and a pressure difference. Pressure-decay data and visual inspection caught microleaks that the dunk tests missed."),
        ("The Fixes", "I matched each leak against the enclosure geometry, fastener placement, and deformation from the NASTRAN results. Assemblies were then reworked and retested to prove out changes to the gasket geometry, housing stiffness, and interface features, until sealing stayed consistent across temperature cycling and assembly variation.")],
        [["phillips/18.jpg", "phillips/19.mp4"]], "Validation testing")) +
    d_sec("Media Gallery", rows_gallery(["phillips/09.jpg", "phillips/12.jpg", "phillips/03.jpg", "phillips/08.jpg", "phillips/05.jpg", "phillips/11.jpg", "phillips/10.jpg", "phillips/17.jpg"], "Phillips Connect") +
        d_pager(("experience.html", "All experiences", "Experiences"), ("msi.html", "Next experience", "MSI")), last=True))
page("phillips-connect.html", "Phillips Connect — Rhyan Shah", body, "Experiences",
     "Mechanical engineering internship at Phillips Connect: IP67 enclosures, NASTRAN analysis and leak testing.")

# ---------------------------------------------------------------- MSI
body = (d_hero("MSI", "Business Innovation Intern · Summer 2024 · Orange, CA",
               "Software and hardware: a sample-sorting robot arm, a voice-driven product finder, and a slab delivery cart.",
               ["Robot arm programming", "Voice search tool", "Cart design"], "msi/02.jpg", BACK_EXP) +
    d_sec("Overview", d_overview([
        "At MSI, I split my time between software and hardware: programming a 6-axis robot arm to sort samples, building a voice-driven tool for product demos, and designing a cart to move stone slabs."], [
        ("Sample Sorting Robot", "Programming a 6-axis arm to move material samples into bins"),
        ("Product Visualizer", "A voice-driven tool that helps sales reps find products during demos"),
        ("Slab Delivery Cart", "Layout, drive selection, and a six-sensor emergency stop for a cart that moves stone slabs")])) +
    d_sec("Sample Sorting Robot", d_split([
        ("The Job", "I programmed a 6-axis robotic arm to pick up material samples from one position and place them into designated bins, replacing manual sample handling."),
        ("The Program", "I defined the work coordinates, set joint paths that kept the arm clear of everything around it, and tuned the motion sequences. Then I tested it over repeated cycles and different sample positions, adjusting the program to improve repeatability and cut out unnecessary motion.")],
        [["msi/10.jpg", "msi/07.mp4"]], "Sample sorting robot", fit=False)) +
    d_sec("Product Visualizer", d_split([
        ("Voice Search", "At trade shows and in-person demos, sales reps needed to get from a conversation to a product quickly. I built a lightweight program that takes a customer’s spoken request, like a color, finish, or application, and returns a short list of matching stone products instead of sending them through menus."),
        ("QR Codes", "I also explored linking individual products to MSI’s existing web visualizer through QR codes. Scanning a sample would pull that product up in a room scene right away, with no manual search on the website.")],
        ["msi/04.mp4"], "Product visualizer demo", flip=True, solo=True)) +
    d_sec("Slab Delivery Cart", d_split([
        ("The Design", "I laid out a cart for moving stone slabs through showrooms and work areas, then sourced and compared the components it would need."),
        ("The Controls", "I drew the system schematics for motion control and emergency stop, built around stability, predictable motion, and stopping safely in tight spaces. The emergency stop uses six distance sensors, three in front and three in back, wired into the motor drive so that any one of them can stop the cart."),
        ("Where It Landed", "It never became a production prototype, but it gave the project a clear design direction and surfaced the real limits on components, packaging, and safety before fabrication.")],
        ["msi/08.jpg"], "Slab cart emergency-stop schematic", fit=False)) +
    d_sec("Media Gallery", rows_gallery(["msi/03.jpg", "msi/09.mp4", "msi/11.jpg", "msi/12.mp4"], "MSI") +
        d_pager(("phillips-connect.html", "Previous", "Phillips Connect"), ("tusd-robotics.html", "Next experience", "TUSD Robotics")), last=True))
page("msi.html", "MSI — Rhyan Shah", body, "Experiences",
     "Business innovation internship at MSI: robotic sample sorting, a voice product finder, and a slab delivery cart.")

# ---------------------------------------------------------------- TUSD
body = (d_hero("TUSD Robotics", "Robotics Coach · 2022–2025 · Tustin Unified School District",
               "Coaching elementary and middle school VEX teams in design, programming, and competition strategy, and helping run the district’s tournaments.",
               ["VEX Robotics", "C++ & PID control", "About 14 tournaments", "35+ teams per event"], "tusd/02.jpg", BACK_EXP) +
    d_sec("Overview", d_overview([
        "For three years, I coached VEX robotics teams across the Tustin Unified School District, including Heideman Elementary, Hicks Canyon Elementary, Utt Middle School, and Orchard Hills Middle School. I worked with students on mechanical design, CAD, and programming, and helped organize and officiate the tournaments they competed in."], [
        ("New Programs", "At Title I schools launching robotics for the first time, I taught the fundamentals: basic engineering concepts, a clear design process, and beginner programming."),
        ("Experienced Teams", "With teams already competing at the World Championship level, I focused on refining mechanisms, debugging code, and preparing for high-level matches.")])) +
    d_sec("Technical Mentorship", d_split([
        ("Mechanical Design", "I guided teams through the full build cycle, from defining the problem to prototyping, assembly, and testing. I helped with machining and robot assembly, and introduced CAD in Inventor, Fusion 360, and SolidWorks as their designs called for it."),
        ("Programming & Controls", "I coached teams in C++, PID control, and autonomous routines. We debugged code together and tuned the control logic until the robot performed reliably enough for matches."),
        ("Documentation & Judging", "I taught students to keep an engineering notebook, record the reasoning behind each design decision, and present their work clearly in judged interviews.")],
        ["tusd/10.jpg"], "Coaching robotics students", fit=False)) +
    d_sec("Program & Event Leadership", d_split([
        ("Running Tournaments", "I helped organize about 14 VEX tournaments with more than 35 teams each, serving as head referee, referee, head judge, and judge. I also managed schedules and volunteers, helped with setup and teardown, and resolved rule disputes."),
        ("Curriculum", "I wrote and taught lessons on STEM fundamentals, the engineering design process, and teamwork, adapting each one to the students’ grade and experience level.")],
        ["tusd/06.jpg"], "VEX tournaments", flip=True)) +
    d_sec("Media Gallery", rows_gallery(["tusd/08.jpg", "tusd/07.jpg", "tusd/11.jpg", "tusd/12.jpg", "tusd/09.jpg", "tusd/04.jpg", "tusd/05.jpg", "tusd/03.jpg"], "TUSD Robotics") +
        d_pager(("msi.html", "Previous", "MSI"), ("tpsf-academy.html", "Next experience", "TPSF Academy")), last=True))
page("tusd-robotics.html", "TUSD Robotics — Rhyan Shah", body, "Experiences",
     "Robotics coach for Tustin Unified School District: mentoring VEX teams and running tournaments.")

# ---------------------------------------------------------------- TPSF
body = (d_hero("TPSF Academy", "Lead Robotics Intern · Summers 2021–2024 · Tustin Public Schools Foundation",
               "Four summers teaching robotics to elementary and middle school students, and helping coordinate about 50 mentors and instructors.",
               ["VEX IQ & VRC", "About 50 mentors", "Three class levels"], "tpsf/15.jpg", BACK_EXP) +
    d_sec("Overview", d_overview([
        "TPSF Summer Academy is an enrichment program run by the nonprofit that supports Tustin’s public schools. I taught robotics there for four summers, and for many students it was their first experience with engineering. I started out teaching classes, and by my final summer I was helping coordinate the entire robotics program."], [])) +
    d_sec("Program and Instruction", d_split([
        ("Robotics 1", "The youngest students designed and built VEX IQ robots to play a past competition game, learning basic mechanical systems, teamwork, and how to improve a design between runs."),
        ("Robotics 1.5", "This class introduced the larger VEX Robotics Competition (VRC) platform through challenges like cone stacking and robot soccer. Students learned drivetrain control, mechanisms, and match strategy."),
        ("Robotics 2.0", "Middle schoolers went through the full engineering design cycle to build a competition-ready VRC robot, then tested it in a scrimmage before the new season."),
        ("My Role", "I taught across all three levels, adapting my instruction to each group’s experience and project.")],
        ["tpsf/13.mp4", "tpsf/14.mp4"], "Robotics classes")) +
    d_sec("Mentor Coordination & Leadership", d_split([
        ("Lead Mentor", "I served as lead robotics student mentor in my final summer and part of the one before, coordinating classes and keeping about 50 mentors and instructors aligned."),
        ("Daily Planning", "Each morning I led a planning session to review goals, lesson plans, and any issues from the day before. I also helped plan the curriculum for the four-week and two-week programs."),
        ("In the Classroom", "During class I moved between rooms, checking in with instructors, helping with robot builds, troubleshooting code, and tracking down parts and tools."),
        ("Point of Contact", "I was the main contact for administrators, teachers, mentors, and students, and led tours for guests and district representatives.")],
        ["tpsf/03.jpg", "tpsf/04.jpg"], "TPSF Summer Academy", flip=True, fit=False)) +
    d_sec("Media Gallery", rows_gallery(["tpsf/05.jpg", "tpsf/10.mp4", "tpsf/06.jpg", "tpsf/07.jpg", "tpsf/09.jpg", "tpsf/08.jpg", "tpsf/11.jpg", "tpsf/12.mp4"], "TPSF Summer Academy") +
        d_pager(("tusd-robotics.html", "Previous", "TUSD Robotics"), ("projects.html", "Up next", "Projects")), last=True))
page("tpsf-academy.html", "TPSF Academy — Rhyan Shah", body, "Experiences",
     "Lead robotics intern at TPSF Summer Academy: teaching robotics and coordinating about 50 mentors.")

# ================================================================ PROJECTS
TILES = [
    # every card is the same size; listed in order of importance
    ("Berkeley Formula Racing", "Formula SAE · 2025–present", "Dashboard, driver impact defense system, sealed electronics enclosures, and shifting system work for our combustion race car.", "projects/11.jpg", "bfr.html"),
    ("VEX Robotics", "Robotics · 2016–2025", "Nine seasons, from VEX IQ in elementary school to leading my high school program.", "projects/04.jpg", "vex.html"),
    ("Blinkr", "Smart helmet · 2026", "A helmet and handlebar remote that give scooter, bike, and skateboard riders turn signals and a warning when something is close behind.", "blinkr/01.jpg", "blinkr.html"),
    ("Horizontal-Axis Wind Turbine", "Mechanical design · 2026", "Designed, simulated and 3D printed. Produced 2.216 W at 4,200 RPM, about 11% above target.", "projects/13.jpg", "wind-turbine.html"),
    ("WatchH2O", "Founder · 2024–2025", "A clip-on sink device that gives real-time water-use feedback, with ESP32 firmware written in C++.", "projects/07.jpg", None),
    ("Irvine CubeSat", "Aerospace", "Hands-on work building a small satellite.", "projects/09.jpg", None),
    ("StudyBot", "Software", "A Discord bot that makes studying easier.", "projects/14.jpg", None),
    ("Online Attendance Tracker", "Software", "A simple way for students to check attendance.", "projects/15.jpg", None),
]
def tile(t, tag, s, f, link):
    shot = " shot" if f in ("projects/14.jpg", "projects/15.jpg") else ""   # screenshots: show whole, don't crop
    foot = '<span class="x-more">Read more <span>&rarr;</span></span>' if link else '<span class="p-wip">Write-up in progress</span>'
    inner = (f'<div class="img{shot}">{img(f, t, zoom=False)}</div><div class="body"><p class="note">{e(tag)}</p>'
             f'<h2>{e(t)}</h2><p class="txt">{e(s)}</p>{foot}</div>')
    return f'<a class="h-card" href="{link}">{inner}</a>' if link else f'<div class="h-card still">{inner}</div>'
body = (f'''<section class="x-hero"><div class="wrap">
  <div><h1>Projects</h1><p>Here are some of the engineering projects that I have worked on and developed.</p></div>
  <figure class="snap tilt-r">{img("projects/02.jpg", "Berkeley Formula Racing car on track", zoom=False, lazy=False)}</figure>
</div></section>''' +
        f'{RULE}<section class="h-sec h-last"><div class="wrap"><div class="p-cards">' + "".join(tile(*t) for t in TILES) + "</div></div></section>")
page("projects.html", "Projects — Rhyan Shah", body, "Projects",
     "Engineering projects by Rhyan Shah: VEX Robotics, Berkeley Formula Racing, wind turbine, CubeSat and more.")

BACK_PROJ = ("projects.html", "All projects")
BACK_VEX = ("vex.html", "VEX Robotics")

# ---------------------------------------------------------------- VEX helpers
def slugify(n):
    return re.sub(r"[^a-z]+", "-", n.lower()).strip("-")

def d_season(name, meta, intro_, items, awards, files, gal=None, flip=False, duo=False):
    """files: photo rows for d_rows. duo: one tall photo with two clips stacked beside it."""
    text = f'<p class="s-meta">{e(meta)}</p><p class="s-intro">{e(intro_)}</p>'
    text += "".join(f'<div class="d-blk"><h3>{e(t)}</h3><p>{e(p)}</p></div>' for t, p in items)
    if awards:
        text += '<div class="d-blk"><h3>Awards</h3><ul class="s-awards">' + "".join(f"<li>{e(a)}</li>" for a in awards) + "</ul></div>"
    if gal:
        text += f'<p class="s-more"><a class="d-link" href="{gal}">Photos &amp; videos <span>&rarr;</span></a></p>'
    alt = name + " season"
    pics = ('<div class="d-media duo">' + "".join(media(f, alt) for f in files) + "</div>") if duo else d_rows(files, alt)
    return d_sec(name, f'<div class="d-split{" flip" if flip else ""}"><div class="d-text">{text}</div>{pics}</div>', id_=slugify(name))

def d_era(title, meta, paras, rows, link, seasons, flip=False, fit=False):
    ps = "".join(f"<p>{e(p)}</p>" for p in paras)
    pills = "".join(f'<a class="d-link" href="{link}#{slugify(n)}">{e(n)} <span>&rarr;</span></a>' for n in seasons)
    return d_sec(title, f'<div class="d-split{" flip" if flip else ""}"><div class="d-text d-era"><p class="s-meta">{e(meta)}</p>{ps}'
                 f'<div class="d-links">{pills}</div></div>{d_rows(rows, title, fit)}</div>')

# ---------------------------------------------------------------- VEX overview
body = (d_hero("VEX Robotics", "Competitive robotics · 2016–2025",
               "Nine seasons of competition robots, from simple builds in elementary school to leading design, development, and strategy as team captain.",
               ["Fusion 360", "C++ & PROS", "PID & odometry", "Team captain"], "vex/05.jpg", BACK_PROJ) +
    d_sec("Overview", d_overview([
        "I have been involved in competitive robotics since elementary school. Over nine seasons, my role grew from learning the fundamentals of building and programming to leading design, development, and strategy.",
        "Each season built on the last. I moved from basic mechanisms to CAD, fabrication, and C++ programming, and later to custom PID control, odometry, and autonomous routines."], [])) +
    d_era("VEX IQ", "2016–2019 · Fourth to sixth grade", [
        "I was introduced to robotics through VEX IQ in elementary school. Early on, the focus was on building simple robots that worked and preparing for local competitions.",
        "Qualifying for the VEX World Championship in my second year shifted my perspective. I went from simply building a robot to thinking critically about design decisions, iteration, and strategy."],
        ["g-iq/15.jpg"], "vex-iq.html", ["Crossover", "Ringmaster", "Next Level"]) +
    d_era("Middle School", "2019–2021 · Seventh to eighth grade", [
        "The VEX Robotics Competition brought larger, faster, and more mechanically demanding robots, and closer coordination between design, programming, and driving.",
        "I became involved in the full development process: drivetrain design, mechanism iteration, fabrication, and early programming. Testing and match results began to drive our designs, with more attention to reliability, cycle efficiency, and consistency."],
        ["vex/06.jpg"], "vex-middle-school.html", ["Tower Takeover", "Change Up"], flip=True) +
    d_era("High School", "2021–2025 · Ninth to twelfth grade", [
        "By high school, the focus had shifted to developing a full robot over an entire season. I worked across the full design-build-test cycle, including CAD in Fusion 360, fabrication, assembly, and programming in C++.",
        "My programming expanded into custom PID control, real-time odometry, and autonomous routines, while driver feedback, testing data, and match results kept improving the mechanical systems.",
        "In my final two years, I served as team captain, coordinating design reviews and timelines, supporting technical development across our teams, and guiding competition strategy."],
        ["vex/04.jpg", ["g-hs/10.jpg", "g-su/08.jpg"]], "vex-high-school.html", ["Tipping Point", "Spin Up", "Over Under", "High Stakes"], fit=True))
body += '<section class="h-sec h-last d-end"><div class="wrap">' + d_pager(("projects.html", "All projects", "Projects"), ("vex-iq.html", "Start with", "VEX IQ")) + "</div></section>"
page("vex.html", "VEX Robotics — Rhyan Shah", body, "Projects",
     "Nine seasons of competitive VEX robotics, from VEX IQ to high school team captain.")

def d_end(prev, nxt):
    return '<section class="h-sec h-last d-end"><div class="wrap">' + d_pager(prev, nxt) + "</div></section>"

# ---------------------------------------------------------------- VEX IQ
body = (d_hero("VEX IQ", "2016–2019 · Fourth to sixth grade",
               "Three seasons of learning to design, build, drive, and program competition robots.",
               ["Crossover", "Ringmaster", "Next Level", "World Championship qualifier"], "vex-iq/04.jpg", BACK_VEX) +
    d_sec("Overview", d_overview([
        "VEX IQ was my first real taste of engineering. I started in elementary school, building simple robots with my teammates and figuring things out as we went. It’s where I first learned the design process: come up with an idea, build it, watch it fail, and try again. I’ve been building things ever since."], [])) +
    d_season("Crossover", "2016–2017 · Hicks Canyon Robotics Team",
        "My introduction to robotics, in fourth grade. As a first-year team, we focused on learning how the VEX program worked.",
        [("The Game", "Robots moved hexballs across the field, placed them in low and raised goals, and balanced on a bridge at the end of the match."),
         ("The Robot", "A simple clawbot with a four-motor chassis, a claw, and a lift. We ran the same robot the whole season."),
         ("My Role", "Builder and driver. I learned how the parts go together and what it takes to pilot a robot in competition.")], None,
        ["vex-iq/05.jpg", ["vex-iq/07.jpg", "g-iq/07.jpg"]], "gallery-vex-iq.html") +
    d_season("Ringmaster", "2017–2018 · Second season",
        "The year we qualified for Worlds. Seeing teams from all over the world solve the same problem was eye-opening, and it fueled my passion for engineering even more.",
        [("The Game", "Robots scored colored rings on the floor and on posts."),
         ("The Robot", "An intake robot, the go-to design that season. It collected rings onto a stick, then reversed to place them on the posts."),
         ("My Role", "Builder and programmer. It was our first year programming, starting with VEX block code, and our first year iterating on a robot: finding what limited it, then designing around that."),],
        ["Excellence Award, TUSD Regionals", "Build Award, State Championship"],
        ["vex-iq/12.jpg", ["vex-iq/11.jpg", "vex-iq/13.jpg"]], "gallery-vex-iq.html", flip=True) +
    d_season("Next Level", "2018–2019 · Private team",
        "Our school didn’t offer VEX IQ in sixth grade, so we formed our own private team. We had too much love for the game to stop.",
        [("The Game", "Robots moved hubs into building zones, stacked them, and hung from a bar at the end of the match."),
         ("The Robot", "It pushed four hubs at a time with a fifth in its two-bar lift, stacked them efficiently, and then hung from the bar."),
         ("My Role", "Primary builder and programmer. I spent much of the season iterating on the build, and we set up multiple programs to run in sequence for autonomous skills.")],
        ["2x Excellence Award, Regionals", "Tournament Champions, Regionals", "Robot Skills Champions, State Championship"],
        ["vex-iq/10.jpg", "vex-iq/08.jpg"], "gallery-vex-iq.html") +
    d_end(("vex.html", "Overview", "VEX Robotics"), ("vex-middle-school.html", "Next era", "Middle School")))
page("vex-iq.html", "VEX IQ — Rhyan Shah", body, "Projects", "Three seasons of VEX IQ robotics: Crossover, Ringmaster and Next Level.")

# ---------------------------------------------------------------- Middle school
body = (d_hero("Middle School", "2019–2021 · Seventh to eighth grade",
               "Moving from plastic to metal: two seasons in the VEX Robotics Competition.",
               ["Tower Takeover", "Change Up", "Fabrication", "CAD"], "vex-ms/06.jpg", BACK_VEX) +
    d_sec("Overview", d_overview([
        "In seventh and eighth grade, we moved up from VEX IQ to the VEX Robotics Competition (VRC). This is where I learned iterative engineering: making mistakes, learning from them, and building on them to improve the robot throughout the entire season."], [])) +
    d_season("Tower Takeover", "2019–2020 · Seventh grade",
        "My first year in VRC, and my first time working with metal instead of plastic. I learned a lot about manufacturing, since we could now cut and customize our own parts.",
        [("The Game", "Robots scored cubes in goal zones and placed them in towers to raise the value of each color."),
         ("The Robot", "A tray bot. It took in cubes, then tilted its tray vertical to set down the stack. A two-bar lift arm scored in the towers."),
         ("My Role", "Mainly building and strategy. I used the year to learn from the people around me: how to design, how to build, and how to play a 2v2 game.")],
        ["Tournament Champions, TUSD Regionals", "Tournament Finalists, San Diego Regionals", "Think Award, San Diego Regionals", "Amaze Award, Damien Regionals"],
        ["vex-ms/05.jpg", ["vex-ms/07.jpg", "g-ms/14.jpg"]], "gallery-middle-school.html") +
    d_season("Change Up", "2020–2021 · Eighth grade",
        "We didn’t compete this year because of COVID, but we kept designing and developing our own robots.",
        [("The Game", "Robots scored balls into nine goals and connected rows of them."),
         ("My Role", "Mostly CAD. Only a few of us could be there in person to build, so CAD was how the team kept communicating and designing together.")], None,
        ["vex-ms/10.jpg", "vex-ms/08.mp4", "vex-ms/09.mp4"], None, flip=True, duo=True) +
    d_end(("vex-iq.html", "Previous era", "VEX IQ"), ("vex-high-school.html", "Next era", "High School")))
page("vex-middle-school.html", "Middle School Robotics — Rhyan Shah", body, "Projects", "Middle school VEX Robotics Competition seasons: Tower Takeover and Change Up.")

# ---------------------------------------------------------------- High school
body = (d_hero("High School", "2021–2025 · Ninth to twelfth grade",
               "Four seasons of full robot development, and two years as team captain.",
               ["Fusion 360", "C++ & PROS", "PID control", "48 members, six teams"], "g-hs/15.jpg", BACK_VEX) +
    d_sec("Overview", d_overview([
        "In high school, robotics shifted from individual mechanisms to developing a full robot over an entire season. I worked through the whole design, build, and test cycle, and later helped lead the program as captain."], [
        ("Mechanical Design", "Chassis, intakes, flywheels, lifts, and pneumatics, designed in Fusion 360 within strict size limits"),
        ("Programming", "C++ in PROS: custom PID control, real-time odometry, and autonomous routines"),
        ("Leadership", "Captain of 48 members across six teams: design reviews, strategy, and mentorship")])) +
    d_season("Tipping Point", "2021–2022 · Ninth grade · Team 2496J",
        "Our first year back after COVID, and my introduction to high school VRC and its level of competition.",
        [("The Game", "Robots moved mobile goals, scored rings on them, and elevated on platforms at the end of the match."),
         ("The Robot", "It started with a double reverse four-bar lift (DR4B), then became a dual-sided intake robot that held up to three mobile goals at a time."),
         ("My Role", "Building. It was also my introduction to programming in PROS and how much control it gives you over the robot.")],
        ["Build Award, World Championship", "Tournament Semifinalists, World Championship", "Build Award, State Championship", "Excellence Award, Regionals", "2x Design Award, Regionals"],
        ["vex-hs/07.jpg", "vex-hs/06.jpg"], "gallery-tipping-point.html") +
    d_season("Spin Up", "2022–2023 · Tenth grade",
        "The season I took on the programming side.",
        [("The Game", "Robots shot discs into high goals, spun rollers to their color, and covered field tiles at the end of the match."),
         ("The Robot", "We started with a standard flywheel, then experimented with punchers and other ideas throughout the season."),
         ("My Role", "I took on more of the programming, learning PROS and tuning PID. I also tested new shooter designs, including flywheels and catapults.")],
        ["Create Award, World Championship", "2x Tournament Champions, Regionals"],
        ["vex-hs/08.jpg", ["vex-hs/09.jpg", "vex-hs/10.mp4"]], "gallery-spin-up.html", flip=True) +
    d_season("Over Under", "2023–2024 · Eleventh grade",
        "My first year as captain.",
        [("The Game", "Robots scored triballs in goals and offensive zones, then elevated at the end of the match."),
         ("The Robot", "Built around match loading, it was one of the top-performing robots in California. We kept iterating on it throughout the season."),
         ("My Role", "As captain, I helped lead six teams through design reviews, competition strategy, and mentorship. On our own robot, I designed mechanisms in Fusion 360, helped build and rebuild them, and programmed six autonomous routes with PID control.")],
        ["Amaze Award, State Championship", "2x Design Award, Regionals"],
        ["vex-hs/03.jpg", ["vex-hs/04.jpg", "vex-hs/05.jpg"]], "gallery-over-under.html") +
    d_season("High Stakes", "2024–2025 · Twelfth grade",
        "My last year in VEX, so I focused on mentoring newer members and setting the program up for future years.",
        [("The Game", "Robots scored rings on stakes, placed mobile goals, and climbed a ladder at the end of the match."),
         ("The Robot", "Designed for speed and accuracy, it scored rings on high stakes and mobile goals, with strong goal possession."),
         ("My Role", "As captain, I helped lead 48 members across six teams. On our robot, we developed more than six autonomous routes in PROS, with control loops on the two-bar lifts and chassis, and PID tuned to under a degree of error.")],
        ["Excellence Award, Regionals", "Judges Award, Regionals", "Innovate Award, Regionals"],
        ["vex-hs/11.jpg", ["vex-hs/12.jpg", "vex-hs/13.jpg"], "g-hs/17.jpg"], "gallery-high-stakes.html", flip=True) +
    d_end(("vex-middle-school.html", "Previous era", "Middle School"), ("projects.html", "Up next", "All projects")))
page("vex-high-school.html", "High School Robotics — Rhyan Shah", body, "Projects", "High school VEX seasons: Tipping Point, Spin Up, Over Under and High Stakes.")

# ---------------------------------------------------------------- galleries
def amap_files(slug):
    import json
    m = json.loads((A / "_map.json").read_text(encoding="utf-8"))[slug]
    banners = {it["f"] for it in m if it["w"] > 1300}
    seen, out = set(), []
    for it in m:
        if it["f"] in banners or it["src"] in seen:
            continue
        seen.add(it["src"]); out.append(it["f"])
    return out

def g_range(slug, a, b):
    return [next(f for f in (f"{slug}/{n:02d}.jpg", f"{slug}/{n:02d}.mp4") if (A / f).exists()) for n in range(a, b + 1)]

def robot_team(slug):
    return [("The Robot", "", g_range(slug, 3, 10)), ("The Team", "", g_range(slug, 11, 18))]

# Sections follow the original Canva galleries: VEX IQ by season, each high school year by robot and team.
GALS = [
    ("gallery-vex-iq.html", "VEX IQ", "Robots, matches, and team moments from all three VEX IQ seasons.", ("vex-iq.html", "VEX IQ"), [
        ("Crossover", "2016–2017 · Fourth grade", ["vex-iq/06.jpg"] + g_range("g-iq", 5, 12)),
        ("Ringmaster", "2017–2018 · Fifth grade", g_range("g-iq", 13, 20)),
        ("Next Level", "2018–2019 · Sixth grade", g_range("g-iq", 21, 28) + ["vex-iq/09.jpg"])]),
    ("gallery-middle-school.html", "Middle School", "Robots, matches, and team moments from seventh grade.", ("vex-middle-school.html", "Middle School"), [
        ("Tower Takeover", "2019–2020 · Seventh grade", g_range("g-ms", 7, 14) + ["vex-ms/06.jpg"])]),
    ("gallery-tipping-point.html", "Tipping Point", "Robots and team moments from ninth grade.", ("vex-high-school.html#tipping-point", "High School"), robot_team("g-tp")),
    ("gallery-spin-up.html", "Spin Up", "Robots and team moments from tenth grade.", ("vex-high-school.html#spin-up", "High School"), robot_team("g-su")),
    ("gallery-over-under.html", "Over Under", "Robots and team moments from eleventh grade.", ("vex-high-school.html#over-under", "High School"), robot_team("g-ou")),
    ("gallery-high-stakes.html", "High Stakes", "Robots and team moments from twelfth grade.", ("vex-high-school.html#high-stakes", "High School"), robot_team("g-hs")),
]
for fname, name, sub, back, secs in GALS:
    jump = ('<div class="d-links">' + "".join(f'<a class="d-link" href="#{slugify(t)}">{e(t)} <span>&darr;</span></a>' for t, _, _ in secs) + "</div>") if len(secs) > 1 else ""
    body = (f'<section class="d-hero plain"><div class="wrap"><div><a class="d-back" href="{back[0]}"><span>&larr;</span> {e(back[1])}</a>'
            f'<h1>{e(name)}</h1><p class="d-lead">{e(sub)}</p>{jump}</div></div></section>')
    for t, meta, files in secs:
        m_ = f'<p class="s-meta g-meta">{e(meta)}</p>' if meta else ""
        body += d_sec(t, m_ + rows_gallery(files, f"{name}: {t}" if t != name else name), id_=slugify(t))
    body += d_end((back[0], "Back to", back[1]), ("vex.html", "Overview", "VEX Robotics"))
    page(fname, f"{name} Gallery — Rhyan Shah", body, "Projects", f"{name} VEX robotics photos and videos.")

# ---------------------------------------------------------------- BFR
def d_part(name, role, text):
    """A band that opens one subteam's part of the page."""
    return (f'<section class="h-sec d-part"><div class="wrap"><div class="band"><div><h2>{e(name)}</h2><p class="role">{e(role)}</p></div>'
            f'<p>{e(text)}</p></div></div></section>')

CAPS.update({
    "wind/team.jpg": "With the finished turbine on test day, May 7, 2026",
    "wind/rotor.jpg": "The printed rotor on the generator",
    "wind/rotor-cad.jpg": "Rotor model in SolidWorks",
    "wind/tower-cad.jpg": "Full turbine model",
    "wind/exploded.jpg": "The rotor and two tower halves",
    "wind/fea-deflection.jpg": "Simulated deflection under a 1 kg load",
    "wind/fea-stress.jpg": "Simulated stress under the same load",
    "wind/stiff-side.jpg": "Weights pull on the top of the tower through a pulley",
    "wind/stiff-top.jpg": "The dial indicator measures how far it moves",
    "wind/spin.webp": "The rotor spinning during the power test",
    "wind/meter.jpg": "The meter at our peak of 2,216 mW",
    "blinkr/remote-exploded.webp": "Exploded view of the remote",
    "blinkr/helmet-real.jpg": "The finished helmet with its LED strip",
    "blinkr/02.jpg": "Rendering of the turn signal and rear light",
    "blinkr/breadboard.jpg": "Testing the buttons on a breadboard",
    "blinkr/bench-test.jpg": "Controlling the helmet’s LEDs from the breadboard",
    "blinkr/base-fit.jpg": "Fitting the electronics, with V1 to V3 behind",
    "blinkr/lid-switch.jpg": "A switch mounted under the lid",
    "blinkr/schematic-remote.jpg": "Remote schematic, drawn in KiCad",
    "blinkr/schematic-helmet.jpg": "Helmet schematic, drawn in KiCad",
    "g-bfr/demo-turn.jpg": "The 2026 car on the road",
    "g-bfr/car-sunset.jpg": "The 2026 car outside the shop",
    "g-bfr/b25-skyline.jpg": "Testing across from San Francisco",
    "bfr/shift-torque.jpg": "Measuring shift torque by hand",
    "bfr/shield-engine.jpg": "Shield concept over the air tank",
    "bfr/shield-proto.jpg": "Early prototype for checking fit",
    "bfr/shield-mount.jpg": "Mounting tab concept",
    "bfr/shift-cad.jpg": "The shifting package for our 2027 car (B27)",
    "bfr/tab-change.jpg": "The tab for last year’s car (B26) and the new one (B27)",
    "bfr/tab-car.jpg": "Where it sits, at the back of the car",
    "bfr/tab-new.jpg": "The new tab on the round tube",
    "bfr/tab-setup.jpg": "FEA setup on the left, mesh on the right",
    "bfr/tab-stress.jpg": "Upshift stress, in psi",
    "bfr/tab-deform.jpg": "Upshift deformation, in inches",
    "bfr/shift-rear.jpg": "The shift cylinder at the back of the car",
    "bfr/shift-tabs.jpg": "A pair of tabs welded to the older rectangular tube",
    "bfr/shift-tank.jpg": "The air tank in gold wrap, next to the regulator and valves",
    "bfr/pdm-board.jpg": "The PDM circuit board from the electrical team",
    "bfr/pdm-cad.jpg": "PDM enclosure in CAD, power connector in red",
    "bfr/pdm-cad-2.jpg": "Another lid design, with a larger window",
    "bfr/imu-cad.jpg": "IMU enclosure with the lid off, board components shown in outline",
    "bfr/imu-cad-2.jpg": "IMU enclosure closed up, with the DTM connector on the right",
    "bfr/imu-print.jpg": "Printed IMU enclosure, gasket groove around the rim",
    "bfr/imu-saddle.jpg": "Curved saddles that sit on a chassis tube",
    "bfr/pdm-prints.jpg": "Two printed versions of the PDM enclosure",
    "bfr/inserts.jpg": "PDM enclosure open, with brass inserts in the corner posts",
    "bfr/box.jpg": "A smaller enclosure with openings for three connectors",
    "bfr/inserts-2.jpg": "Brass heat-set inserts in different sizes",
    "bfr/05.jpg": "Full-car CAD, with the electronics along the floor",
    "bfr/06.jpg": "Early sketch of the DIDS profile over the enclosures",
    "bfr/08.jpg": "Total deformation in ANSYS, first version",
    "bfr/07.jpg": "The foam mold during sanding",
    "bfr/dash-cad.jpg": "Dashboard CAD with the controls in place",
    "bfr/10.jpg": "Back of the panel, showing the screen pocket",
    "bfr/11.jpg": "Carbon-fiber pieces before bonding",
    "bfr/12.jpg": "The bonded panel from the front",
    "bfr/dash-fit.jpg": "Mounted in the chassis, before the screen went in",
    "bfr/dash-car.jpg": "In the finished car, with the screen running",
    "projects/10.jpg": "The view from the driver’s seat",
})
body = (d_hero("Berkeley Formula Racing", "Electromechanical Lead & Engine Subteam Member · Aug 2025 – present",
               "I work on two subteams of our combustion Formula SAE car. I lead mechanical design for the electrical subteam, and I’m a member of the engine subteam.",
               ["SolidWorks", "ANSYS", "Composites & CNC", "10th overall, FSAE Michigan 2026"], "bfr/03.jpg", BACK_PROJ) +
    d_sec("Overview", d_overview([
        "Berkeley Formula Racing designs and builds a combustion Formula SAE race car. My work is split across two subteams, and this page is divided the same way."], [
        ("Electrical Subteam · Electromechanical Lead", "I lead mechanical design and integration for the car’s electronics: enclosures, the driver impact defense system, the dashboard, mounting, harness routing, and sensor integration"),
        ("Engine Subteam · Member", "I work on the pneumatic shifting system: the mounting tabs that hold it to the chassis, and a shield for the pressurized parts")])) +
    d_part("Electrical Subteam", "Electromechanical Lead",
           "A bare circuit board won’t last long around water, heat, and vibration. I design the parts that hold, protect, and connect the car’s electronics so that everything survives the track.") +
    d_sec("Electrical Enclosures", d_overview([
        "The electrical team designs the circuit boards (PCBs), and I design the enclosures around them. Each one has to hold its board securely, leave room for every connector, and keep out water, dust, and debris.",
        "No two boards are alike, so every enclosure is its own design problem. The board sets the inside, and where it goes on the car sets the outside."], [
        ("PDM", "The power distribution module, which feeds battery power to the rest of the car’s electronics"),
        ("IMU", "The inertial measurement unit, which measures how the car accelerates and rotates. Its housing is designed to an IP67 target"),
        ("BSPD", "The brake system plausibility device, a safety circuit that shuts the engine down if the brakes and throttle are on together")]) +
      d_split([
        ("Starting from the Board", "We bring the PCB’s geometry into SolidWorks and build the enclosure around it, so the mounting holes, connectors, and tallest components are all in the model before we draw a wall."),
        ("Following the Connectors", "On the PDM, the main connector stands much taller than the rest of the board. Instead of making the whole box that tall, the lid steps up over the connector and stays low everywhere else."),
        ("Getting Power In", "The hole in the middle of the board is where power comes in. The lid has a recessed pocket right above it, with four screws holding the power connector in line with the board."),
        ("Keeping Access", "The openings in the lid line up with parts of the board we still need to reach once it’s closed, so the board can stay in its enclosure. The name on the lid makes each box easy to identify in the car.")],
        ["bfr/pdm-board.jpg", ["bfr/pdm-cad.jpg", "bfr/pdm-cad-2.jpg"]], "PDM board and enclosure", fit=False) +
      d_pins("Inside the IMU Enclosure", "The IMU is a small board with connectors on all four sides, so nearly every wall has a job.", [
        (88, 19, "DTM connector.", "A sealed automotive connector that links the IMU to the car’s wiring harness."),
        (57.5, 79, "USB-C ports.", "One on each long side, with slots cut to match."),
        (19, 77, "SMA connector.", "A round port for the board’s threaded coaxial connector."),
        (33, 26, "Gasket groove.", "A channel around the whole rim that holds a silicone gasket."),
        (21, 50, "Standoffs.", "Four corner posts that hold the board up off the floor of the box."),
        (48, 5.5, "Lid screws.", "One in each corner, outside the gasket, so the screw holes don’t open a path into the box.")],
        "bfr/imu-cad.jpg", flip=True) +
      d_split([
        ("Making Our Own Gaskets", "Off-the-shelf gaskets don’t come in the shape of our enclosures, so we make our own. We mix a two-part liquid silicone and form it into gaskets that match each enclosure’s geometry."),
        ("Sealing the Lid", "The gasket sits in the groove, and tightening the lid squeezes it against the rim. The groove keeps it from sliding out of place as the screws go in."),
        ("Mounting to a Tube", "The IMU enclosure has two curved saddles printed into the bottom that match the round chassis tubes. Zip ties run through the slots and hold it tight against the tube, with no drilling or welding on the frame."),
        ("Mounting to the Floor", "Enclosures on the floorboard use Dual Lock, a reclosable fastener that snaps together. They stay put while driving and pull out quickly when we need to work on them.")],
        [["bfr/imu-print.jpg", "bfr/imu-saddle.jpg"], "bfr/imu-cad-2.jpg"], "IMU enclosure", fit=False) +
      d_split([
        ("3D Printing", "We 3D print every enclosure, which lets us put the standoffs, grooves, connector cutouts, and mounts into one part. It also means we can go from a CAD change to a new part without any tooling."),
        ("Checking the Fit", "A printed version shows things CAD can miss, like whether a connector plugs in all the way or a screwdriver can reach. We print, test the fit with the real hardware, and adjust the model.")],
        ["bfr/pdm-prints.jpg"], "PDM prints", flip=True, fit=False) +
      d_split([
        ("Heat-Set Inserts", "Screws driven straight into printed plastic wear out the hole after a few uses. We melt threaded brass inserts into the plastic with a soldering iron instead, so each enclosure can be opened and closed again and again."),
        ("No Loose Hardware", "With the threads built into the enclosure, there are no nuts to hold in place or drop into the car."),
        ("Lining Up the Lid", "On this smaller enclosure, four posts on the lid line up with four inserts in the base. A raised lip around the edge helps the two halves seat together, and the three connector openings share one thicker wall.")],
        ["bfr/inserts.jpg", ["bfr/box.jpg", "bfr/inserts-2.jpg"]], "Heat-set inserts", fit=False), cls=" sub") +
    d_sec("Driver Impact Defense System (DIDS)", d_overview([
        "The DIDS is a removable carbon-fiber cover that sits between the driver’s legs and the electrical enclosures on the floor of the car. The driver can rest their legs on it, and it keeps them off the hardware underneath.",
        "We designed it because contact between the driver and the enclosures came up as a potential danger during testing and at previous competitions."], [
        ("Protect", "Put a solid barrier between the driver’s legs and the electronics below"),
        ("Support", "Carry the weight of the driver’s legs without bending down into the enclosures"),
        ("Service", "Come out of the car easily whenever we need to reach the electronics")]) +
      d_split([
        ("Finding the Space", "The enclosures sit on the floorboard just ahead of the seat, directly under the driver’s legs. The cover has to clear the tallest enclosure while taking up as little legroom as possible, all inside the chassis tubes."),
        ("Setting the Profile", "The red line is an early sketch of the shape, drawn over the full-car CAD. It starts flat on the floorboard, rises in front of the enclosures, curves over the top of them, and comes back down to the floor on the other side."),
        ("Modeling It", "We modeled the part in SolidWorks from that outline. The flat flanges on both ends give it a surface to mount to, and the raised middle section spans the electronics.")],
        ["bfr/05.jpg", "bfr/06.jpg"], "CAD of the car and an early sketch of the DIDS profile", fit=False) +
      d_split([
        ("Load Case", "The main load on the DIDS is the driver’s legs. We ran a static structural analysis in ANSYS Mechanical, with the load applied as a pressure and the part held by two fixed supports."),
        ("Result", "The first version had a maximum total deformation of 5.70 mm and an average of 1.11 mm. Red marks the most movement, in the middle of the span, and dark blue marks almost none, down at the supports."),
        ("Why Deflection Matters", "The enclosures are right below the panel, so how far it bends under load matters as much as whether it breaks.")],
        ["bfr/08.jpg"], "ANSYS total deformation of the first DIDS version", flip=True, fit=False) +
      d_split([
        ("Foam Mold", "We made a mold of the DIDS out of foam, then sanded it smooth. The carbon fiber takes the shape of whatever it’s laid on, so the mold surface sets the quality of the finished part."),
        ("Carbon-Fiber Layup", "With the mold ready, we did a custom carbon-fiber layup inside it. The cured part is the DIDS frame itself."),
        ("Mounting & Service", "The frame attaches to the floorboard with Dual Lock, a reclosable fastener that snaps together and pulls apart. There are no bolts to undo, so the whole cover lifts out when we need to get to the electronics.")],
        ["bfr/07.jpg"], "Foam mold for the DIDS during sanding"), cls=" sub") +
    d_sec("Dashboard", d_overview([
        "The dashboard is the driver’s main point of contact with the car’s electronics. It’s a carbon-fiber panel that sits behind the steering wheel and holds the display and every control the driver needs to reach while strapped in.",
        "We designed it from the components in. We started with what had to fit on the panel, then shaped the panel to fit the chassis."], [
        ("Display", "The CANARY screen, which shows gear, engine speed, temperature, voltage, and fuel level, with a row of LEDs across the top"),
        ("Controls", "The emergency stop, fuel pump, and comms, along with the rest of the driver’s buttons and switches"),
        ("Structure", "Flat carbon-fiber pieces bonded into one panel and fastened to the chassis with screws and nuts")]) +
      d_split([
        ("Designing in the Chassis", "We placed the dashboard inside the full chassis model in SolidWorks and designed it in position. That let us check the panel against the frame tubes, the steering wheel, and the driver’s view before cutting anything."),
        ("Laying Out the Controls", "The screen goes in the center, in line with the steering wheel, and the controls are split between the two sides. The emergency stop sits out in the open on the right, away from the smaller switches."),
        ("Recessing the Screen", "The CANARY sits in a pocket instead of flat on the panel. Two triangular side walls set its angle, so the screen can tilt separately from the rest of the dashboard.")],
        ["bfr/dash-cad.jpg", "bfr/10.jpg"], "Dashboard CAD and the back of the bonded carbon-fiber panel", fit=False) +
      d_split([
        ("Cutting the Pieces", "Every piece of the dashboard is flat, so the whole thing could be cut from carbon-fiber sheet straight from the CAD. The main panel already has its cutouts for the buttons, switches, and mounting hardware."),
        ("Bonding the Panel", "We joined the pieces with structural adhesive. The side walls and base form the pocket, and the screen’s faceplate closes it off at the back."),
        ("Why Flat Pieces", "Building a 3D shape out of flat parts meant we didn’t need a mold like we did for the DIDS, and the cutouts could come straight from the model.")],
        ["bfr/11.jpg", "bfr/12.jpg"], "Cut carbon-fiber dashboard pieces and the assembled panel", flip=True, fit=False) +
      d_strip([
        ("Mounted in the Chassis", "The panel sits between the frame tubes and is held at its corners with screws and nuts, so it can be unbolted to reach the wiring behind it. The switches, buttons, and emergency stop went in first, followed by the screen."),
        ("What the Driver Sees", "The screen sits above the top of the steering wheel, so the driver can read it without looking far from the track. The controls stay visible on both sides of the wheel.")],
        ["bfr/dash-fit.jpg", "bfr/dash-car.jpg", "projects/10.jpg"]), cls=" sub") +
    d_sec("Integration & Testing", d_overview([
        "The enclosures, DIDS, and dashboard all share the car with other subteams’ parts, so much of my work is in how everything fits together."], [
        ("Across Teams", "I run design reviews and work with the electrical, chassis, and suspension teams on structure, packaging, tolerances, and serviceability"),
        ("On the Car", "I use ANSYS and on-car testing to evaluate hardware under driving loads, then feed what I learn back into the next revision")]), cls=" sub") +
    d_part("Engine Subteam", "Member",
           "I work on the system that lets the driver change gears. My part is the structure around it: the tabs that hold it to the chassis and the shield that will cover it.") +
    d_sec("Pneumatic Shifting System", d_overview([
        "The shifting system moves the car through its five gears while driving. The driver pulls a paddle, and the system works with the engine and its control unit (ECU) to make the shift using compressed air.",
        "Every shift has to land in the right gear, and it has to happen fast. Those two goals drive the work on our 2027 car, the B27."], [
        ("Reliability", "Get rid of misshifts, where the car doesn’t go into the gear the driver asked for"),
        ("Speed", "Hit our target of 40 ms between the paddle press and the actual shift"),
        ("My Work", "Design the mounting tabs for the shift cylinder, and a shield for the pressurized parts")]) +
      d_pins("How a Shift Happens", "Air is stored in the tank and released in short bursts to push the shifter one way or the other.", [
        (78, 11, "Air tank.", "Holds the compressed air that powers every shift."),
        (47, 45, "Regulator and fittings.", "Bring the air down to a working pressure of about 90 psi."),
        (24, 72, "Solenoid valves.", "Open on an electrical signal and send air to one side of the piston or the other."),
        (66, 90, "Pneumatic cylinder.", "A 1.5-inch piston that pulls for an upshift and pushes for a downshift."),
        (95, 66, "Mounting tab.", "Holds the end of the cylinder to the chassis. This is the part I worked on.")],
        "bfr/shift-cad.jpg") +
      d_split([
        ("Why It Had to Change", "The tube at the back of the chassis went from rectangular on the B26 to round on the B27. The old tab had a square notch for the old tube, so it couldn’t be welded to the new one."),
        ("The New Shape", "The new tab has a curved edge that wraps around the round tube and gives the weld a continuous surface to follow. The bolt hole at the bottom holds the end of the shift cylinder."),
        ("Where the Material Goes", "The tab works as a pair, with one plate on each side of the cylinder’s rod end. The opening in the middle takes out weight and leaves two arms that carry the load up to the tube."),
        ("Why It Matters for Shifting", "Every shift pushes or pulls on this tab. If it flexes, some of the piston’s travel goes into bending the mount instead of moving the shifter.")],
        ["bfr/tab-change.jpg", ["bfr/tab-car.jpg", "bfr/tab-new.jpg"]], "Shifting mount tab redesign", flip=True, fit=False) +
      d_split([
        ("Load Case", "At 90 psi, the 1.5-inch piston pushes with about 160 lbf. I applied that force at the bolt holes, in line with the cylinder, and fixed the curved edges where the tabs are welded to the chassis."),
        ("Both Directions", "An upshift puts the mount in tension and a downshift puts it in compression, so I ran both. The force acts about 25.8° from horizontal, matching the angle of the cylinder."),
        ("Stress", "Peak stress was about 13.2 ksi in both cases, along the lower arm. The tabs are 4130 steel with a yield strength of 63 ksi, which gives a safety factor of about 4.8."),
        ("Deformation", "The most the tab moved was 0.00159 inches, or about 0.04 mm, at the bolt hole. That keeps the cylinder’s mounting point close to rigid during a shift.")],
        ["bfr/tab-setup.jpg", ["bfr/tab-stress.jpg", "bfr/tab-deform.jpg"]], "FEA of the shifting mount", fit=False) +
      d_strip([
        ("Learning from the Current Hardware", "We started from the shifting system already on the car, looking at how the cylinder, tabs, and rod end fit together before changing the mount."),
        ("Measuring Shift Torque", "We also measured how much torque it takes to shift up and down using a digital torque wrench. In the pull shown here, the reading climbed to about 6.5 ft-lb before the shift went through.")],
        ["bfr/shift-rear.jpg", "bfr/shift-tabs.jpg", "bfr/shift-tank.jpg", "bfr/shift-torque.jpg"]) +
      d_split([
        ("Shifting Shield (In Progress)", "I’m now designing a shield for the pressurized parts of the system: the tank, burst discs, and regulators. It’s still a concept, and nothing here is final."),
        ("What It Has to Do", "Following feedback from the competition judges, the shield needs to block the line of sight between the pressurized system and the driver. That means it can cover one side and doesn’t have to enclose everything."),
        ("Current Concept", "The plan is a curved sheet of 1 mm 6061 aluminum that follows the shape of the tank. It would mount to three tabs on the chassis tubes, with holes along the edge for captive nuts."),
        ("Checking the Fit", "Before cutting any aluminum, we made an early prototype to check the shape and how it lines up for mounting.")],
        ["bfr/shield-engine.jpg", ["bfr/shield-proto.jpg", "bfr/shield-mount.jpg"]], "Shifting shield concept", flip=True, fit=False), cls=" sub") +
    d_sec("Media Gallery", '<div class="d-strip first">' + d_rows([["g-bfr/demo-turn.jpg", "g-bfr/car-sunset.jpg", "g-bfr/b25-skyline.jpg"]], "Berkeley Formula Racing", False) +
          '<div class="d-links"><a class="d-link" href="gallery-bfr.html">See all photos &amp; videos <span>&rarr;</span></a></div></div>', cls=" sub") +
    '<section class="h-sec h-last d-end"><div class="wrap">' + d_pager(("projects.html", "All projects", "Projects"), ("vex.html", "Next project", "VEX Robotics")) + "</div></section>")
# The original Canva draft sections below are kept for reference. Set SHOW_DRAFTS = True to see them with their prompts.
bfr_drafts = (    overview("Mechanical Engineer, Electrical Subteam · 2025 – present", [
        "Berkeley Formula Racing designs and builds a Formula SAE race car. I’m the mechanical engineer on the electrical subteam, so I design the parts that hold, protect and connect the car’s electronics. A bare circuit board won’t last long around water, heat and vibration, and it’s my job to make sure everything survives the track."]) +
    section(st("Driver Impact Defense System") + '<div class="split"><div class="text">' + blocks([
        ("What It Does", "[FILL IN: What does it protect the driver from? Where does it sit on the car, and what would happen in a crash without it?]"),
        ("The Constraints", "[FILL IN: Which rules did it have to meet? How much space and weight did you have, and what did it need to clear?]")]) +
        '</div><div class="media text">' + blocks([
        ("The Design", "[FILL IN: What shape, material and thickness did you pick, and why? How does it mount to the car?]"),
        ("The Build", "[FILL IN: How did you make it? What didn’t go to plan, and how did you fix it?]")]) + "</div></div>") +
    section(st("DIDS Impact Simulation") + '<div class="split"><div class="text">' + blocks([
        ("The Setup", "[FILL IN: What load did you apply and where did that number come from? What did you hold fixed, and what material and mesh did you use?]"),
        ("The Results", "[FILL IN: What were the peak stress, the deflection and the safety factor?]")]) +
        '</div><div class="media text">' + blocks([
        ("What I Found", "[FILL IN: Where was it weakest? What surprised you, and did it match your hand calculations?]"),
        ("What Changed", "[FILL IN: What did you redesign because of it, and how much did the numbers improve?]")]) + "</div></div>") +
    section(st("Electronics Enclosures") + '<div class="split"><div class="text">' + blocks([
        ("The Job", "The electrical team hands me a circuit board, and I design the box around it. It has to keep out water and dust, handle heat, and stop vibration from cracking the board."),
        ("IMU (Motion Sensor)", "I designed this one to an IP67 target for water and dust. [FILL IN: How did you deal with vibration, and did you test the seal?]")]) +
        '</div><div class="media text">' + blocks([
        ("PDM (Power) & BSPD (Brake Safety)", "[FILL IN: What made each one tricky? Think heat, connectors, size, and getting to it once the car is built.]"),
        ("Making Them", "I 3D print the boxes and seal them with custom silicone gaskets. [FILL IN: Which plastic, and how many versions did it take?]")]) + "</div></div>") +
    section(st("Dashboard") + split(blocks([
        ("What’s On It", "[FILL IN: Which switches, lights and screens are on it, and what does each one tell the driver?]"),
        ("Making It Fit", "[FILL IN: What did it have to work around? Think steering wheel, knees, wiring, and what the driver can see and reach.]"),
        ("The Build", "[FILL IN: What is it made of, how did you make it, and how many versions were there?]"),
        ("What Drivers Said", "[FILL IN: What did they like or complain about, and what did you change?]")]),
        mosaic(["projects/11.jpg"], "BFR dashboard"))) +
    section(st("Around the Car") + '<div class="overview">' + para("The rest of my work is everything in between: mounts, wiring paths and sensors. [FILL IN: How does the electrical system fit together, from the battery to the sensors, and which parts did you work on?]") + "</div>") +
    section(st("What I’d Do Differently") + '<div class="overview">' + para("[FILL IN: If you started these parts over tomorrow, what would you change first? What did this car teach you that a class couldn’t? Two or three honest sentences are enough.]") + "</div>"))
if SHOW_DRAFTS:
    body += bfr_drafts
GAL_LINK = '<div class="d-links"><a class="d-link" href="gallery-bfr.html">Photos &amp; videos <span>&rarr;</span></a></div>'
body = body.replace('</div><figure class="snap tilt-r"', GAL_LINK + '</div><figure class="snap tilt-r"', 1)
page("bfr.html", "Berkeley Formula Racing — Rhyan Shah", body, "Projects",
     "Mechanical design for Berkeley Formula Racing: dashboard, driver impact protection, electronics enclosures, and shifting system work.")

# BFR gallery. Files live in assets/g-bfr; each .mp4 needs a matching .poster.jpg.
def g(names):
    return [n if "/" in n else f"g-bfr/{n}" + ("" if n.endswith(".mp4") else ".jpg") for n in names.split()]

secs = [
    ("The 2026 Car", g("car-sunset car-container car-above car-lights car-front projects/10.jpg bfr/dash-car.jpg dash-night car-trailer")),
    ("Driving", g("demo-turn demo-close demo-side launch-sound.mp4 demo-road lap-sound.mp4 track-clouds test-clouds")),
    ("Spring Testing", g("test-night test-skyline test-chassis test-drive-sound.mp4 test-sunset test-night-2 skyline-run-sound.mp4 test-tent night-launch-sound.mp4 scales night-work")),
    ("Fall 2025", g("b25-skyline b25-track b25-close b25-corner bfr/02.jpg b25-hills b25-display")),
    ("In the Shop", g("shop-car shop-wide shop-b25 shop-chassis shop-rear shop-work")),
    ("Dyno Room", g("dyno dyno-desk dyno-engine dyno-2 dyno-3")),
    ("Parts Up Close", g("dash-wheel bfr/dash-fit.jpg bfr/shift-rear.jpg bfr/shift-tank.jpg bfr/12.jpg bfr/07.jpg bfr/pdm-prints.jpg bfr/pdm-board.jpg bfr/shift-torque.jpg")),
]
body = ('<section class="d-hero plain"><div class="wrap"><div><a class="d-back" href="bfr.html"><span>&larr;</span> Berkeley Formula Racing</a>'
        '<h1>BFR Gallery</h1><p class="d-lead">Photos and videos of the car on track, in the shop, and on the dyno.</p><div class="d-links">' +
        "".join(f'<a class="d-link" href="#{slugify(t)}">{e(t)} <span>&darr;</span></a>' for t, _ in secs) + "</div></div></div></section>" +
        "".join(d_sec(t, rows_gallery(files, f"Berkeley Formula Racing: {t}"), id_=slugify(t)) for t, files in secs) +
        d_end(("bfr.html", "Back to", "Berkeley Formula Racing"), ("projects.html", "All projects", "Projects")))
page("gallery-bfr.html", "BFR Gallery — Rhyan Shah", body, "Projects", "Photos and videos of the Berkeley Formula Racing car on track, in the shop, and on the dyno.")

# ---------------------------------------------------------------- Blinkr
REPORT = '<div class="d-links"><a class="d-link" href="assets/blinkr/blinkr-report.pdf" target="_blank" rel="noopener">Read the report (PDF) <span>&rarr;</span></a></div>'
body = (d_hero("Blinkr", "ME 100 final project · Fall 2026 · UC Berkeley",
               "A smart helmet and handlebar remote that let riders signal turns and hear when something is close behind them.",
               ["ESP32", "MicroPython", "ESP-NOW wireless", "3D printing", "KiCad"], "blinkr/01.jpg", BACK_PROJ) +
    d_sec("Overview", d_overview([
        "Most bikes, scooters, and skateboards have no turn signals or mirrors. Riders either take a hand off the handlebars to signal or don’t signal at all, and they have to turn around to see what’s behind them. Crashes involving our own friends are what pushed my project partner and me to work on this.",
        "Every vehicle is different, and you can’t modify a rental. The one thing that stays the same is the rider, so we put the system on the helmet and made it portable."], [
        ("Remote", "A 3D-printed, two-button controller that straps to the handlebar"),
        ("Turn Signals", "An LED strip around the helmet that shows left, right, and a steady red rear light"),
        ("Rear Alert", "An ultrasonic sensor and buzzer that warn the rider when something is close behind")])) +
    d_sec("See It Work", d_split([
        ("Turn Signals", "Pressing a button on the remote lights up that side of the helmet in amber. Here we turn on one side, then switch to the other."),
        ("Rear Light", "The red light at the back stays on the whole time, so the rider can be seen even when they aren’t signaling."),
        ("Rear Alert", "Near the end, we hold a hand behind the helmet to stand in for something getting too close, and the buzzer goes off.")],
        ["blinkr/demo-sound.mp4"], "Blinkr demo", solo=True), cls=" demo") +
    d_sec("The Remote", d_split([
        ("How It Works", "Press a side to start that turn signal, press it again to cancel, or press the other side to switch. Both hands stay on the handlebars the whole time."),
        ("The Enclosure", "The housing is a two-part 3D print. The base holds the ESP32 microcontroller and a 3.7 V battery, and the lid holds the two switches under larger white caps that are easier to hit while riding. Velcro attaches it to the handlebar, so it can move between vehicles."),
        ("The Wireless Link", "The ESP32 reads the buttons and sends the signal state to the helmet about ten times per second over ESP-NOW, a direct link between the two boards that doesn’t need a Wi-Fi network or a phone.")],
        ["blinkr/remote-exploded.webp"], "Exploded view of the Blinkr remote", fit=False)) +
    d_sec("The Helmet", d_split([
        ("Signaling to Traffic", "A strip of 39 individually controlled LEDs wraps around the helmet so the signal can be seen from multiple directions. Each side flashes amber for a turn, and the five LEDs at the back stay red."),
        ("Warning the Rider", "A rear-facing ultrasonic sensor measures distance ten times per second. When something gets too close behind the rider, a buzzer sounds.")],
        ["blinkr/helmet-real.jpg", "blinkr/02.jpg"], "Blinkr helmet", flip=True, fit=False)) +
    d_sec("Building It", d_split([
        ("Starting on a Breadboard", "We wired two buttons to an ESP32 first and wrote the code to turn each signal on, cancel it, and switch sides."),
        ("Adding the Helmet", "Next we connected the LED strip and tested the lights on the helmet while the controls were still on the breadboard."),
        ("Fitting the Remote", "The ESP32, battery, and two switches all had to fit in a housing small enough for a handlebar. We printed several versions and numbered them as we went."),
        ("Mounting the Switches", "Each switch sits under the lid and pokes up through a small hole, where a larger printed cap presses on it.")],
        [["blinkr/breadboard.jpg", "blinkr/bench-test.jpg"], ["blinkr/base-fit.jpg", "blinkr/lid-switch.jpg"]], "Building Blinkr", fit=False)) +
    d_sec("The Electronics", d_split([
        ("Remote", "The remote runs on an Adafruit ESP32-S3 Feather and a 3.7 V battery. Each button connects an input pin to ground and uses the ESP32’s built-in pull-up resistor, so the pin reads high until the button is pressed."),
        ("Wireless Messages", "The remote’s code turns those presses into a left, right, or off message and sends it to the helmet.")],
        ["blinkr/schematic-remote.jpg"], "Blinkr remote schematic", fit=False) +
      d_split([
        ("Power", "A 9 V battery feeds a step-down converter that supplies 5 V to the helmet’s ESP32, LED strip, and buzzer."),
        ("Control", "A second ESP32-S3 receives the remote’s messages, drives a WS2812B LED strip, and reads an RCWL-1601 ultrasonic sensor. The 1,500 Hz buzzer is switched through a logic-level MOSFET."),
        ("Code", "Both boards run MicroPython. The helmet handles wireless messages, blinking, and distance readings in one loop, so a sensor reading doesn’t have to wait for a blink to finish.")],
        ["blinkr/schematic-helmet.jpg"], "Blinkr helmet schematic", flip=True, fit=False)) +
    d_sec("Project Report", '<div class="d-split rep"><div class="d-text"><div class="d-blk"><h3>What’s Inside</h3><p>The full report covers the problem, the design approach, and how each part works, along with the MicroPython code for both boards.</p></div></div>'
          '<a class="rep-card" href="assets/blinkr/blinkr-report.pdf" target="_blank" rel="noopener"><span class="rep-stack">' + img("blinkr/report-page.jpg", "", "under", zoom=False) + img("blinkr/report-cover.jpg", "Title page of the Blinkr project report", "cover", zoom=False) +
          '</span><span class="rep-cap">Open the full report (PDF) <span>&rarr;</span></span></a></div>') +
    '<section class="h-sec h-last d-end"><div class="wrap">' + d_pager(("vex.html", "Previous project", "VEX Robotics"), ("wind-turbine.html", "Next project", "Wind Turbine")) + "</div></section>")
body = body.replace('</div><figure class="snap tilt-r"', REPORT + '</div><figure class="snap tilt-r"', 1)
page("blinkr.html", "Blinkr — Rhyan Shah", body, "Projects",
     "Blinkr: a smart helmet and handlebar remote with turn signals and rear proximity alerts for scooter, bike, and skateboard riders.")

# ---------------------------------------------------------------- Wind turbine
W_LOAD = [(0.1, .02), (0.2, .06), (0.3, .09), (0.4, .13), (0.5, .16), (0.6, .20), (0.7, .24), (0.8, .28), (0.9, .31), (1.0, .35)]   # kg, mm
W_POWER = [(0.24, 315.1, 74.36, 1000), (0.40, 287.0, 115.9, 1059), (0.60, 461.5, 276.9, 2033), (0.75, 415.2, 310.5, 1791), (1.00, 643.4, 645.9, 2545), (1.24, 730.7, 908.9, 3149),
           (1.38, 732.1, 1010, 3161), (1.61, 793.6, 1279, 3506), (1.77, 787.7, 1395, 3830), (2.30, 965.5, 2216, 4200), (2.55, 687.9, 1752, 4779), (2.82, 619.2, 1746, 5005)]   # V, mA, mW, RPM

def w_chart(title, pts, xs, ys, xlab, ylab, tip, mark, goal=None, goal_at="start"):
    """Single-series line chart. mark: (index, label, dx, dy, anchor). goal: (y, label)."""
    x0, y0, x1, y1 = 52, 20, 464, 250
    X = lambda v: x0 + (v - xs[0]) / (xs[-1] - xs[0]) * (x1 - x0)
    Y = lambda v: y1 - (v - ys[0]) / (ys[-1] - ys[0]) * (y1 - y0)
    o = "".join(f'<line class="g" x1="{x0}" x2="{x1}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/><text x="{x0 - 9}" y="{Y(v) + 4:.1f}" text-anchor="end">{v:g}</text>' for v in ys)
    o += "".join(f'<text x="{X(v):.1f}" y="{y1 + 20}" text-anchor="middle">{v:,g}</text>' for v in xs)
    o += f'<text class="ax" x="{(x0 + x1) / 2}" y="{y1 + 42}" text-anchor="middle">{e(xlab)}</text>'
    if goal:
        gx, an = (x0 + 6, "start") if goal_at == "start" else (x1, "end")
        o += f'<line class="goal" x1="{x0}" x2="{x1}" y1="{Y(goal[0]):.1f}" y2="{Y(goal[0]):.1f}"/><text x="{gx}" y="{Y(goal[0]) - 7:.1f}" text-anchor="{an}">{e(goal[1])}</text>'
    o += '<polyline points="' + " ".join(f"{X(a):.1f},{Y(b):.1f}" for a, b in pts) + '"/>'
    i, lab, dx, dy, an = mark
    o += f'<text class="pk" x="{X(pts[i][0]) + dx:.1f}" y="{Y(pts[i][1]) + dy:.1f}" text-anchor="{an}">{e(lab)}</text>'
    o += "".join(f'<g class="pt"><circle class="hit" cx="{X(a):.1f}" cy="{Y(b):.1f}" r="13"/><circle class="dot" cx="{X(a):.1f}" cy="{Y(b):.1f}" r="{5.5 if k == i else 4}"/><title>{e(tip(k))}</title></g>' for k, (a, b) in enumerate(pts))
    return (f'<figure class="w-chart"><figcaption><strong>{e(title)}</strong><span>{e(ylab)}</span></figcaption>'
            f'<svg viewBox="0 0 480 300" role="img" aria-label="{e(title)}. {e(lab)}. All values are in the table below.">{o}</svg></figure>')

w_pw = sorted((r[3], r[2] / 1000) for r in W_POWER)
w_rows = lambda rows: "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
W_RESULTS = ('<div class="w-charts">' +
    w_chart("Power vs. rotor speed", w_pw, [0, 1000, 2000, 3000, 4000, 5000], [0, .5, 1, 1.5, 2, 2.5], "Rotor speed (RPM)", "Watts, in 24.9 mph wind",
            lambda k: f"{w_pw[k][0]:,} RPM: {w_pw[k][1]:.3f} W", ([a for a, _ in w_pw].index(4200), "2.216 W at 4,200 RPM", -14, -6, "end"), (2, "Goal: 2 W")) +
    w_chart("Deflection vs. load", W_LOAD, [0, .2, .4, .6, .8, 1], [0, .1, .2, .3, .4, .5], "Load (kg)", "Millimeters at the top of the tower",
            lambda k: f"{W_LOAD[k][0]:g} kg: {W_LOAD[k][1]:.2f} mm", (9, "0.35 mm at 1 kg", -14, -6, "end"), (.5, "Limit: 0.5 mm")) +
    '</div><details class="w-data"><summary>See all the test data</summary><div class="w-tabs">'
    '<table><thead><tr><th>Voltage (V)</th><th>Current (mA)</th><th>Power (mW)</th><th>Speed (RPM)</th></tr></thead><tbody>' +
    w_rows((f"{a:.2f}", f"{b:.1f}", f"{c:,g}", f"{d:,}") for a, b, c, d in W_POWER) + '</tbody></table>'
    '<table><thead><tr><th>Load (kg)</th><th>Deflection (mm)</th></tr></thead><tbody>' + w_rows((f"{a:.1f}", f"{b:.2f}") for a, b in W_LOAD) + '</tbody></table></div></details>')

body = (d_hero("Wind Turbine", "ENGIN 26 team project · Spring 2026 · UC Berkeley",
               "A small 3D-printed wind turbine that my team designed in SolidWorks, simulated, and tested for power and stiffness.",
               ["SolidWorks", "FEA", "3D printing", "PLA & ABS", "Testing"], "wind/hero.jpg", BACK_PROJ) +
    d_sec("Overview", d_overview([
        "Our five-person team had two goals that affect each other: get as much power as possible out of a small rotor, and hold it up with a tower that is stiff but light. We aimed for 2 W of power and less than 0.5 mm of movement under a 1 kg load, and we beat both.",
        "The limits were tight. The rotor could be no wider than 6 inches, the generator had to sit exactly 16 inches up, and the whole tower had to use less than 17 cubic inches of material. Ours came in at 16.997."], [
        ("2.216 W", "Peak power at 4,200 RPM in 24.9 mph wind, about 11% above our goal"),
        ("0.35 mm", "Movement at the top of the tower under a 1 kg sideways load"),
        ("290.3 g", "Total tower weight, for a stiffness of 26.8 N/mm")])) +
    d_sec("The Blades", d_split([
        ("Three Blades", "More blades catch more wind but add drag and weight. Three gave us a good balance of torque, speed, and smooth running, and we used the full 6 inches we were allowed."),
        ("A Shape for Small Turbines", "Air behaves differently at this size, so a full-scale blade shape wouldn’t work well. We based ours on a curved airfoil from published research on small turbines."),
        ("Twist", "The tip of a blade moves much faster than the base, so the wind meets it at a different angle. We twisted each blade from about 17° at the hub to 12° in the middle and 6° at the tip, so the whole length works efficiently."),
        ("From Model to Print", "Each blade is three airfoil profiles joined into one smooth shape in SolidWorks. We printed the rotor in PLA.")],
        ["wind/rotor.jpg", "wind/rotor-cad.jpg"], "Turbine rotor", fit=False)) +
    d_sec("The Tower", d_split([
        ("Five Sides", "Five legs lean in toward the top, with X-shaped bracing on every face. A four-sided tower would have been easier to model, but five sides are more stable and disturb the air behind the rotor less."),
        ("Saving Weight", "The legs are oval so air moves around them more easily, and the horizontal rods are hollow. That kept us just under the material limit."),
        ("Generator Mount", "An open half-cylinder holds the 26 mm motor with zip ties, so it is easy to take out and wire up. Honeycomb cutouts make it lighter."),
        ("Printed in Two Pieces", "The tower was too tall for the printer, so we split it about 10 inches up and added pegs to line up the joint and give the glue more surface. Both halves are ABS.")],
        [["wind/tower-cad.jpg", "wind/exploded.jpg"]], "Turbine tower model", flip=True, fit=False)) +
    d_sec("Simulation", d_split([
        ("Checking It Before Printing", "We ran a finite element analysis (FEA) in SolidWorks with the five feet fixed and a 1 kg load on the generator mount, the same way the real tower would be tested."),
        ("What It Showed", "It predicted 0.286 mm of movement, mostly at the top, and a minimum safety factor of about 10. Strength was never going to be the problem, so we focused on stiffness.")],
        [["wind/fea-deflection.jpg", "wind/fea-stress.jpg"]], "Tower simulation", fit=False)) +
    d_sec("Testing", d_split([
        ("Stiffness", "We clamped the base to a table and ran a string from the top of the tower over a pulley. We added weight 100 g at a time, up to 1 kg, and recorded the movement with a dial indicator at each step."),
        ("Real vs. Simulated", "The tower moved 0.35 mm, compared with 0.286 mm in the simulation. The glued joint, the layers in the print, and the way the base was clamped likely account for the difference, since the simulation treats it all as one perfect part.")],
        [["wind/stiff-side.jpg", "wind/stiff-top.jpg"]], "Stiffness test", flip=True, fit=False) +
      d_split([
        ("Power", "A blower pushed 24.9 mph wind at the rotor while an adjustable load drew power from the generator. A laser tachometer tracked the speed using a strip of reflective tape on one blade."),
        ("Finding the Peak", "We adjusted the load in steps and recorded voltage, current, power, and speed at 12 points. The best was 2.30 V at 965.5 mA, which is 2.216 W.")],
        [["wind/spin.webp", "wind/meter.jpg"]], "Power test", fit=False)) +
    d_sec("Results", d_strip([
        ("Power", "Power climbed with speed up to 4,200 RPM, then dropped as the rotor spun faster with less load on it. At the peak, the turbine turned 14.4% of the wind’s energy into electricity, or 24.3% of the most any turbine could capture."),
        ("Stiffness", "The tower moved almost perfectly in step with the load, which means it was flexing evenly and nothing was slipping or giving way. It came out to 92.4 N/mm of stiffness per kilogram.")], []) + W_RESULTS) +
    d_sec("What We’d Change", d_strip([
        ("Smoother Blades", "The printed layers leave small ridges that disturb the air. Sanding or a thin epoxy coat would help the blades spin faster."),
        ("Automatic Load Control", "We found the peak by turning a knob. A small controller could adjust the load on its own as the wind changes."),
        ("A Lighter Tower", "The safety factor shows there is material to spare. A printed lattice could cut weight while keeping the stiffness.")], [])) +
    d_sec("The Team", d_strip([
        ("Group 8", "I worked on this with Samuel Pasternak, Joseph Li, Aiden Reyes, and Alan Wang."),
        ("The Class", "We built it for ENGIN 26 at UC Berkeley, taught by Professor Ken Youssefi.")], ["wind/team.jpg"])) +
    d_sec("Project Report", '<div class="d-split rep"><div class="d-text"><div class="d-blk"><h3>What’s Inside</h3><p>The full report goes deeper into the aerodynamics and structural theory, the design decisions, the engineering drawings, and the complete test results.</p></div></div>'
          '<a class="rep-card" href="assets/wind/wind-turbine-report.pdf" target="_blank" rel="noopener"><span class="rep-stack">' + img("wind/report-page.jpg", "", "under", zoom=False) + img("wind/report-cover.jpg", "Title page of the wind turbine project report", "cover", zoom=False) +
          '</span><span class="rep-cap">Open the full report (PDF) <span>&rarr;</span></span></a></div>') +
    '<section class="h-sec h-last d-end"><div class="wrap">' + d_pager(("blinkr.html", "Previous project", "Blinkr"), ("projects.html", "All projects", "Projects")) + "</div></section>")
body = body.replace('</div><figure class="snap tilt-r"', REPORT.replace("blinkr/blinkr-report", "wind/wind-turbine-report") + '</div><figure class="snap tilt-r"', 1)
page("wind-turbine.html", "Wind Turbine — Rhyan Shah", body, "Projects",
     "A 3D-printed horizontal-axis wind turbine designed in SolidWorks, simulated, and tested: 2.216 W at 4,200 RPM with a 290 g tower.")

print("done")
