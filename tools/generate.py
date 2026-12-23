# -*- coding: utf-8 -*-
"""Generate Wave 1 life apps, catalogue, manifest, README, contact sheet."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from apps_data import APPS
from core_template import render_app
from vault_template import render_vault

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPS_DIR = os.path.join(ROOT, "apps")
os.makedirs(APPS_DIR, exist_ok=True)

manifest = []
for i, cfg in enumerate(APPS, 1):
    fname = f"{i:02d}-{cfg['id']}.html"
    html = render_vault(cfg) if cfg.get("special") == "vault" else render_app(cfg)
    with open(os.path.join(APPS_DIR, fname), "w", encoding="utf-8") as f:
        f.write(html)
    manifest.append({"n": i, "id": cfg["id"], "name": cfg["name"], "family": cfg["family"],
                     "tagline": cfg["tagline"], "file": f"apps/{fname}", "icon": cfg["icon"],
                     "accent": cfg["accent"], "accent2": cfg["accent2"],
                     "view": cfg.get("view", "cards"), "chart": cfg.get("chart", "bars"),
                     "tool": cfg["tool"]["title"], "special": cfg.get("special"),
                     "bytes": len(html.encode())})

with open(os.path.join(ROOT, "manifest.json"), "w", encoding="utf-8") as f:
    json.dump({"family": "Wave 1 — Everyday Life", "licence": "MIT", "count": len(manifest),
               "offline": True, "apps": manifest}, f, indent=2, ensure_ascii=False)

# ---- Catalogue index.html (searchable, filterable) ----
families = sorted({a["family"] for a in manifest})
cards = "".join(f"""
<article class="card" data-name="{a['name'].lower()} {a['tagline'].lower()}" data-family="{a['family']}">
 <div class="swatch" style="background:linear-gradient(135deg,{a['accent']},{a['accent2']})"><span>{a['icon']}</span></div>
 <div class="body"><div class="fam">{a['family']} · #{a['n']:02d}</div><h2>{a['name']}</h2>
 <p>{a['tagline']}</p><p class="tool">Studio: {a['tool']}</p>
 <a class="open" href="{a['file']}">Open app →</a></div></article>""" for a in manifest)
fam_opts = "".join(f"<option>{f}</option>" for f in families)
index = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Wave 1 — Everyday Life Apps ({len(manifest)} free offline apps)</title>
<meta name="description" content="{len(manifest)} free, private, offline everyday-life apps. One HTML file each, MIT licence.">
<style>
*{{box-sizing:border-box}}body{{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:#f6f4ef;color:#1c1e26}}
.wrap{{max-width:1180px;margin:0 auto;padding:28px 16px 64px}}
h1{{font-size:clamp(2rem,6vw,3.2rem);margin:.1em 0;letter-spacing:-.02em}}
.sub{{color:#5d6274;max-width:680px;font-size:1.05rem}}
.toolbar{{display:flex;gap:10px;flex-wrap:wrap;margin:22px 0}}
input,select{{padding:12px 14px;border:1px solid #ddd6c4;border-radius:12px;font:inherit;background:#fff;min-height:48px}}
input{{flex:1 1 260px}}:focus-visible{{outline:3px solid #0f766e;outline-offset:2px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(265px,1fr));gap:16px}}
.card{{background:#fff;border:1px solid #e6e0cf;border-radius:18px;overflow:hidden;display:flex;flex-direction:column}}
.swatch{{height:92px;display:grid;place-items:center}}.swatch span{{font-size:2.6rem;filter:drop-shadow(0 4px 8px rgba(0,0,0,.25))}}
.body{{padding:16px;display:flex;flex-direction:column;gap:6px;flex:1}}
.fam{{font-size:.72rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:#8a7f5c}}
h2{{margin:0;font-size:1.15rem}}p{{margin:0;color:#454a5c}}.tool{{font-size:.86rem;color:#7a7f92}}
.open{{margin-top:auto;padding-top:10px;font-weight:800;color:#0f766e;text-decoration:none}}
.empty{{display:none;text-align:center;color:#5d6274;padding:40px}}
footer{{color:#5d6274;margin-top:36px;font-size:.92rem}}
</style></head><body><div class="wrap">
<div style="font-weight:800;letter-spacing:.14em;text-transform:uppercase;font-size:.75rem;color:#0f766e">Free · Offline · Private · MIT</div>
<h1>Wave 1 — Everyday Life</h1>
<p class="sub">{len(manifest)} standalone apps for money, food, health, home, family, transport and learning.
Each is a single HTML file: open it from disk (<code>file://</code>), no account, no tracking, your data stays in your browser.
Export JSON from any app as a backup.</p>
<div class="toolbar" role="search">
<input id="q" type="search" placeholder="Search apps… (budget, sleep, bike…)" aria-label="Search apps">
<select id="fam" aria-label="Filter by family"><option>All families</option>{fam_opts}</select>
<span id="count" aria-live="polite" style="align-self:center;font-weight:700"></span></div>
<div class="grid" id="grid">{cards}</div>
<p class="empty" id="empty">No app matches — try another word.</p>
<footer>Health-related apps are journals/reminders only, never diagnosis or medical advice.
Weather live mode uses the free Open-Meteo API (no key, non-commercial free tier) only when you ask; manual mode works offline.
Password Vault encrypts locally with WebCrypto (AES-256-GCM). MIT licence — use, copy, remix freely.</footer>
</div><script>
const q=document.querySelector('#q'),fam=document.querySelector('#fam');
function apply(){{const s=q.value.toLowerCase();let n=0;
 document.querySelectorAll('.card').forEach(c=>{{const ok=(!s||c.dataset.name.includes(s))&&(fam.value==='All families'||c.dataset.family===fam.value);
 c.style.display=ok?'':'none';if(ok)n++}});
 document.querySelector('#count').textContent=n+' app(s)';
 document.querySelector('#empty').style.display=n?'none':'block'}}
q.addEventListener('input',apply);fam.addEventListener('change',apply);apply();
</script></body></html>"""
with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
    f.write(index)

