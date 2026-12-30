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
- Keep the identity from the original Canva site:
  - white page and black ink
  - Literata serif held at low optical size (`font-optical-sizing:none`, `opsz` 14–24)
  - Inter for UI text
  - a short light-blue rule (`#6fb3e0`) above section titles
  - black-framed portrait photos
- Clean and editorial. No loud accent colours, offset shadows, or gimmicks: the user rejected an early version built that way as "really ugly".
- Facts and copy must come from the user's own text. Don't invent achievements.
- Every change must work on phone, tablet and desktop.

## Open items
- The BFR page still shows the user's `[FILL IN: ...]` prompts as dashed notes.
- These projects have no page yet and show "Page coming soon": WatchH2O, CubeSat, StudyBot, Attendance, Wind Turbine, BFR Engine.
- The original Canva site (rhyanshah.my.canva.site) is still published.
