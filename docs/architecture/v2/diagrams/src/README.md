# Diagram sources

Each diagram is generated as an editable draw.io file by a small Python script, so layout changes are reviewable as code. The .drawio files open directly in draw.io (desktop or diagrams.net) and can be edited there; if you edit one by hand, the script no longer matches it.

| Step | Command |
| --- | --- |
| Generate one diagram | `python3 d02.py ../02-dfd-level1.drawio` |
| Generate the three sequence diagrams | `python3 dseq.py ..` |
| Render PNG previews and check labels for overlaps | `node render.js ../*.drawio` |

`render.js` uses Playwright with the draw.io viewer script `viewer-static.min.js` from the jgraph/drawio repository (not committed; place it next to `render.js`). It renders each file at twice its size and fails if any two labels overlap. `dio.py` also reports shapes that overlap each other or cross a group edge.

Palette: light grey nodes (#f1f3f5), white stores (#ffffff), dark slate outlines (#343a40), red dashed outlines (#c92a2a) for trust boundaries only, grey groups (#f8f9fa, #868e96) for accounts, networks and services. PNGs have a white background so they read in light and dark mode.
