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
    return (f'<video src="assets/{rel}"{p} controls muted playsinline preload="none"'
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
HOMEY = {"index.html", "experience.html", "projects.html", "phillips-connect.html", "msi.html", "tusd-robotics.html", "tpsf-academy.html"}

# ---- homey detail-page helpers
def d_hero(title, sub, lead, chips, photo, back):
    ch = "".join(f"<li>{e(c)}</li>" for c in chips)
    return (f'<section class="d-hero"><div class="wrap"><div>'
            f'<a class="d-back" href="{back[0]}"><span>&larr;</span> {e(back[1])}</a>'
            f'<h1>{e(title)}</h1><p class="d-sub">{e(sub)}</p><p class="d-lead">{e(lead)}</p>'
            f'{f"<ul class=\"d-chips\">{ch}</ul>" if chips else ""}</div>'
            f'<figure class="snap tilt-r">{img(photo, title, zoom=False, lazy=False)}</figure></div></section>')

def d_sec(title, inner, last=False):
    return (f'<div class="wrap h-rule" aria-hidden="true"><span></span></div>'
            f'<section class="h-sec{" h-last" if last else ""}"><div class="wrap">'
            f'<div class="h-head"><h2>{e(title)}</h2></div>{inner}</div></section>')

def d_split(items, files, alt, flip=False, pair=False, solo=False):
    text = "".join(f'<div class="d-blk"><h3>{e(t)}</h3><p>{e(p)}</p>{"".join(f"<p class=\"d-eq\">{e(q)}</p>" for q in eq)}</div>' for t, p, *eq in items)
    pics = "".join(media(f, alt) for f in files)
    cls = " pair" if pair else (" solo" if solo else "")
    return (f'<div class="d-split{" flip" if flip else ""}"><div class="d-text">{text}</div>'
            f'<div class="d-media{cls}">{pics}</div></div>')

def d_overview(paras, focus):
    ps = "".join(f"<p>{e(p)}</p>" for p in paras)
    cards = (f'<ul class="d-focus{" two" if len(focus) == 2 else ""}">' + "".join(f"<li><h3>{e(a)}</h3><p>{e(b)}</p></li>" for a, b in focus) + "</ul>") if focus else ""
    return f'<div class="d-over{" one" if len(paras) == 1 else ""}{" solo" if not focus else ""}">{ps}</div>' + cards

def d_gallery(cols, alt):
    """cols: list of columns, each a list of files. The last item in each column stretches so the bottoms line up."""
    return '<div class="d-gallery">' + "".join(
        '<div class="d-col">' + "".join(f'<figure>{media(f, alt)}</figure>' for f in col) + "</div>" for col in cols) + "</div>"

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
     "I was one of two mechanical engineers on a jet-powered autonomous aircraft, taking it from system requirements and an early outer mold line to a manufacturable configuration. I owned the fuselage, payload and avionics bays, control surfaces, and propulsion interfaces. Every packaging decision traded against fuel volume, mass targets, and component access, so I worked from tolerance stack-ups, first-principles checks, and structural and aerodynamic analysis results.",
     "experience/aevex-icon.jpg", None, "Tampa, FL"),
    ("Summer 2025", "Phillips Connect", "Mechanical Engineering Intern",
     "I designed IP67 enclosures and silicone gaskets for telematics units on trucks and trailers. I ran structural and thermal FEA in NASTRAN across an 80 °C swing (−20 °C to 60 °C) to see how fastener preload and thermal expansion deform the housing and unload the gasket. Then I used immersion, vacuum, and pressure-decay tests to localize the microleaks.",
     "experience/04.jpg", "phillips-connect.html", "Irvine, CA"),
    ("Summer 2024", "MSI", "Business Innovation Intern",
     "I programmed a 6-axis robotic arm for pick-and-place, defining work coordinates and collision-free joint paths. I drew the motion-control and emergency-stop schematics for a stone slab cart, with six distance sensors feeding a variable-frequency drive. I also built a voice-driven search tool that turns a spoken request into a short list of matching stone.",
     "experience/05.jpg", "msi.html", "Orange, CA"),
    ("2022–2025", "Tustin Unified School District", "Robotics Coach",
     "I coached VEX teams on C++, PID control, autonomous routines, and CAD, from Title I schools building their first robot to World Championship qualifiers. I also helped run about 14 tournaments with 35+ teams each, as head referee, referee, head judge, and judge.",
     "experience/07.jpg", "tusd-robotics.html", "Tustin, CA"),
    ("Summers 2021–2024", "Tustin Public Schools Foundation", "Lead Robotics Intern",
     "Four summers teaching drivetrains, mechanisms, and the engineering design cycle across three class levels, from VEX IQ up to competition-ready VRC robots. As lead, I ran the daily technical planning meeting and coordinated about 50 mentors and instructors.",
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
    ("Structural Analysis", "NASTRAN stress and deformation under fastener preload and an 80 °C thermal swing"),
    ("Environmental Validation", "Immersion, vacuum, and pressure-decay testing to find and localize microleaks"),
]
ph_over = ('<div class="d-over">'
    "<p>I worked on the enclosures and seals for Phillips Connect’s telematics hardware, the units that ride on trucks and trailers: the Megatron, SolarNet, Cyclops, and door sensor.</p>"
    "<p>My summer moved between three things: production CAD and drawings in Inventor, NASTRAN simulations across an 80 °C swing (−20 °C to 60 °C), and IP67 leak testing. They’re really one problem: a seal only works while the gasket stays compressed, and temperature, bolt load, and housing stiffness all try to change that compression.</p></div>"
    '<ul class="d-focus">' + "".join(f"<li><h3>{e(a)}</h3><p>{e(b)}</p></li>" for a, b in PH_FOCUS) + "</ul>")