# ---- Contact sheet (SVG previews from real palettes/icons; labelled as previews) ----
cols, cw, ch = 6, 300, 210
rows = (len(manifest) + cols - 1) // cols
tiles = []
for i, a in enumerate(manifest):
    x, y = (i % cols) * cw, (i // cols) * ch
    name = a["name"].replace("&", "&amp;")
    family = a["family"].replace("&", "&amp;")
    tiles.append(f"""<g transform="translate({x},{y})">
<rect x="8" y="8" width="{cw-16}" height="{ch-16}" rx="18" fill="#ffffff" stroke="#e2ded2"/>
<rect x="8" y="8" width="{cw-16}" height="96" rx="18" fill="{a['accent']}"/>
<rect x="8" y="70" width="{cw-16}" height="34" fill="{a['accent2']}" opacity="0.55"/>
<text x="{cw//2}" y="66" font-size="44" text-anchor="middle">{a['icon']}</text>
<text x="24" y="140" font-family="system-ui,sans-serif" font-size="19" font-weight="700" fill="#1c1e26">{name}</text>
<text x="24" y="164" font-family="system-ui,sans-serif" font-size="13" fill="#5d6274">{family} · {a['view']} · {a['chart']} chart</text>
<text x="24" y="186" font-family="system-ui,sans-serif" font-size="12" fill="#8a7f5c">#{a['n']:02d} · {a['bytes']//1024} KB · offline</text></g>""")
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{cols*cw}" height="{rows*ch+50}" '
       f'viewBox="0 0 {cols*cw} {rows*ch+50}"><rect width="100%" height="100%" fill="#f6f4ef"/>'
       f'<text x="16" y="34" font-family="system-ui,sans-serif" font-size="24" font-weight="800" fill="#1c1e26">'
       f'Wave 1 — Everyday Life · {len(manifest)} apps (identity previews; open index.html for the real apps)</text>'
       + "".join(tiles) + "</svg>")
with open(os.path.join(ROOT, "contact-sheet.svg"), "w", encoding="utf-8") as f:
    f.write(svg)

