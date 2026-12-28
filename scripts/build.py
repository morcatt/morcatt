"""Builds the profile README, its animated header and tv.json from profile.yml.

Run from the repository root: python3 scripts/build.py
The header comes in a light and a dark version; GitHub picks the one that matches the visitor's theme.
"""
import json
import pathlib
from html import escape

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
DATA = yaml.safe_load((ROOT / "profile.yml").read_text(encoding="utf-8"))

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
THEMES = {
    "light": dict(bg="#F6F8FC", panel="#FFFFFF", text="#0E1424", muted="#5A6478", line="#DCE2EE", grid="#E4E9F2",
                  accent="#2F55F5", green="#0E9F6E", warm="#E8641F", violet="#7C5CF0", amber="#D98A06", ink="#0E1424", redact="#1B2236"),
    "dark": dict(bg="#0F1422", panel="#161C2E", text="#E9EDF7", muted="#8B95AD", line="#263049", grid="#1A2134",
                 accent="#6B88FF", green="#2EE6A6", warm="#FF8A4C", violet="#A78BFA", amber="#F5B544", ink="#0F1422", redact="#2A3350"),
}
QUIET = "@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }"


def svg(width, height, style, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">'
            f"<title>{escape(title)}</title><style>{style} {QUIET}</style>{body}</svg>")


# ---------- header: a document goes in on the left, clean XML comes out on the right ----------
def header(t):
    p = DATA["person"]
    xml = ["<Invoice>", "  <ID>RE-2041</ID>", "  <Date>2026-11-03</Date>", "  <Total>1240.00</Total>", "  <Currency>EUR</Currency>", "</Invoice>"]
    cycle = 7
    keyframes = "".join(
        f"@keyframes x{i} {{ 0%, {30 + i * 7}% {{ opacity: 0; }} {34 + i * 7}%, 90% {{ opacity: 1; }} 100% {{ opacity: 0; }} }} .x{i} {{ animation: x{i} {cycle}s infinite; }}"
        for i in range(len(xml)))
    lines = p.get("terminal", [])
    slot, turn = 100 / max(len(lines), 1), 3.5 * max(len(lines), 1)
    term_css = "".join(
        f"@keyframes t{i} {{ 0%, {i * slot:.1f}% {{ opacity: 0; }} {i * slot + 2:.1f}%, {(i + 1) * slot - 2:.1f}% {{ opacity: 1; }} {(i + 1) * slot:.1f}%, 100% {{ opacity: 0; }} }} .t{i} {{ animation: t{i} {turn}s infinite; }}"
        for i in range(len(lines)))
    term = "".join(
        f'<text class="mono t{i}" x="66" y="276" font-size="14" fill="{t["muted"]}" opacity="{1 if i == 0 else 0}">$ {escape(l["cmd"])}'
        f'<tspan fill="{t["accent"]}">  # {escape(l["note"])}</tspan></text>'
        for i, l in enumerate(lines))
    # each greeting is typed out letter by letter next to its language tag, then the next one takes over
    hellos = p.get("greetings", [])
    slot, per_char, char_w = 2.0, 0.07, 18
    cycle_g, share, last = slot * len(hellos), 100 / max(len(hellos), 1), len(hellos) - 1
    hello_css, hello = ".cover { display: inline; } @media (prefers-reduced-motion: reduce) { .cover { display: none; } }", ""
    for i, g in enumerate(hellos):
        a, b = i * share, (i + 1) * share
        typed = a + len(g["text"]) * per_char / cycle_g * 100
        hello_css += (f"@keyframes g{i} {{ 0%, {a:.2f}% {{ opacity: 0; }} {a + .6:.2f}%, {b - .8:.2f}% {{ opacity: 1; }} {b:.2f}%, 100% {{ opacity: 0; }} }}"
                      f".g{i} {{ animation: g{i} {cycle_g}s infinite; }}"
                      f"@keyframes c{i} {{ 0%, {a:.2f}% {{ transform: translateX(0); animation-timing-function: steps({len(g['text'])}, end); }} {typed:.2f}%, 100% {{ transform: translateX({len(g['text']) * char_w}px); }} }}"
                      f".c{i} {{ animation: c{i} {cycle_g}s infinite; }}")
        color = t["green"] if i == last else t["text"]
        hello += (f'<g class="g{i}" opacity="{1 if i == 0 else 0}">'
                  f'<rect x="66" y="55" width="42" height="26" rx="7" fill="none" stroke="{t["green"] if i == last else t["accent"]}" stroke-width="1.5"/>'
                  f'<text class="mono" x="87" y="73" font-size="12" font-weight="700" text-anchor="middle" fill="{t["green"] if i == last else t["accent"]}">{escape(g["lang"])}</text>'
                  f'<text class="mono" x="122" y="78" font-size="30" font-weight="600" fill="{color}">{escape(g["text"])}</text>'
                  f'<g class="cover c{i}"><rect x="120" y="46" width="440" height="42" fill="{t["bg"]}"/><rect x="120" y="46" width="440" height="42" fill="url(#dots)"/>'
                  f'<rect class="caret" x="121" y="52" width="3" height="32" fill="{color}"/></g></g>')
    style = (f"text {{ font-family: {SANS}; }} .mono {{ font-family: {MONO}; }}" + term_css + hello_css +
             f"@keyframes scan {{ 0% {{ transform: translateY(0); opacity: 0; }} 8% {{ opacity: 1; }} 40% {{ transform: translateY(118px); opacity: 1; }} 46%, 100% {{ transform: translateY(118px); opacity: 0; }} }}"
             f".scan {{ animation: scan {cycle}s infinite; }}"
             f"@keyframes chip {{ 0%, 12% {{ transform: translateX(0); opacity: 0; }} 18% {{ opacity: 1; }} 44% {{ transform: translateX(150px); opacity: 1; }} 50%, 100% {{ transform: translateX(150px); opacity: 0; }} }}"
             f".chip {{ animation: chip {cycle}s infinite; }}"
             f"@keyframes ring {{ 0%, 100% {{ opacity: .25; }} 50% {{ opacity: 1; }} }} .ring {{ animation: ring 1.6s infinite; }}"
             f"@keyframes blink {{ 50% {{ opacity: 0; }} }} .caret {{ animation: blink 1s steps(1) infinite; }}" + keyframes)
    chips = "".join(
        f'<rect class="chip" style="animation-delay:{i * 0.35:.2f}s" x="770" y="{142 + (i % 3) * 14}" width="{18 + (i % 2) * 10}" height="8" rx="4" fill="{t[["accent", "green", "warm"][i % 3]]}"/>'
        for i in range(5))
    doc_lines = "".join(f'<rect x="672" y="{132 + i * 16}" width="{[70, 52, 64, 40, 58, 30][i]}" height="6" rx="3" fill="{t["line"]}"/>' for i in range(6))
    xml_lines = "".join(
        f'<text class="mono x{i}" x="958" y="{122 + i * 22}" font-size="13" fill="{t["accent"] if not line.startswith(" ") else t["text"]}">{escape(line)}</text>'
        for i, line in enumerate(xml))
    body = f"""
<defs><pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="{t['grid']}"/></pattern>
<clipPath id="doc"><rect x="656" y="92" width="112" height="150" rx="12"/></clipPath></defs>
<rect width="1200" height="320" rx="28" fill="{t['bg']}"/><rect width="1200" height="320" rx="28" fill="url(#dots)"/>
{hello}
<text x="64" y="144" font-size="66" font-weight="800" fill="{t['text']}" letter-spacing="-1.5">{"I'm " if hellos else ""}{escape(p['name'])}.</text>
<text x="66" y="190" font-size="28" font-weight="600" fill="{t['accent']}">{escape(p['headline'])}</text>
<text x="66" y="228" font-size="22" fill="{t['muted']}">{escape(p['role'])}</text>
{term}
<rect x="656" y="92" width="112" height="150" rx="12" fill="{t['panel']}" stroke="{t['line']}" stroke-width="1.5"/>
<rect x="672" y="106" width="34" height="14" rx="4" fill="{t['warm']}"/><text x="676" y="117" font-size="10" font-weight="700" fill="#fff">PDF</text>
{doc_lines}
<g clip-path="url(#doc)"><rect class="scan" x="656" y="96" width="112" height="3" fill="{t['accent']}"/></g>
{chips}
<circle class="ring" cx="860" cy="160" r="30" fill="none" stroke="{t['accent']}" stroke-width="2"/>
<circle cx="860" cy="160" r="21" fill="{t['panel']}" stroke="{t['line']}" stroke-width="1.5"/>
<text class="mono" x="860" y="165" font-size="13" font-weight="700" text-anchor="middle" fill="{t['accent']}">{{ }}</text>
<rect x="938" y="92" width="226" height="150" rx="12" fill="{t['panel']}" stroke="{t['line']}" stroke-width="1.5"/>
{xml_lines}
"""
    return svg(1200, 320, style, body, f"Hello, I'm {p['name']}. {p['headline']} {p['role']}")


