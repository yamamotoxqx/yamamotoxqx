"""Build Hidamari-style SVG assets for the GitHub profile README."""
import base64, io, os, re, sys
from xml.sax.saxutils import escape
from fontTools.ttLib import TTFont
from fontTools import subset

NM = os.path.join(os.path.dirname(__file__), "node_modules")
FONT_FILES = {
    "zm": f"{NM}/@expo-google-fonts/zen-maru-gothic/900Black/ZenMaruGothic_900Black.ttf",
    "lb": f"{NM}/@expo-google-fonts/line-seed-jp/700Bold/LINESeedJP_700Bold.ttf",
    "lr": f"{NM}/@expo-google-fonts/line-seed-jp/400Regular/LINESeedJP_400Regular.ttf",
}
FAMILY = {"zm": "HZm", "lb": "HLb", "lr": "HLr"}
_tt = {k: TTFont(v) for k, v in FONT_FILES.items()}

THEMES = {
    "light": dict(base="#fbf6e6", surf="#f3ebd3", text="#3d3832", muted="#857c6e",
                  accent="#f6c945", accent_soft="#fbe39a", on_accent="#3d3832", glow=".22"),
    "dark": dict(base="#252525", surf="#303030", text="#ededed", muted="#a6a6a6",
                 accent="#f6c945", accent_soft="#5a4c22", on_accent="#2a2620", glow=".08"),
}


def measure(text, font, size):
    tt = _tt[font]
    cmap = tt.getBestCmap(); hmtx = tt["hmtx"]; upm = tt["head"].unitsPerEm
    return sum(hmtx[cmap.get(ord(c), cmap[ord(" ")])][0] for c in text) * size / upm


class Doc:
    def __init__(self, w, h, theme):
        self.w, self.h, self.t = w, h, THEMES[theme]
        self.body, self.css = [], []
        self.used = {k: set() for k in FONT_FILES}

    def text(self, x, y, s, font, size, fill, extra="", anchor="start"):
        self.used[font].update(s)
        self.body.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FAMILY[font]}" font-size="{size}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{escape(s)}</text>')

    def add(self, s):
        self.body.append(s)

    def fontfaces(self):
        out = []
        for k, chars in self.used.items():
            if not chars:
                continue
            opts = subset.Options(); opts.flavor = "woff2"; opts.layout_features = ["*"]
            opts.name_IDs = []; opts.notdef_outline = True
            f = TTFont(FONT_FILES[k])
            sub = subset.Subsetter(opts); sub.populate(text="".join(chars)); sub.subset(f)
            buf = io.BytesIO(); f.flavor = "woff2"; f.save(buf)
            b64 = base64.b64encode(buf.getvalue()).decode()
            out.append(f"@font-face{{font-family:{FAMILY[k]};src:url(data:font/woff2;base64,{b64}) format('woff2');}}")
        return "".join(out)

    def render(self, title):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{escape(title)}">'
                f'<title>{escape(title)}</title><style>{self.fontfaces()}{"".join(self.css)}</style>'
                + "".join(self.body) + "</svg>")


COMMON_CSS = """
.up{animation:up .9s cubic-bezier(.2,.8,.2,1) both}
@keyframes up{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
.pop{animation:pop .6s cubic-bezier(.3,1.4,.5,1) both;transform-box:fill-box;transform-origin:center}
@keyframes pop{from{opacity:0;transform:scale(.7)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def heading(d, x, y, label):
    """Section title with a highlighter stroke behind the lower half."""
    t = d.t
    w = measure(label, "zm", 34)
    d.add(f'<rect class="hl" x="{x-6}" y="{y-14}" width="{w+12}" height="16" rx="8" fill="{t["accent_soft"]}"/>')
    d.text(x, y, label, "zm", 34, t["text"])
    d.css.append(".hl{animation:hl 1s .2s cubic-bezier(.2,.8,.2,1) both;transform-box:fill-box;transform-origin:left}"
                 "@keyframes hl{from{transform:scaleX(0)}to{transform:none}}")


# ---------------------------------------------------------------- header
def header_sun(theme):
    t = THEMES[theme]
    d = Doc(840, 290, theme)
    d.css.append(COMMON_CSS + """