# ---- README (English) ----
lines = [f"""# Wave 1 — Everyday Life Apps

{len(manifest)} free, private, offline apps for daily life. Each app is **one standalone HTML file**
in [`apps/`](apps/) — no build step, no account, no tracking, no paid dependency, no CDN.
Open [`index.html`](index.html) to browse/search the catalogue, or open any app file directly
(double-click works: everything runs from `file://`).

**Licence: MIT** — use, copy, modify and share freely.

## What every app gives you

- Real domain logic (not a mockup): a specific **Studio tool** per app (calculators, simulators,
  generators), computed stats, an SVG chart, search + category/status filters + sorting.
- Full CRUD with validation, duplicate, mark-done, **undo**, empty states and error messages.
- **localStorage persistence** with realistic demo data, **JSON export/import**, demo reset, print view.
- Responsive mobile layout, keyboard shortcuts (`/` search, `N` new), ARIA labels, focus rings,
  `prefers-reduced-motion` support, and a distinct visual identity per app.

## Special apps

- **Local Password Vault** — PBKDF2-SHA256 (210k iterations) + AES-256-GCM via WebCrypto.
  Only ciphertext is stored; export/import moves the encrypted blob. No recovery by design.
- **Weather Day Planner** — optional live forecast from the free, key-less
  [Open-Meteo](https://open-meteo.com) API, only when you press the button; manual mode is fully offline.
  Licence caveat: the code is MIT, but Open-Meteo's free API tier is **non-commercial only**
  (data CC BY 4.0) — commercial reuse must use manual mode, a paid plan, or another provider.
- **Focus Timer Log** — a real in-tab countdown.
- Health apps (sleep, mood, medication reminders, hydration) are journals/reminders only —
  **never diagnosis or medical advice**.

## The apps

| # | App | Family | Studio tool |
|---|-----|--------|-------------|"""]
for a in manifest:
    lines.append(f"| {a['n']} | [{a['name']}]({a['file']}) | {a['family']} | {a['tool']} |")
lines.append("""
## Run the tests

```bash
node tools/test_apps.mjs   # extracts each app's core logic and tests it
python3 tools/generate.py  # regenerate all apps + catalogue + manifest
```

Tests cover, per app: seed/demo integrity, validation, add/update/delete/duplicate/toggle,
undo, persistence round-trip through a storage shim, search/filter/sort, stats, chart data,
the Studio tool formula, and JSON export/import. The vault is tested with real WebCrypto
encrypt/decrypt, wrong-password rejection, generator and strength scoring.
See `TEST_REPORT.md` for the latest run.

## Honest limits

- Data lives in one browser profile (`localStorage`): clearing site data erases it — export JSON backups.
- No sync, no multi-user, no notifications when the tab is closed (a static file cannot do those).
- Estimates (carbon, energy, portions, compound growth…) show their factors and are guides, not advice.
- The vault protects data at rest; an unlocked device or a weak master password remains attackable.

## Structure

```
index.html          searchable catalogue
apps/               the standalone apps (01-*.html …)
manifest.json       machine-readable catalogue
contact-sheet.svg   identity previews
tools/              generator + app definitions + tests (MIT)
TEST_REPORT.md      latest automated test run
```
""")
with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
with open(os.path.join(ROOT, "LICENSE"), "w", encoding="utf-8") as f:
    f.write("MIT License\n\nCopyright (c) 2026 Wave 1 contributors\n\nPermission is hereby granted, free of charge, "
            "to any person obtaining a copy of this software and associated documentation files (the \"Software\"), "
            "to deal in the Software without restriction, including without limitation the rights to use, copy, "
            "modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit "
            "persons to whom the Software is furnished to do so, subject to the following conditions:\n\n"
            "The above copyright notice and this permission notice shall be included in all copies or substantial "
            "portions of the Software.\n\nTHE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, EXPRESS "
            "OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR "
            "PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY "
            "CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, "
            "OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.\n")
print(f"generated {len(manifest)} apps")