def picture(name, alt):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
            f'<img src="assets/{name}-light.svg" alt="{escape(alt)}" width="100%"></picture>')


def readme():
    p = DATA["person"]
    links = " · ".join(f'<a href="{l["url"]}"><b>{l["label"]}</b></a>' for l in p["links"])
    projects = "\n".join(
        f"- **[{x['name']}]({x['url']})** · {x['line']}" + ("" if x["stage"] == "live" else f" · *{x['stage']}*")
        for x in DATA["projects"] if not x.get("private"))
    return f"""<p align="center">{picture("header", f"{p['name']}: {p['headline']}")}</p>

<p align="center">{links}</p>

{p['plain']}

> **Now:** {p['now']}

### Projects

{projects}
"""


# ---------- Morcatt TV: channels and tapes for morcatt.github.io ----------
def tv():
    data = DATA.get("tv") or {}
    products = [x for x in DATA["projects"] if x.get("category") == "product" and not x.get("private")]
    email = next((l["url"][7:] for l in DATA["person"]["links"] if l["url"].startswith("mailto:")), "")
    channels = []
    for ch in data.get("channels", []):
        ch = dict(ch)
        if ch["name"] == "PRODUCTS":
            ch.setdefault("title", "Morcatt Labs")
            ch["list"] = [f"{x['name']} · {x['stage']}" for x in products]
            ch.setdefault("link", ["github.com/morcatt-labs", "https://github.com/morcatt-labs"])
        if ch["name"] == "CONTACT" and email:
            ch["lines"] = list(ch.get("lines", [])) + [email]
        channels.append(ch)
    return {"channels": channels, "tapes": data.get("tapes", [])}


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    for theme, colors in THEMES.items():
        (ASSETS / f"header-{theme}.svg").write_text(header(colors), encoding="utf-8")
    (ROOT / "README.md").write_text(readme(), encoding="utf-8")
    if DATA.get("tv"):
        (ROOT / "tv.json").write_text(json.dumps(tv(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("built README.md, the header and tv.json")