.spin{animation:spin 48s linear infinite;transform-origin:690px 135px}
@keyframes spin{to{transform:rotate(360deg)}}
.glow{animation:glow 5s ease-in-out infinite;transform-origin:690px 135px}
@keyframes glow{50%{transform:scale(1.1)}}
.bob{animation:bob 6s ease-in-out infinite;transform-box:fill-box}
@keyframes bob{50%{transform:translateY(-10px)}}
.tw{animation:tw 2.6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
@keyframes tw{50%{transform:scale(.7) rotate(45deg)}}
.wave{animation:wave 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:70% 80%}
@keyframes wave{0%,60%,100%{transform:rotate(0)}10%,30%{transform:rotate(16deg)}20%,40%{transform:rotate(-8deg)}}
""")
    d.add(f'<rect width="840" height="290" rx="36" fill="{t["base"]}"/>')
    # sun
    d.add(f'<circle class="glow" cx="690" cy="135" r="105" fill="{t["accent"]}" opacity="{t["glow"]}"/>')
    rays = "".join(
        f'<rect x="684" y="30" width="12" height="26" rx="6" fill="{t["accent"]}" transform="rotate({i*30} 690 135)"/>'
        for i in range(12))
    d.add(f'<g class="spin">{rays}</g>')
    d.add(f'<circle cx="690" cy="135" r="62" fill="{t["accent"]}"/>')
    # sleepy face on the sun
    d.add(f'<g fill="none" stroke="{t["on_accent"]}" stroke-width="4" stroke-linecap="round">'
          '<path d="M664 130q8 7 16 0"/><path d="M700 130q8 7 16 0"/><path d="M682 152q8 6 16 0"/></g>')
    d.add(f'<circle cx="660" cy="148" r="7" fill="#f29a6b" opacity=".45"/><circle cx="720" cy="148" r="7" fill="#f29a6b" opacity=".45"/>')
    # floating dots
    for cx, cy, r, delay in [(560, 60, 9, 0), (800, 240, 12, 1.5), (585, 238, 6, 3), (808, 52, 6, 2.2)]:
        d.add(f'<circle class="bob" style="animation-delay:-{delay}s" cx="{cx}" cy="{cy}" r="{r}" fill="{t["surf"]}"/>')
    # hello pill
    pill = "Hi there!"
    tw_ = measure(pill, "lb", 17)
    pw = 24 + tw_ + 12 + 22 + 18
    d.add(f'<g class="up"><rect x="52" y="44" width="{pw:.0f}" height="38" rx="19" fill="{t["surf"]}"/>')
    d.text(76, 69, pill, "lb", 17, t["text"])
    sx, sy = 76 + tw_ + 12 + 11, 63
    d.add(f'<path class="tw" d="M{sx} {sy-11}q2 9 11 11q-9 2-11 11q-2-9-11-11q9-2 11-11z" fill="{t["accent"]}"/></g>')
    d.text(50, 160, "yamamotoxqx", "zm", 68, t["text"], 'class="up" style="animation-delay:.12s"')
    d.text(52, 208, "学生をしながら、趣味でプログラミングと", "lr", 20, t["muted"], 'class="up" style="animation-delay:.24s"')
    d.text(52, 240, "自宅サーバーいじりをしています。", "lr", 20, t["muted"], 'class="up" style="animation-delay:.3s"')
    return d.render("yamamotoxqx — 学生をしながら、趣味でプログラミングと自宅サーバーいじりをしています。")


# ---------------------------------------------------------------- heaven header
def star(cx, cy, r):
    k = r * .22
    return (f"M{cx} {cy-r}Q{cx+k} {cy-k} {cx+r} {cy}Q{cx+k} {cy+k} {cx} {cy+r}"
            f"Q{cx-k} {cy+k} {cx-r} {cy}Q{cx-k} {cy-k} {cx} {cy-r}z")


def cloud(cx, cy, s, fill, cls="", delay=0):
    parts = [(-28, 6, 20), (-8, -6, 26), (18, -2, 22), (34, 8, 16), (0, 12, 22), (-38, 14, 12)]
    c = "".join(f'<circle cx="{cx+x*s:.1f}" cy="{cy+y*s:.1f}" r="{r*s:.1f}"/>' for x, y, r in parts)
    return f'<g class="{cls}" style="animation-delay:-{delay}s" fill="{fill}">{c}</g>'


def header(theme):
    t = THEMES[theme]
    light = theme == "light"
    W, H = 840, 400
    cx, cy = 420, 168          # character resting position
    d = Doc(W, H, theme)
    sky_top, sky_bot = ("#fff0b8", "#fbf6e6") if light else ("#3a3320", "#252525")
    cloud_c = "#ffffff" if light else "#4a463c"
    body_c = "#fffdf6"
    wing_c = "#ffffff" if light else "#f7f1df"
    d.css.append(COMMON_CSS + f"""
.rays{{animation:sway 9s ease-in-out infinite;transform-origin:{cx}px -80px}}
@keyframes sway{{50%{{transform:rotate(5deg)}}}}
.ray{{animation:shim 3.2s ease-in-out infinite}}
@keyframes shim{{50%{{opacity:.45}}}}
.drop{{animation:drop 2.4s cubic-bezier(.16,.9,.25,1) both}}
@keyframes drop{{from{{transform:translateY(-300px)}}to{{transform:none}}}}
.bob{{animation:bob 3.6s ease-in-out 2.4s infinite;transform-box:fill-box}}
@keyframes bob{{50%{{transform:translateY(-9px)}}}}
.pulse{{animation:pulse 2.8s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
@keyframes pulse{{50%{{transform:scale(1.15);opacity:.75}}}}
.halo{{animation:halo 2.2s ease-in-out infinite;transform-box:fill-box}}
@keyframes halo{{50%{{transform:translateY(-4px)}}}}
.wl{{animation:flapl .5s ease-in-out infinite alternate;transform-origin:-40px -4px}}
.wr{{animation:flapr .5s ease-in-out infinite alternate;transform-origin:40px -4px}}
@keyframes flapl{{to{{transform:rotate(-16deg)}}}}
@keyframes flapr{{to{{transform:rotate(16deg)}}}}
.tw{{animation:tw 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
@keyframes tw{{0%,100%{{transform:scale(.3);opacity:.2}}50%{{transform:scale(1) rotate(45deg);opacity:1}}}}
.drift{{animation:drift 10s ease-in-out infinite;transform-box:fill-box}}
@keyframes drift{{50%{{transform:translateX(14px)}}}}
.beam{{animation:beam 2.4s ease-out both, flick 4s ease-in-out 2.4s infinite}}
@keyframes beam{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes flick{{50%{{opacity:.7}}}}
.bub{{animation:pop .6s cubic-bezier(.3,1.4,.5,1) 2.3s both;transform-box:fill-box;transform-origin:0% 100%}}
.blink{{animation:blink 4s 3s infinite;transform-box:fill-box;transform-origin:center}}
@keyframes blink{{0%,94%,100%{{transform:none}}97%{{transform:scaleY(.1)}}}}
.fire{{animation:fire .12s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:50% 0}}
@keyframes fire{{to{{transform:scaleY(.72)}}}}
.late{{animation:up .9s cubic-bezier(.2,.8,.2,1) both}}
""")
    d.add(f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky_top}"/>'
          f'<stop offset="1" stop-color="{sky_bot}"/></linearGradient>'
          f'<radialGradient id="gl"><stop offset="0" stop-color="#fff8d6" stop-opacity="1"/>'
          f'<stop offset=".35" stop-color="{t["accent"]}" stop-opacity=".55"/><stop offset="1" stop-color="{t["accent"]}" stop-opacity="0"/></radialGradient>'
          f'<linearGradient id="bm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff3b0" stop-opacity="{.85 if light else .5}"/>'
          f'<stop offset="1" stop-color="{t["accent"]}" stop-opacity="0"/></linearGradient>'
          f'<clipPath id="card"><rect width="{W}" height="{H}" rx="36"/></clipPath></defs>')
    d.add(f'<g clip-path="url(#card)"><rect width="{W}" height="{H}" fill="url(#sky)"/>')
    # heavenly rays from above
    import math
    rays = []
    for i in range(17):
        a = math.radians(18 + i * (144 / 16))
        da = math.radians(2.6 if i % 2 else 1.4)
        L = 900
        p1 = (cx + L * math.cos(a - da), -80 + L * math.sin(a - da))
        p2 = (cx + L * math.cos(a + da), -80 + L * math.sin(a + da))
        op = (.26 if i % 2 else .15) if light else (.10 if i % 2 else .05)
        rays.append(f'<polygon class="ray" style="animation-delay:-{i*.37:.2f}s" points="{cx},-80 {p1[0]:.0f},{p1[1]:.0f} {p2[0]:.0f},{p2[1]:.0f}" '
                    f'fill="{t["accent"] if not light else "#ffd84d"}" fill-opacity="{op}"/>')
    d.add(f'<g class="rays">{"".join(rays)}</g>')
    # spotlight beam onto the name
    d.add(f'<polygon class="beam" points="{cx-40},{cy+10} {cx+40},{cy+10} {cx+250},{H} {cx-250},{H}" fill="url(#bm)"/>')
    # clouds
    for x, y, s_, dl in [(70, 34, 1.3, 0), (790, 40, 1.4, 4), (250, 8, .8, 2), (610, 4, .9, 6)]:
        d.add(cloud(x, y, s_, cloud_c, "drift", dl))
    # sparkles
    for i, (x, y, r) in enumerate([(300, 110, 9), (560, 96, 11), (250, 210, 7), (600, 230, 8), (345, 60, 6),
                                     (500, 40, 7), (170, 150, 6), (680, 160, 7), (150, 262, 5), (700, 272, 6)]):
        col = t["accent"] if i % 3 else ("#ffffff" if light else "#fff6d0")
        d.add(f'<path class="tw" style="animation-delay:-{i*.53:.2f}s" d="{star(x, y, r)}" fill="{col}"/>')
    # character: an original little AI robot
    shell, shade = body_c, ("#efe7d0" if light else "#e4dccb")
    scr = "#2f2b27"
    d.add(f'<g transform="translate({cx} {cy}) scale(1.2)"><g class="drop"><g class="bob">')
    d.add(f'<circle class="pulse" r="140" fill="url(#gl)"/>')
    # thruster flames
    for fx in (-14, 14):
        d.add(f'<g transform="translate({fx} 76)"><g class="fire" style="animation-delay:-{.07 if fx > 0 else 0}s">'
              f'<path d="M-9 0Q-6 22 0 34Q6 22 9 0Z" fill="{t["accent"]}"/><path d="M-4.5 0Q-3 12 0 19Q3 12 4.5 0Z" fill="#fff6c9"/></g></g>')
    # body + hands
    d.add(f'<rect x="-30" y="30" width="60" height="50" rx="18" fill="{shade}"/>')
    # antenna
    d.add(f'<path d="M0-40V-58" stroke="{shell}" stroke-width="5" stroke-linecap="round"/>'
          f'<circle class="pulse" cx="0" cy="-64" r="13" fill="{t["accent"]}" opacity=".35"/>'
          f'<circle cx="0" cy="-64" r="7.5" fill="{t["accent"]}"/>')
    # ears
    d.add(f'<rect x="-56" y="-16" width="12" height="26" rx="6" fill="{t["accent"]}"/>'
          f'<rect x="44" y="-16" width="12" height="26" rx="6" fill="{t["accent"]}"/>')
    # head + face screen
    d.add(f'<rect x="-48" y="-42" width="96" height="78" rx="28" fill="{shell}"/>')
    d.add(f'<rect x="-36" y="-30" width="72" height="52" rx="18" fill="{scr}"/>')
    d.add(f'<g class="blink"><rect x="-21" y="-17" width="11" height="17" rx="5.5" fill="{t["accent"]}"/>'
          f'<rect x="10" y="-17" width="11" height="17" rx="5.5" fill="{t["accent"]}"/></g>'
          f'<circle cx="-26" cy="9" r="4.5" fill="#ff9db0" opacity=".85"/><circle cx="26" cy="9" r="4.5" fill="#ff9db0" opacity=".85"/>'
          f'<path d="M-8 6q8 7 16 0" fill="none" stroke="{t["accent"]}" stroke-width="3.2" stroke-linecap="round"/>')
    # laptop carried in front, held by two little hands
    d.add(f'<g transform="translate(0 62) rotate(-5)"><rect x="-27" y="-20" width="54" height="33" rx="5" fill="#3d3832"/>'
          f'<rect x="-20" y="-14" width="22" height="3.5" rx="1.75" fill="{t["accent"]}"/>'
          f'<rect x="-20" y="-6" width="34" height="3.5" rx="1.75" fill="#8fd18f"/>'
          f'<rect x="-20" y="2" width="16" height="3.5" rx="1.75" fill="#9cc7f2"/>'
          f'<path d="M-33 13h66l-6 7h-54z" fill="#5a534a"/>'
          f'<circle cx="-31" cy="4" r="7.5" fill="{shell}"/><circle cx="31" cy="4" r="7.5" fill="{shell}"/></g>')
    d.add('</g></g></g>')
    # speech bubble
    msg = "だいたいやっておきました"
    bw = measure(msg, "lb", 15) + 32
    bx, by = cx + 84, cy - 118
    d.add(f'<g class="bub"><path d="M{bx} {by+14}a14 14 0 0 1 14-14h{bw-28:.1f}a14 14 0 0 1 14 14v12a14 14 0 0 1-14 14H{bx+26}l-14 10 2-10h-0a14 14 0 0 1-14-14z" '
          f'fill="{"#ffffff" if light else "#3a3832"}"/>')
    d.text(bx + 16, by + 26, msg, "lb", 15, t["text"])
    d.add('</g>')
    # title
    d.text(cx, H - 44, "yamamotoxqx", "zm", 60, t["text"], 'class="late" style="animation-delay:1.6s"', "middle")
    d.add('</g>')
    return d.render("yamamotoxqx — 天からまぶしいAIロボットがノートPCを抱えて降りてきて「だいたいやっておきました」と言っている様子")


# ---------------------------------------------------------------- contribution bar
def credit(theme):
    t = THEMES[theme]
    light = theme == "light"
    W, H = 840, 170
    d = Doc(W, H, theme)
    d.css.append(COMMON_CSS + ".grow{animation:grow 2.2s cubic-bezier(.2,.8,.2,1) .3s both;transform-box:fill-box;transform-origin:left}"
                 "@keyframes grow{from{transform:scaleX(0)}to{transform:none}}"
                 ".tw{animation:tw 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
                 "@keyframes tw{50%{transform:scale(.6) rotate(45deg)}}")
    d.add(f'<rect width="{W}" height="{H}" rx="36" fill="{t["base"]}"/>')
    d.text(44, 58, "成果物の貢献度", "lb", 17, t["text"])
    d.text(44 + measure("成果物の貢献度", "lb", 17) + 12, 58, "※体感", "lr", 13, t["muted"])
    x0, bw, y = 44, W - 88, 80
    me_c = "#e3d7b8" if light else "#4a4a4a"
    d.add(f'<rect x="{x0}" y="{y}" width="{bw}" height="30" rx="15" fill="{me_c}"/>')
    d.add(f'<rect class="grow" x="{x0}" y="{y}" width="{bw*.9:.0f}" height="30" rx="15" fill="{t["accent"]}"/>')
    d.add(f'<path class="tw" d="{star(x0 + bw*.9 - 22, y + 15, 8)}" fill="#ffffff"/>')
    d.text(x0 + 4, y + 62, "Claude 90%", "lb", 16, t["text"], 'class="up" style="animation-delay:1.4s"')
    d.text(x0 + bw - 4, y + 62, "yamamotoxqx 10%", "lb", 16, t["muted"], 'class="up" style="animation-delay:1.6s"', "end")
    return d.render("成果物の貢献度(体感): Claude 90%、yamamotoxqx 10%")


# ---------------------------------------------------------------- tech
def si(slug):
    src = open(f"{NM}/simple-icons/icons/{slug}.svg").read()
    return re.search(r' d="([^"]+)"', src).group(1)


def si_hex(slug):
    import json
    data = json.load(open(f"{NM}/simple-icons/data/simple-icons.json")) if os.path.exists(
        f"{NM}/simple-icons/data/simple-icons.json") else None
    if data is None:
        from subprocess import check_output
        out = check_output(["node", "-e", f"const s=require('simple-icons');const i=Object.values(s).find(x=>x.slug=='{slug}');console.log(i.hex)"], cwd=os.path.dirname(NM))
        return "#" + out.decode().strip()
    icons = data["icons"] if isinstance(data, dict) else data
    for i in icons:
        if i.get("slug") == slug:
            return "#" + i["hex"]
    from subprocess import check_output
    out = check_output(["node", "-e", f"const s=require('simple-icons');const i=Object.values(s).find(x=>x.slug=='{slug}');console.log(i.hex)"], cwd=os.path.dirname(NM))
    return "#" + out.decode().strip()


def lum(hexc):
    r, g, b = (int(hexc[i:i+2], 16) / 255 for i in (1, 3, 5))
    f = lambda c: c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4
    return .2126 * f(r) + .7152 * f(g) + .0722 * f(b)


def contrast(a, b):
    la, lb = sorted([lum(a), lum(b)], reverse=True)
    return (la + .05) / (lb + .05)


VYOS_PATH = ("M3 7.5A2.5 2.5 0 0 1 5.5 5h13A2.5 2.5 0 0 1 21 7.5v9a2.5 2.5 0 0 1-2.5 2.5h-13A2.5 2.5 0 0 1 3 16.5z"
             "M6.2 8.6l2.6 6.8h1.8l2.6-6.8h-1.9l-1.6 4.6-1.6-4.6zM15 8.6h2v6.8h-2z")

TECH = [
    ("Web", [("HTML", "html5"), ("CSS", "css"), ("JavaScript", "javascript"), ("WordPress", "wordpress")]),
    ("App", [("Swift", "swift")]),
    ("Infra", [("Linux", "linux"), ("Debian", "debian"), ("Proxmox", "proxmox"),
               ("Docker", "docker"), ("nginx", "nginx"), ("Cloudflare", "cloudflare")]),
    ("Tools", [("Git", "git"), ("GitHub", "github")]),
]


def tech(theme):
    t = THEMES[theme]
    X0, MAXX, CH, GAP, ROWGAP = 170, 800, 46, 10, 12
    # layout first
    rows, y = [], 120
    for label, items in TECH:
        x, first = X0, True
        row_y = y
        placed = []
        for name, slug in items:
            w = 16 + 22 + 10 + measure(name, "lb", 17) + 20
            if x + w > MAXX and not first:
                x, y = X0, y + CH + ROWGAP
            placed.append((x, y, w, name, slug))
            x += w + GAP; first = False
        rows.append((label, row_y, placed))
        y += CH + 26
    H = y + 14
    d = Doc(840, H, theme)
    d.css.append(COMMON_CSS)
    d.add(f'<rect width="840" height="{H}" rx="36" fill="{t["base"]}"/>')
    heading(d, 44, 76, "Tech")
    i = 0
    for label, ry, placed in rows:
        d.text(46, ry + 29, label, "lb", 15, t["muted"], f'class="up" style="animation-delay:{.1+i*.04:.2f}s"')
        for (x, cy, w, name, slug) in placed:
            if slug:
                path, col = si(slug), si_hex(slug)
            else:
                path, col = VYOS_PATH, "#1a6fb5"
            if contrast(col, t["surf"]) < 2.2:
                col = t["text"]
            d.add(f'<g class="pop" style="animation-delay:{.15+i*.05:.2f}s">'
                  f'<rect x="{x:.1f}" y="{cy}" width="{w:.1f}" height="{CH}" rx="{CH/2}" fill="{t["surf"]}"/>'
                  f'<path transform="translate({x+16:.1f} {cy+12}) scale(.9167)" d="{path}" fill="{col}" fill-rule="evenodd"/>')
            d.text(x + 16 + 22 + 10, cy + 29, name, "lb", 17, t["text"])
            d.add("</g>")
            i += 1
    return d.render("Tech: HTML, CSS, JavaScript, WordPress, Swift, Linux, Debian, Proxmox, Docker, nginx, Cloudflare, Git, GitHub")


# ---------------------------------------------------------------- hobbies
def hobbies(theme):
    t = THEMES[theme]
    H = 300
    d = Doc(840, H, theme)
    d.css.append(COMMON_CSS + """
.wig{animation:wig 3s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
@keyframes wig{0%,70%,100%{transform:rotate(0)}76%{transform:rotate(-10deg)}82%{transform:rotate(10deg)}88%{transform:rotate(-6deg)}94%{transform:rotate(4deg)}}
.flt{animation:flt 4s ease-in-out infinite;transform-box:fill-box}
@keyframes flt{50%{transform:translateY(-4px) rotate(8deg)}}
.z{animation:z 3.6s linear infinite;opacity:0;transform-box:fill-box;transform-origin:center}
@keyframes z{0%{opacity:0;transform:translate(0,0) scale(.7)}15%{opacity:1}75%{opacity:1}100%{opacity:0;transform:translate(18px,-28px) scale(1.1)}}
""")
    d.add(f'<rect width="840" height="{H}" rx="36" fill="{t["base"]}"/>')
    heading(d, 44, 76, "Hobbies")
    cards = [
        ("ゲーム", ["Valorant / スト6", "Minecraft"], "game"),
        ("ものづくり", ["3Dプリンター", "Fusion 360"], "make"),
        ("寝ること", ["その間にClaudeが働いてます"], "sleep"),
    ]
    cw, gap, cy, chh = (840 - 88 - 32) / 3, 16, 112, 156
    stroke = f'fill="none" stroke="{t["on_accent"]}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"'
    for n, (title, subs, kind) in enumerate(cards):
        x = 44 + n * (cw + gap)
        d.add(f'<g class="up" style="animation-delay:{.15+n*.1:.2f}s">'
              f'<rect x="{x:.1f}" y="{cy}" width="{cw:.1f}" height="{chh}" rx="26" fill="{t["surf"]}"/>')
        icx, icy = x + 46, cy + 46
        d.add(f'<circle cx="{icx:.1f}" cy="{icy}" r="26" fill="{t["accent"]}"/>')
        if kind == "game":
            d.add(f'<g transform="translate({icx-14:.1f} {icy-14})"><g class="wig" transform="scale(1.1667)" {stroke}>'
                  '<path d="M7 7h10a5 5 0 0 1 4.8 6.4l-1.2 4.2a2.6 2.6 0 0 1-4.5.9L14.5 16h-5l-1.6 2.5a2.6 2.6 0 0 1-4.5-.9l-1.2-4.2A5 5 0 0 1 7 7z"/>'
                  '<path d="M8 10.5v3M6.5 12h3"/><circle cx="15.5" cy="11" r=".6"/><circle cx="17.5" cy="13" r=".6"/></g></g>')
        elif kind == "make":
            d.add(f'<g transform="translate({icx-14:.1f} {icy-14})"><g class="flt" transform="scale(1.1667)" {stroke}>'
                  '<path d="M12 3l8 4.5v9L12 21l-8-4.5v-9z"/><path d="M4 7.5l8 4.5 8-4.5M12 12v9"/></g></g>')
        else:
            d.add(f'<g transform="translate({icx-14:.1f} {icy-14})"><g transform="scale(1.1667)" {stroke}>'
                  '<path d="M20 14.5A8.5 8.5 0 1 1 9.5 4a7 7 0 0 0 10.5 10.5z"/></g></g>')
            for k in range(2):
                d.text(icx + 22, icy - 4, "z", "lb", 15, t["text"], f'class="z" style="animation-delay:-{k*1.8}s"')
        d.text(x + 26, cy + 106, title, "lb", 20, t["text"])
        sub = " / ".join(subs)
        size = 15 if measure(sub, "lr", 15) < cw - 52 else 14
        d.text(x + 26, cy + 134, sub, "lr", size, t["muted"])
        d.add("</g>")
    return d.render("Hobbies: ゲーム(Valorant、スト6、Minecraft)、ものづくり(3Dプリンター、Fusion 360)、寝ること")


# ---------------------------------------------------------------- link button
def button(theme):
    t = THEMES[theme]
    label = "link.yam.im"
    w = int(measure(label, "lb", 18) + 28 + 24 + 34)
    d = Doc(w, 56, theme)
    d.css.append(".arr{animation:arr 1.8s ease-in-out infinite;transform-box:fill-box}"
                 "@keyframes arr{50%{transform:translateX(4px)}}")
    d.add(f'<rect width="{w}" height="56" rx="28" fill="{t["accent"]}"/>')
    d.text(28, 35, label, "lb", 18, t["on_accent"])
    ax = w - 44
    d.add(f'<g class="arr"><path d="M{ax} 28h14M{ax+8} 21l7 7-7 7" fill="none" stroke="{t["on_accent"]}" '
          'stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></g>')
    return d.render("link.yam.im")


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, fn in [("header", header), ("tech", tech), ("hobbies", hobbies), ("links", button), ("credit", credit)]:
        for th in THEMES:
            p = f"{out}/{name}-{th}.svg"
            open(p, "w").write(fn(th))
            print(p, os.path.getsize(p) // 1024, "KB")