body = (d_hero("Phillips Connect", "Mechanical Engineering Intern · Summer 2025 · Irvine, CA",
               "Enclosures and seals for telematics hardware that rides on trucks and trailers.",
               ["Autodesk Inventor", "NASTRAN", "IP67 sealing"], "phillips/02.jpg", BACK_EXP) +
    d_sec("Overview", ph_over) +
    d_sec("Mechanical Design", d_split([
        ("The CAD", "I built and maintained production CAD in Autodesk Inventor for several products, including the full Megatron assembly: part models, assemblies, and the manufacturing, assembly, and purchasing drawings. Fit issues and test results went back in as revisions, so the CAD matched the real hardware."),
        ("The Seal", "I designed the enclosure architecture, gasket geometry, and fastening features around IP67. A gasket seals when its contact pressure stays above the fluid pressure all the way around the loop, so the number that matters is the minimum, not the average. Squeeze is the compressed fraction of the gasket’s free thickness: too little leaks, too much gives the silicone a permanent set. I also made gaskets in-house and tested them in real assemblies.", "squeeze = (t₀ − t) / t₀"),
        ("The Builds", "I machined test fixtures, retrofitted PCBs to compare spacing and wiring, and assembled units end to end. That led to changes in component spacing, wire routing, and ease of installation. I also made the rendered visuals and installation documents, and built the setups used to test camera accuracy across different units and distances.")],
        ["phillips/14.jpg"], "Phillips Connect CAD and drawings")) +
    d_sec("Structural Analysis", d_split([
        ("The Setup", "I used Autodesk NASTRAN to check enclosure stiffness, fastener loading, and deformation in the housings and gasket interfaces, under fastener preload and thermal expansion from −20 °C to 60 °C. For scale, a generic 300 mm plastic part (α ≈ 70 × 10⁻⁶ /°C) grows about 1.7 mm over that swing, while aluminum grows about 0.6 mm. Bolt dissimilar materials together and that mismatch turns into stress and warping.", "ΔL = α · L · ΔT,  ΔT = 80 °C"),
        ("What I Looked For", "Stress concentrations around the screws, and the housing bowing between them. Screws clamp at points but a gasket needs a continuous line load, so the span between two fasteners is where compression drops and a leak starts. Flange bending stiffness scales with thickness cubed, which is why small wall changes matter so much.", "F = T / (K · d),  I = b · h³ / 12"),
        ("What Changed", "The results drove adjustments to wall thickness, fillet geometry, and the features near the fasteners. I then checked the regions flagged in simulation against physical assemblies and environmental tests, to see if they lined up with the fit and sealing issues we were seeing.")],
        ["phillips/06.jpg", "phillips/07.jpg"], "NASTRAN simulation results", flip=True)) +
    d_sec("Environmental Validation", d_split([
        ("The Tests", "I ran 2-minute water-dunk tests and vacuum tests on the Megatron, SolarNet, Cyclops, and door sensor to check IP67 sealing under both immersion and a pressure difference. Pressure-decay data and visual inspection caught microleaks that the dunk tests missed. That makes sense on paper: IP67 immersion is 1 m of water, which is only about 9.8 kPa (1.4 psi), and surface tension can hold water out of a gap that air slips straight through. Pressure decay turns the leak into a rate you can compare between builds.", "P = ρ · g · h ≈ 9.8 kPa,  Q = V · ΔP / Δt"),
        ("The Fixes", "I matched each leak against the enclosure geometry, fastener placement, and deformation from the NASTRAN results. Assemblies were then reworked and retested to prove out changes to the gasket geometry, housing stiffness, and interface features, until sealing stayed consistent across temperature cycling and assembly variation.")],
        ["phillips/12.jpg", "phillips/18.jpg"], "Validation testing", pair=True)) +
    d_sec("Media Gallery", d_gallery([
        ["phillips/19.mp4", "phillips/10.jpg", "phillips/09.jpg", "phillips/03.jpg"],
        ["phillips/04.jpg", "phillips/05.jpg", "phillips/17.jpg"],
        ["phillips/16.jpg", "phillips/08.jpg", "phillips/11.jpg"]], "Phillips Connect") +
        d_pager(("experience.html", "All experiences", "Experiences"), ("msi.html", "Next experience", "MSI")), last=True))
page("phillips-connect.html", "Phillips Connect — Rhyan Shah", body, "Experiences",
     "Mechanical engineering internship at Phillips Connect: IP67 enclosures, NASTRAN analysis and leak testing.")

