# Rhyan Shah portfolio

Live at https://rhyanshah.github.io. GitHub Pages serves the root of the `main` branch of `rhyanshah/rhyanshah.github.io`.

## How it works
- All page content lives in `_src/build.py`. Run `python -P _src\build.py` to regenerate every `*.html` file. Edit the script, never the HTML files directly.
  - Use `-P`, not `-I`: Pillow is installed in the user site-packages.
- Shared styling is in `styles.css`. The nav, mobile menu, lightbox and scroll-in motion are in `script.js`.
- Media lives in `assets/<page>/NN.jpg|mp4`. Each video has a `NN.poster.jpg`.
- To preview: `python -m http.server 5173 --bind 127.0.0.1`, then open http://127.0.0.1:5173.
  - For phone and tablet frames, open `/_preview.html?p=<page>.html`.
- To publish: rebuild, then `git add -A`, `git commit -m "..."` and `git push`. The live site updates in about a minute.
  - gh is at `C:\Program Files\GitHub CLI\gh.exe`.

## Design rules (the user cares a lot about aesthetics)
- Direction, set 2026-12-30: quiet, editorial, engineered, with a level of sophistication. It should not copy the old Canva site; the user called that "me without any direction".
  - Warm paper `#f6f4ef`, near-black ink `#161513`, hairline rules, and one deep-blue accent `#2c5c88` used sparingly.
  - Fonts: Instrument Serif for display (italic for personal touches such as "Rhyan *Shah*"), Hanken Grotesk for body, IBM Plex Mono only for dates, meta and figure notes.
  - Every section opens with a 1px ink hairline and a serif title (`.hd` / `.st`).
  - Photos are frameless with a 2px radius. Projects on the home page are large alternating features.
- The user is humble and quiet. Never add boastful banners, stat counters, "incoming at" lines, logo walls or big CTA buttons. Resume and LinkedIn are understated text links, and Resume stays out of the header.
- Avoid generic AI-template ("claudesque") touches: grey kicker labels with dash lines, glass blur, numbered tiles, ↗ arrows, Inter, emoji, filler copy.
- Facts and copy must come from the user's own text, including their resume. Never invent captions or achievements.
- The site should show their personality: hobbies live in "Off the clock". Photos placed at `assets/life/<slug>.jpg` appear there automatically.
- Every change must work on phone, tablet and desktop.

## Open items
- BFR page: the user's `[FILL IN: ...]` prompts are hidden on the public site. Set `SHOW_DRAFTS = True` to see them.
- These projects have no page yet and show "Write-up in progress": WatchH2O, CubeSat, StudyBot, Attendance, Wind Turbine, BFR Engine.
- The original Canva site (rhyanshah.my.canva.site) is still published.
## Photo crops
- Photos on the experience, projects and VEX overview pages are cropped to match the user's Canva framing, or tighter. Uncropped originals are in `C:\Users\rhyan\portfolio-removed\originals`, outside the repo. Don't restore full frames: some show title blocks or software UI.
- In Canva's page data, `A` is top and `B` is left.