# ---------------------------------------------------------------- MSI
body = (d_hero("MSI", "Business Innovation Intern · Summer 2024 · Orange, CA",
               "Software and hardware: a sample-sorting robot arm, a voice-driven product finder, and a slab delivery cart.",
               ["Robot arm programming", "Voice search tool", "Cart design"], "msi/02.jpg", BACK_EXP) +
    d_sec("Overview", d_overview([
        "At MSI, I split my time between software and hardware: path planning on a 6-axis robot arm, a speech-to-product search tool, and the layout and control schematics for a cart that moves stone slabs."], [
        ("Sample Sorting Robot", "Programming a 6-axis arm to move material samples into bins"),
        ("Product Visualizer", "A voice-driven tool that helps sales reps find products during demos"),
        ("Slab Delivery Cart", "Layout, drive selection, and a six-sensor emergency stop for a cart that moves stone slabs")])) +
    d_sec("Sample Sorting Robot", d_split([
        ("The Job", "I programmed a 6-axis robotic arm to pick up material samples from one position and place them into designated bins, replacing manual sample handling. Six axes is the minimum for this to be fully general: a rigid body has six degrees of freedom, so six joints let the gripper reach any position in its workspace at any orientation, limits and singularities aside.", "(θ₁ … θ₆) → (x, y, z, roll, pitch, yaw)"),
        ("The Program", "I defined the work coordinates so every pick and place was relative to the station instead of the robot base, set joint paths that kept the arm clear of everything around it, and tuned the motion sequences. Then I tested it over repeated cycles and different sample positions, adjusting the program to improve repeatability and cut out unnecessary motion.")],
        ["msi/10.jpg", "msi/07.mp4"], "Sample sorting robot", pair=True)) +
    d_sec("Product Visualizer", d_split([
        ("Voice Search", "At trade shows and in-person demos, sales reps needed to get from a conversation to a product quickly. I built a lightweight program that takes a customer’s spoken request, like a color, finish, or application, and returns a short list of matching stone products instead of sending them through menus."),
        ("QR Codes", "I also explored linking individual products to MSI’s existing web visualizer through QR codes. Scanning a sample would pull that product up in a room scene right away, with no manual search on the website.")],
        ["msi/04.mp4"], "Product visualizer demo", flip=True, solo=True)) +
    d_sec("Slab Delivery Cart", d_split([
        ("The Design", "I laid out a cart for moving stone slabs through showrooms and work areas, then sourced and compared the components it would need."),
        ("The Controls", "I drew the system schematics for motion control and emergency stop, built around stability, predictable motion, and stopping safely in tight spaces. The E-stop uses six distance sensors, three in front and three in back, powered from the 24 V supply on the variable-frequency drive (VFD). Their signals share one line into the drive’s FWD/STOP input, so any single sensor can trigger a stop."),
        ("The Physics", "Stone is heavy and a slab stands tall, so braking is a tradeoff. Brake too gently and the stopping distance, which grows with speed squared, outruns the sensors. Brake too hard and the load tips: the limit is set by b, the horizontal distance from the center of mass to the front wheels, over h, its height.", "d = v · t + v² / 2a,  a < g · b / h"),
        ("Where It Landed", "It never became a production prototype, but it gave the project a clear design direction and surfaced the real limits on components, packaging, and safety before fabrication.")],
        ["msi/08.jpg", "msi/11.jpg"], "Slab cart schematics and components", pair=True)) +
    d_sec("Media Gallery", d_gallery([["msi/09.mp4"], ["msi/03.jpg", "msi/05.jpg"], ["msi/12.mp4"]], "MSI") +
        d_pager(("phillips-connect.html", "Previous", "Phillips Connect"), ("tusd-robotics.html", "Next experience", "TUSD Robotics")), last=True))
page("msi.html", "MSI — Rhyan Shah", body, "Experiences",
     "Business innovation internship at MSI: robotic sample sorting, a voice product finder, and a slab delivery cart.")

# ---------------------------------------------------------------- TUSD
body = (d_hero("TUSD Robotics", "Robotics Coach · 2022–2025 · Tustin Unified School District",
               "Coaching elementary and middle school VEX teams across the district, and helping run their tournaments.",
               ["VEX Robotics", "About 14 tournaments", "35+ teams per event"], "tusd/02.jpg", BACK_EXP) +
    d_sec("Overview", d_overview([
        "I coached elementary and middle school robotics teams at Heideman Elementary, Hicks Canyon Elementary, Utt Middle School, Orchard Hills Middle School, and others across the district. I also helped run the VEX tournaments they competed in."], [
        ("New Programs", "Some teams were at Title I schools starting robotics for the first time. With them, I focused on basic engineering concepts, a clear design process, and beginner programming."),
        ("Experienced Teams", "Others were already competing at the World Championship level. With them, the work shifted to refining mechanical designs, debugging code, and preparing for high-level matches.")])) +
    d_sec("Technical Mentorship", d_split([
        ("Building", "I took students from defining a problem through prototyping, building, and testing. I helped with machining and robot assembly, and introduced CAD in Inventor, Fusion 360, and SolidWorks as they needed it."),
        ("Programming", "I coached C++, PID control, and autonomous routines, working with teams to debug their code and refine their control logic until it was reliable enough for matches. PID is a great first taste of control theory: P pushes toward the target, D damps the overshoot, and I cleans up the steady-state error that friction leaves behind.", "u(t) = Kp·e + Ki·∫e dt + Kd·de/dt"),
        ("Notebooks & Judging", "I taught students to keep an engineering notebook, record why they made each design decision, and present their work in interviews."),
        ("How I Coached", "I tried not to hand out answers. I helped students break a problem into smaller steps, weigh the tradeoffs, and test their ideas for themselves.")],
        ["tusd/10.jpg"], "Coaching robotics students")) +
    d_sec("Program & Event Leadership", d_split([
        ("Running Tournaments", "I helped organize about 14 VEX tournaments with over 35 teams each, serving as head referee, referee, head judge, and judge. I also managed schedules and volunteers, helped with setup and teardown, and worked through rule disputes."),
        ("Teaching", "I wrote and taught lessons on STEM fundamentals, the engineering design process, and teamwork, adjusting them for each grade and experience level.")],
        ["tusd/06.jpg", "tusd/03.jpg"], "VEX tournaments", flip=True, pair=True)) +
    d_sec("Media Gallery", d_gallery([["tusd/08.jpg", "tusd/04.jpg"], ["tusd/07.jpg", "tusd/05.jpg", "tusd/11.jpg"], ["tusd/12.jpg", "tusd/09.jpg"]], "TUSD Robotics") +
        d_pager(("msi.html", "Previous", "MSI"), ("tpsf-academy.html", "Next experience", "TPSF Academy")), last=True))
page("tusd-robotics.html", "TUSD Robotics — Rhyan Shah", body, "Experiences",
     "Robotics coach for Tustin Unified School District: mentoring VEX teams and running tournaments.")

# ---------------------------------------------------------------- TPSF
body = (d_hero("TPSF Academy", "Lead Robotics Intern · Summers 2021–2024 · Tustin Public Schools Foundation",
               "Four summers teaching robotics to elementary and middle school students, and coordinating the program.",
               ["VEX IQ & VRC", "About 50 mentors", "Three class levels"], "tpsf/15.jpg", BACK_EXP) +
    d_sec("Overview", d_overview([
        "I spent four summers teaching robotics to elementary and middle school students at TPSF Summer Academy, an enrichment program run by a nonprofit that supports the district’s schools. For many of them, it was their first time doing robotics or engineering. By my last summer, I was helping coordinate the whole robotics program."], [])) +
    d_sec("Program and Instruction", d_split([
        ("Robotics 1", "The youngest students used VEX IQ to design and build robots that could play a past competition game. We focused on basic mechanical systems, teamwork, and improving the robot as they went."),
        ("Robotics 1.5", "This class introduced VEX Robotics Competition (VRC) through challenges like cone stacking and robot soccer. Students learned drivetrain control, mechanisms, and match strategy."),
        ("Robotics 2.0", "Middle schoolers went through the full engineering design cycle to build a competition-ready VRC robot, then put it to the test in a scrimmage before the new season."),
        ("My Role", "I worked across all three classes over the four summers, adjusting how I taught to each group’s skill level and project.")],
        ["tpsf/13.mp4", "tpsf/14.mp4", "tpsf/12.mp4"], "Robotics classes")) +
    d_sec("Mentor Coordination & Leadership", d_split([
        ("Lead Mentor", "In my final summer, and part of the one before it, I was the lead robotics student mentor. I helped coordinate the classes and kept about 50 mentors and instructors on the same page."),
        ("Before Class", "Each morning I led a planning session with the mentors to go over goals, lesson plans, and anything that went wrong the day before. I also helped plan the curriculum for the four-week and two-week programs."),
        ("During Class", "I floated between classrooms, checking in with instructors, helping with robot builds, troubleshooting code, and tracking down spare parts and tools."),
        ("Main Contact", "I was the go-to person for administrators, teachers, mentors, and students, and gave tours to guests and district representatives.")],
        ["tpsf/03.jpg", "tpsf/04.jpg"], "TPSF Summer Academy", flip=True)) +
    d_sec("Media Gallery", d_gallery([["tpsf/05.jpg", "tpsf/10.mp4", "tpsf/06.jpg"], ["tpsf/07.jpg", "tpsf/09.jpg"], ["tpsf/08.jpg", "tpsf/11.jpg"]], "TPSF Summer Academy") +
        d_pager(("tusd-robotics.html", "Previous", "TUSD Robotics"), ("projects.html", "Up next", "Projects")), last=True))
page("tpsf-academy.html", "TPSF Academy — Rhyan Shah", body, "Experiences",
     "Lead robotics intern at TPSF Summer Academy: teaching robotics and coordinating about 50 mentors.")

# ================================================================ PROJECTS
TILES = [
    ("VEX Robotics", "Robotics · 2016–2025", "Nine seasons, from VEX IQ in elementary school to leading my high school program.", "projects/04.jpg", "vex.html"),
    ("BFR Electromechanical", "Formula SAE · 2025–present", "Dashboard, driver impact defense system and sealed electronics enclosures for our combustion race car.", "projects/11.jpg", "bfr.html"),
    ("Horizontal-Axis Wind Turbine", "Mechanical design · 2026", "Designed, simulated and 3D printed. Produced 2.216 W at 4,200 RPM, about 11% above target.", "projects/13.jpg", None),
    ("WatchH2O", "Founder · 2024–2025", "A clip-on sink device that gives real-time water-use feedback, with ESP32 firmware written in C++.", "projects/07.jpg", None),
    ("BFR Engine Projects", "Formula SAE", "Shifting system work for our race car.", "projects/05.png", None),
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

# ---------------------------------------------------------------- VEX overview
def era(file, title, meta, paras, link, seasons):
    s = "".join(f'<a class="btn ghost sm" href="{link}#{re.sub(r"[^a-z]+", "-", n.lower()).strip("-")}">{e(n)}</a>' for n in seasons)
    return (f'<div class="era"><div class="eimg">{img(file, title)}</div><div class="text">'
            f'<p class="meta">{e(meta)}</p><h3>{e(title)}</h3>' + "".join(f"<p>{e(p)}</p>" for p in paras) +
            f'<h4>Explore seasons</h4><div class="seasons">{s}</div></div></div>')
body = (banner("vex/02.jpg", "VEX Robotics", back=BACK_PROJ, kicker="Competitive robotics · 2016–2025",
               lead="From simple builds in elementary school to leading design, development, and strategy as team captain.",
               facts=[("Seasons", "9"), ("World Championships", "Qualified"), ("Captain of", "6 teams, 48 members"), ("Stack", "Fusion 360, C++, PROS")]) +
    section(st("Overview") + '<div class="overview">'
        "<p>I have been involved in competitive robotics since elementary school, progressing from simple builds to full competition robots in high school. Over time, my role grew from learning the fundamentals of building and programming to leading design, development, and strategy.</p>"
        "<p>Each season built on the last. I moved from basic mechanisms to CAD, fabrication, and C++ programming, and later to custom PID control, odometry, and autonomous routines. The sections below follow that progression, with a closer look at each season.</p></div>") +
    section(
        era("vex/03.jpg", "VEX IQ", "2016–2019 · Fourth to sixth grade", [
            "I was introduced to robotics through VEX IQ in elementary school. Early on, the focus was on building simple robots that worked and preparing for local competitions, more than on performance or the design process.",
            "Qualifying for the VEX World Championship in my second year shifted my perspective. I moved from simply building a robot to thinking critically about design decisions, iteration, and strategy."],
            "vex-iq.html", ["Crossover", "Ringmaster", "Next Level"]) +
        era("vex/06.jpg", "Middle School", "2019–2021 · Seventh to eighth grade", [
            "Moving into the VEX Robotics Competition brought a new level of complexity to both robot design and strategy. Robots were larger, faster, and more mechanically demanding than in VEX IQ, and they required closer coordination between design, programming, and driving.",
            "I became more involved in the full development process, including drivetrain design, mechanism iteration, fabrication, and early programming. Testing and match results began to drive our designs, with more attention to reliability, cycle efficiency, and consistency. This was when I shifted from learning the basics to actively refining systems."],
            "vex-middle-school.html", ["Tower Takeover", "Change Up"]) +
        era("vex/04.jpg", "High School", "2021–2025 · Ninth to twelfth grade", [
            "By high school, the focus had shifted from individual mechanisms and match play to developing a full robot over an entire season. Performance, reliability, and strategy shaped our designs, and we spent much more time refining each system through testing and iteration.",
            "I worked across the full design-build-test cycle, including CAD in Fusion 360, fabrication, assembly, and programming in C++. My programming expanded into custom PID control, real-time odometry, and autonomous routines, with a focus on consistent, repeatable motion. We kept improving the mechanical systems using driver feedback, testing data, and match results.",
            "In my final two years, my role grew beyond my own robot. As team captain, I helped coordinate design reviews and build timelines, supported technical development across our teams, and helped guide competition strategy throughout the season."],
            "vex-high-school.html", ["Tipping Point", "Spin Up", "Over Under", "High Stakes"])) + pager(("projects.html", "All projects", "Projects"), ("vex-iq.html", "Start with", "VEX IQ")))
page("vex.html", "VEX Robotics — Rhyan Shah", body, "Projects",
     "Nine seasons of competitive VEX robotics, from VEX IQ to high school team captain.")

def season(name, meta, intro_, items, files, gal, flip):
    sid = re.sub(r"[^a-z]+", "-", name.lower()).strip("-")
    link = f'<p class="center"><a class="btn ghost sm" href="{gal}">View all photos &amp; videos</a></p>' if gal else ""
    text = f'<p class="meta">{e(meta)}</p>' + para(intro_) + blocks(items)
    return section(st(name, id_=sid) + split(text, mosaic(files, name + " season"), flip=not flip, extra=link))

# ---------------------------------------------------------------- VEX IQ
body = (banner("vex-iq/04.jpg", "VEX IQ", back=BACK_VEX, kicker="2016–2019 · Fourth to sixth grade",
               facts=[("Seasons", "Crossover, Ringmaster, Next Level"), ("Highlight", "Qualified for Worlds")]) +
    section(st("Overview") + '<div class="overview"><p>VEX IQ was my first real taste of engineering. I started in elementary school, building simple robots with my teammates and figuring things out as we went. It’s where I first learned the design process: come up with an idea, build it, watch it fail, and try again. I’ve been building things ever since.</p>'
            '<p class="center"><a class="btn ghost sm" href="gallery-vex-iq.html">View all photos &amp; videos</a></p></div>') +
    season("Crossover", "2016–2017 · Hicks Canyon Robotics Team",
        "I was in fourth grade, and this was my introduction to robotics. It was our first year, so the focus was on learning how the VEX program worked.",
        [("The Game", "Robots moved hexballs across the field, placed them in low and raised goals, and balanced on a bridge at the end of the match."),
         ("The Robot", "A simple clawbot with a four-motor chassis, a claw, and a lift. We ran the same robot the whole season."),
         ("My Role", "I was the builder and driver, learning how parts come together in the VEX program and what it takes to pilot a robot during competition.")],
        ["vex-iq/05.jpg", "vex-iq/06.jpg", "vex-iq/07.jpg"], "gallery-vex-iq.html", True) +
    season("Ringmaster", "2017–2018 · Second season",
        "This was the year we started realizing there was more to the competition and to engineering. We qualified for Worlds, which was an insanely eye-opening experience. It was inspiring to see people from all over the world contributing to something so similar, and it further fueled my passion.",
        [("The Game", "Robots scored colored rings on the floor and on posts."),
         ("The Robot", "We ran the meta intake system at the time. It took in rings, placed them on a stick, and then outtaked them onto the posts to score."),
         ("My Role", "I built the robot and programmed it. This was our first year trying programming, and we started with VEX block coding. It was also the first year we iterated on our robot, which taught me about the design process: how to analyze the challenges of our project and work on making notable improvements."),
         ("Awards", ["Excellence Award, TUSD Regionals", "Build Award, State Championship"])],
        ["vex-iq/11.jpg", "vex-iq/12.jpg", "vex-iq/13.jpg"], "gallery-vex-iq.html", False) +
    season("Next Level", "2018–2019 · Private team",
        "Our school didn’t offer VEX IQ in sixth grade, so we made our own private team. We had too much love for the game to stop. It was our last VEX IQ year, so we wanted to go out with a bang.",
        [("The Game", "Robots moved hubs into building zones, stacked them, and hung from a bar at the end of the match."),
         ("The Robot", "This was an insanely meta bot. It pushed four hubs at a time with a fifth in the two-bar lift, stacked them efficiently, and then hung from the bar."),
         ("My Role", "I was the primary builder and programmer for this robot. We were taking robotics super seriously by now, so I spent a lot of the season iterating on the build to get it to the full meta. For programming, we set up multiple programs to run sequentially, fully targeting autonomous skills."),
         ("Awards", ["2x Excellence Award, Regionals", "Tournament Champions, Regionals", "Robot Skills Champions, State Championship"])],
        ["vex-iq/08.jpg", "vex-iq/09.jpg", "vex-iq/10.jpg"], "gallery-vex-iq.html", True) + pager(("vex.html", "Overview", "VEX Robotics"), ("vex-middle-school.html", "Next era", "Middle School")))
page("vex-iq.html", "VEX IQ — Rhyan Shah", body, "Projects", "Three seasons of VEX IQ robotics: Crossover, Ringmaster and Next Level.")

# ---------------------------------------------------------------- Middle school
steps = ('<div class="steps"><div><h3>Build it.</h3><p>Start with a pile of parts and an idea</p></div>'
         '<div><h3>Break it.</h3><p>Usually by accident, mid-match</p></div>'
         '<div><h3>Fix it.</h3><p>Figure out why, then make it better</p></div></div>')
body = (banner("vex-ms/04.jpg", "Middle School", back=BACK_VEX, kicker="2019–2021 · Seventh to eighth grade",
               facts=[("Seasons", "Tower Takeover, Change Up"), ("Competition", "VEX Robotics Competition")]) +
    section(st("Overview") + '<div class="overview"><p>In seventh and eighth grade, we moved up from VEX IQ to the VEX Robotics Competition. This is where I learned iterative engineering: making mistakes, learning from them, and building on them to improve the robot throughout the entire season.</p></div>' +
            '<div style="margin-top:40px">' + steps + "</div>") +
    season("Tower Takeover", "2019–2020 · Seventh grade",
        "This was my first year in VRC, and my first time switching from plastic to metal pieces. I learned a ton about manufacturing, since we could actually edit and customize our parts.",
        [("The Game", "Robots scored cubes in goal zones and placed them in towers to raise the value of each color."),
         ("The Robot", "We ran the standard tray bot. It took in cubes, then tilted its tray vertical to score them. A two-bar lift arm scored in the towers."),
         ("My Role", "I was mainly on the building and strategy side. Since it was my first year, I wanted to take the chance to learn from those around me: how to design, how to build, and how to play the 2v2 game at the middle school level."),
         ("Awards", ["Tournament Champions, TUSD Regionals", "Tournament Finalists, San Diego Regionals", "Think Award, San Diego Regionals", "Amaze Award, Damien Regionals"])],
        ["vex-ms/05.jpg", "vex-ms/06.jpg", "vex-ms/07.jpg"], "gallery-middle-school.html", True) +
    season("Change Up", "2020–2021 · Eighth grade",
        "This was the COVID year, so sadly we didn’t compete. That didn’t stop us from continuing to design and develop our own systems and robots.",
        [("The Game", "Robots scored balls into nine goals and connected rows of them."),
         ("My Role", "My role became a lot more CAD heavy. Only a few of us could be there in person to build, so CAD was the only way we could keep up communication and keep designing together.")],
        ["vex-ms/10.jpg", "vex-ms/08.mp4", "vex-ms/09.mp4"], None, False) + pager(("vex-iq.html", "Previous era", "VEX IQ"), ("vex-high-school.html", "Next era", "High School")))
page("vex-middle-school.html", "Middle School Robotics — Rhyan Shah", body, "Projects", "Middle school VEX Robotics Competition seasons: Tower Takeover and Change Up.")

# ---------------------------------------------------------------- High school
body = (banner("vex-hs/02.jpg", "High School", back=BACK_VEX, kicker="2021–2025 · Ninth to twelfth grade",
               facts=[("Seasons", "4"), ("Role", "Team captain"), ("Led", "48 members, 6 teams"), ("Stack", "Fusion 360, C++, PROS")]) +
    section(st("Overview") + '<div class="overview"><p>In high school, robotics shifted from individual mechanisms to developing a full robot over an entire season. I worked through the design, build, and test cycle, from CAD in Fusion 360 to programming in C++, and served as team captain, helping lead 48 members across six teams.</p></div>') +
    season("Tipping Point", "2021–2022 · Ninth grade · 2496J",
        "This was our first year back from COVID, and also my introduction to high school VRC and the level of competition we would face.",
        [("The Game", "Robots moved mobile goals, scored rings on them, and elevated on platforms at the end of the match."),
         ("The Robot", "The robot started as a DR4B, then turned into a meta bot with a dual-sided intake that held up to three mobile goals at a time."),
         ("My Role", "My role was building for the team. At the same time, I was getting introduced to PROS programming for the first time, and to the level of customization that it provided."),
         ("Awards", ["Build Award, World Championship", "Tournament Semifinalists, World Championship", "Build Award, State Championship", "Excellence Award, Regionals", "2x Design Award, Regionals"])],
        ["vex-hs/08.jpg", "vex-hs/09.jpg", "vex-hs/10.mp4"], "gallery-tipping-point.html", True) +
    season("Spin Up", "2022–2023 · Tenth grade",
        "This is where I really started to take on the programming side, while also just trying to improve overall.",
        [("The Game", "Robots shot discs into high goals, spun rollers to their color, and covered field tiles at the end of the match."),
         ("The Robot", "We started with a standard flywheel, then experimented with punchers and a bunch of other ideas throughout the season."),
         ("My Role", "I took on more of the programming by learning PROS and tuning PID. I also experimented with new build styles for shooter games, like flywheels and catapults."),
         ("Awards", ["Create Award, World Championship", "2x Tournament Champions, Regionals"])],
        ["vex-hs/03.jpg", "vex-hs/04.jpg", "vex-hs/05.jpg"], "gallery-spin-up.html", False) +
    season("Over Under", "2023–2024 · Eleventh grade",
        "This is when I became captain and took on more leadership, turning years of work into something tangible.",
        [("The Game", "Robots scored triballs in goals and offensive zones, then elevated at the end of the match."),
         ("The Robot", "Our bot focused on match loading and was one of the top performing ones in California. We kept iterating on it throughout the season."),
         ("My Role", "As captain, I helped lead six teams through design reviews, competition strategy, and mentorship. On our own robot, I designed mechanisms in Fusion 360, helped build and rebuild them, and programmed six different autonomous routes using various PID controls."),
         ("Awards", ["Amaze Award, State Championship", "2x Design Award, Regionals"])],
        ["vex-hs/12.jpg", "vex-hs/11.jpg", "vex-hs/13.jpg"], "gallery-over-under.html", True) +
    season("High Stakes", "2024–2025 · Twelfth grade",
        "This was my last year in VEX, so I focused on mentoring our newer members and setting the program up for future years.",
        [("The Game", "Robots scored rings on stakes, placed mobile goals, and climbed a ladder at the end of the match."),
         ("The Robot", "We built a meta bot that scored rings on high stakes and mobile goals, with strong goal possession. Our philosophy was speed: everything had to be the fastest and most accurate."),
         ("My Role", "As captain, I helped lead 48 members across six teams and was a source of guidance for younger members. On our robot, we developed 6+ autonomous routes in PROS, with control loops on our two-bar lifts and chassis and PID tuned to under a degree of error. We also really locked in our skills runs."),
         ("Awards", ["Excellence Award, Regionals", "Judges Award, Regionals", "Innovate Award, Regionals"])],
        ["vex-hs/07.jpg", "vex-hs/06.jpg"], "gallery-high-stakes.html", False) + pager(("vex-middle-school.html", "Previous era", "Middle School"), ("projects.html", "Up next", "All projects")))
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

GALS = [
    ("gallery-vex-iq.html", "g-iq", "VEX IQ", "Robots, matches, and team moments from all three VEX IQ seasons.", ("vex-iq.html", "VEX IQ")),
    ("gallery-middle-school.html", "g-ms", "Middle School", "Robots, matches, and team moments from seventh grade.", ("vex-middle-school.html", "Middle School")),
    ("gallery-tipping-point.html", "g-tp", "Tipping Point", "Robots and team moments from ninth grade.", ("vex-high-school.html#tipping-point", "High School")),
    ("gallery-spin-up.html", "g-su", "Spin Up", "Robots and team moments from tenth grade.", ("vex-high-school.html#spin-up", "High School")),
    ("gallery-over-under.html", "g-ou", "Over Under", "Robots and team moments from eleventh grade.", ("vex-high-school.html#over-under", "High School")),
    ("gallery-high-stakes.html", "g-hs", "High Stakes", "Robots and team moments from twelfth grade.", ("vex-high-school.html#high-stakes", "High School")),
]
for fname, slug, name, sub, back in GALS:
    body = (banner(None, name + " gallery", kicker="Photos & videos", back=back, lead=sub) +
            section(gallery(amap_files(slug), name)))
    page(fname, f"{name} Gallery — Rhyan Shah", body, "Projects", f"{name} VEX robotics photos and videos.")

# ---------------------------------------------------------------- BFR
owns = ('<div class="focus">'
        '<div><h3>Dashboard</h3><p>The driver’s controls, switches, lights and display, packaged around the steering wheel and the driver’s sightlines.</p></div>'
        '<div><h3>Driver Impact Defense</h3><p>The driver impact defense system (DIDS), built to protect the driver in a crash.</p></div>'
        '<div><h3>Electrical Enclosures</h3><p>Water-resistant housings for the BSPD, PDM and IMU, sealed with custom silicone gaskets.</p></div></div>')
bfr_public = (
    overview("", [
        "Berkeley Formula Racing designs and builds a combustion Formula SAE race car. I lead mechanical design and integration for the electrical subsystem, so I design the parts that hold, protect and connect the car’s electronics.",
        "A bare circuit board won’t last long around water, heat and vibration, and it’s my job to make sure everything survives the track. That covers the dashboard, the driver impact defense system, the electrical enclosures, and the mounting, harness routing and sensor integration across the car."]) +
    section(st("What I Own") + owns) +
    section(st("Design & Review") + split(blocks([
        ("In CAD", "I drive the subsystem CAD and design reviews in SolidWorks. Most of the work is in the interfaces: every part I design has to fit around the chassis, suspension and wiring."),
        ("Across Teams", "I coordinate with the electrical, chassis and suspension teams to resolve structural, packaging, tolerance and serviceability constraints, so parts can still be reached once the car is built."),
        ("Proving It", "I use ANSYS and on-car testing to evaluate hardware under driving loads, then feed what I learn back into the next revision.")]),
        mosaic(["projects/10.jpg"], "BFR dashboard"))) +
    section(st("Electronics Enclosures") + split(blocks([
        ("The Job", "The electrical team hands me a circuit board, and I design the box around it. It has to keep out water and dust, handle heat, and stop vibration from cracking the board."),
        ("IMU (Motion Sensor)", "I designed this one to an IP67 target for water and dust."),
        ("Making Them", "I 3D print the boxes and seal them with custom silicone gaskets, then carry each design from prototype through final vehicle assembly.")]),
        mosaic(["bfr/02.jpg"], "Berkeley Formula Racing car on track"), flip=True)) +
    section(st("Fabrication") + '<div class="overview"><p>I build what I design. Vehicle hardware goes through carbon-fiber layups, foam molding, CNC machining and 3D printing before it ever reaches the car.</p></div>') +
    pager(("projects.html", "All projects", "Projects"), ("vex.html", "Next project", "VEX Robotics")))
body = (banner("bfr/02.jpg", "BFR Electromechanical", kicker="Berkeley Formula Racing · Aug 2025 – present", back=BACK_PROJ,
               lead="Mechanical design for the electrical subsystem of a combustion Formula SAE car.",
               facts=[("Role", "Lead Mechanical Engineer"), ("Subteam", "Electrical"), ("Tools", "SolidWorks, ANSYS"), ("Team result", "10th overall, FSAE Michigan 2026")]) +
        bfr_public)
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
page("bfr.html", "Berkeley Formula Racing — Rhyan Shah", body, "Projects",
     "Electromechanical design for Berkeley Formula Racing: driver impact protection, electronics enclosures and dashboard.")

print("done")
