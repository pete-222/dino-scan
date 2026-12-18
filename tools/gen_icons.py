"""Generate the five dinosaur icons in icons/ (plain SVG, no dependencies).

Usage: python tools/gen_icons.py [output-folder]     (default: icons/)

Style: flat cartoon with one unified thick ink outline (every part is drawn
once as an outline underlay, then again filled on top), thin inner lines,
shading and a light belly. All icons are 200x200 and share a sunny backdrop.

Edit the shape data in the sections below and rerun to change an icon.
Note: icons/favicon.svg is hand-written (a close-up of the T. rex head) and is
not produced by this script.
"""
import math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "icons")
INK = "#073b4c"

def bg():
    return f'''<defs><clipPath id="r"><rect width="200" height="200" rx="28"/></clipPath></defs>
<g clip-path="url(#r)">
<rect width="200" height="200" fill="#ffd166"/>
<circle cx="164" cy="40" r="28" fill="#ffe29a"/><circle cx="164" cy="40" r="17" fill="#fff0bf"/>
<path d="M-10 166 Q45 148 100 160 Q158 172 210 156 V210 H-10 Z" fill="#06d6a0" opacity=".4"/>
<path d="M-10 182 Q60 170 120 181 Q170 190 210 177 V210 H-10 Z" fill="#06d6a0" opacity=".65"/>
</g>'''

def svg(label, parts, shadow=(100, 172, 66, 7)):
    sx, sy, rx, ry = shadow
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" role="img" aria-label="{label}">', bg()]
    if shadow:
        s.append(f'<ellipse cx="{sx}" cy="{sy}" rx="{rx}" ry="{ry}" fill="{INK}" opacity=".18"/>')
    # unified outline underlay
    s.append(f'<g fill="{INK}" stroke="{INK}" stroke-width="9" stroke-linejoin="round" stroke-linecap="round">')
    for p in parts:
        if p[0] == "p" and p[3]:
            s.append(f'<path d="{p[1]}"/>')
        elif p[0] == "e" and p[5]:
            s.append(f'<ellipse cx="{p[1]}" cy="{p[2]}" rx="{p[3]}" ry="{p[4]}"/>')
    s.append('</g>')
    for p in parts:
        if p[0] == "p":
            s.append(f'<path d="{p[1]}" fill="{p[2]}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>')
        elif p[0] == "e":
            s.append(f'<ellipse cx="{p[1]}" cy="{p[2]}" rx="{p[3]}" ry="{p[4]}" fill="{p[6]}" stroke="{INK}" stroke-width="2.5"/>')
        elif p[0] == "raw":
            s.append(p[1])
    s.append('</svg>')
    return "\n".join(s) + "\n"

def P(d, fill, outline=True): return ("p", d, fill, outline)
def E(cx, cy, rx, ry, fill, outline=True): return ("e", cx, cy, rx, ry, outline, fill)
def RAW(x): return ("raw", x)
def eye(cx, cy, r=6):
    return RAW(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff" stroke="{INK}" stroke-width="2.5"/>'
               f'<circle cx="{cx+r*0.25}" cy="{cy+r*0.1}" r="{r*0.55}" fill="{INK}"/>'
               f'<circle cx="{cx+r*0.45}" cy="{cy-r*0.25}" r="{r*0.22}" fill="#fff"/>')
def line(d, w=3, col=INK, op=1):
    return RAW(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"/>')
def leg(x, w, top, bot, fill, foot=True):
    d = f"M{x} {top} L{x} {bot-6} Q{x} {bot} {x+6} {bot} L{x+w-4} {bot} Q{x+w+3} {bot} {x+w} {bot-6} L{x+w} {top} Z"
    return P(d, fill)

files = {}

# ---------- T. rex ----------
B, D, L = "#ef476f", "#c42f58", "#ffb7c8"
files["trex"] = svg("T. rex", [
    P("M74 112 Q42 116 12 148 Q9 156 19 154 Q54 150 86 138 Z", B),
    P("M104 130 L110 166 Q111 172 118 172 L136 172 Q142 168 134 162 L126 160 L124 130 Z", D),
    P("M62 112 Q58 80 98 74 Q134 70 142 100 Q144 130 126 142 L84 144 Q62 140 62 112 Z", B),
    P("M84 124 Q108 150 132 122 Q132 140 112 146 L90 144 Z", L, False),
    E(96, 134, 25, 23, B),
    P("M86 150 L82 168 Q81 173 87 173 L112 173 Q118 170 112 163 L106 160 L108 148 Z", B),
    P("M116 90 Q116 54 144 44 Q170 38 186 52 Q194 62 184 70 L150 74 Q146 90 132 100 Z", B),
    P("M150 70 L184 68 L180 80 L152 82 Z", "#7a1034", False),
    P("M148 74 L180 80 Q184 88 172 91 L152 90 Z", D),
    P("M156 72 L160 79 L164 72 Z M166 71 L170 78 L174 71 Z M176 70 L179 76 L182 70 Z", "#fff", False),
    P("M130 104 L146 113 Q148 118 142 119 L128 114 Z", B),
    line("M92 80 Q98 92 94 104", 4.5, D, .9), line("M108 77 Q114 90 110 102", 4.5, D, .9), line("M123 80 Q128 90 126 98", 4.5, D, .9),
    
    eye(155, 57, 6.5),
    line("M146 49 Q155 44 164 51", 3.2),
    RAW(f'<circle cx="182" cy="59" r="2" fill="{INK}"/>'),
    line("M64 124 Q42 134 24 150", 2.5, D, .8),
])

# ---------- Brontosaurus ----------
B, D, L = "#06d6a0", "#04a67b", "#a6f5db"
files["brontosaurus"] = svg("Brontosaurus", [
    P("M62 112 Q34 116 14 148 Q10 156 21 154 Q52 148 80 134 Z", B),
    leg(76, 18, 126, 172, D), leg(124, 18, 126, 172, D),
    P("M118 100 Q150 94 148 60 Q148 40 146 30 L170 30 Q176 66 164 94 Q152 120 128 130 Z", B),
    P("M52 116 Q52 84 102 84 Q152 84 152 116 Q152 146 102 146 Q52 146 52 116 Z", B),
    P("M70 130 Q102 152 136 130 Q130 148 102 148 Q76 148 70 130 Z", L, False),
    leg(58, 20, 126, 172, B), leg(108, 20, 126, 172, B),
    P("M142 32 Q142 14 166 14 Q192 16 194 28 Q194 40 172 42 Q146 44 142 32 Z", B),
    RAW(f'<circle cx="86" cy="104" r="7" fill="{D}"/><circle cx="108" cy="97" r="5.5" fill="{D}"/>'
        f'<circle cx="128" cy="108" r="7" fill="{D}"/><circle cx="98" cy="121" r="4.5" fill="{D}"/>'
        f'<circle cx="68" cy="118" r="4" fill="{D}"/><circle cx="140" cy="124" r="4" fill="{D}"/>'),
    line("M150 84 Q154 66 156 48", 3, D, .9),
    eye(170, 24, 6),
    line("M178 36 Q186 38 190 33", 2.6),
    RAW(f'<circle cx="188" cy="24" r="1.8" fill="{INK}"/>'),
], shadow=(100, 174, 72, 7))

# ---------- Pterosaur ----------
B, D, M, L = "#9b72cf", "#7a52b3", "#cdb0f2", "#e8d9fb"
wing = [
    P("M92 98 L58 62 L10 44 Q22 60 18 72 Q32 74 34 88 Q48 90 52 102 Q66 104 68 116 Q82 118 92 112 Z", M),
    line("M58 62 L18 72 M58 62 L34 88 M58 62 L52 102 M58 62 L68 116", 2.4, D, .9),
    line("M92 98 L58 62", 4, D),
]
def svg_ptero():
    # Built by hand: the right wing is the left wing mirrored, in both the
    # outline layer and the fill layer.
    left_paths = [it for it in wing if it[0] == "p"]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" role="img" aria-label="Pterosaur">', bg()]
    out.append(f'<ellipse cx="100" cy="176" rx="40" ry="5" fill="{INK}" opacity=".15"/>')
    body = [
        P("M86 96 Q100 84 114 96 Q120 126 100 156 Q80 126 86 96 Z", B),
        P("M95 150 L100 172 L105 150 Z", D),
        P("M91 92 Q88 68 100 36 Q112 68 109 92 Z", B),
        P("M94 60 L100 20 L106 60 Z", "#ffa62b"),
        P("M100 80 Q104 92 100 98 Q96 92 100 80 Z", "#ef476f"),
    ]
    out.append(f'<g fill="{INK}" stroke="{INK}" stroke-width="9" stroke-linejoin="round">')
    for it in left_paths: out.append(f'<path d="{it[1]}"/>')
    out.append(f'<g transform="translate(200 0) scale(-1 1)">')
    for it in left_paths: out.append(f'<path d="{it[1]}"/>')
    out.append('</g>')
    for it in body: out.append(f'<path d="{it[1]}"/>')
    out.append('</g>')
    def fillwing():
        for it in wing:
            if it[0] == "p": out.append(f'<path d="{it[1]}" fill="{it[2]}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>')
            else: out.append(it[1])
    fillwing()
    out.append('<g transform="translate(200 0) scale(-1 1)">'); fillwing(); out.append('</g>')
    for it in body: out.append(f'<path d="{it[1]}" fill="{it[2]}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>')
    out.append(f'<path d="M95 104 Q100 112 105 104 M96 118 Q100 124 104 118" fill="none" stroke="{L}" stroke-width="3" stroke-linecap="round"/>')
    out.append(f'<circle cx="94.5" cy="72" r="4.6" fill="#fff" stroke="{INK}" stroke-width="2.2"/><circle cx="105.5" cy="72" r="4.6" fill="#fff" stroke="{INK}" stroke-width="2.2"/>')
    out.append(f'<circle cx="95" cy="72.5" r="2.4" fill="{INK}"/><circle cx="105" cy="72.5" r="2.4" fill="{INK}"/>')
    out.append('</svg>')
    return "\n".join(out) + "\n"
files["pterosaur"] = svg_ptero()

# ---------- Triceratops ----------
B, D, L = "#2aa0d8", "#1b78a6", "#c4ebfa"
cx, cy, R = 120, 78, 32
bumps = []
for a in range(-175, -5, 22):
    x, y = cx + (R) * math.cos(math.radians(a)), cy + (R) * math.sin(math.radians(a))
    bumps.append(E(round(x, 1), round(y, 1), 7, 7, "#ff9f1c"))
frill = bumps + [E(cx, cy, R, R, "#ff9f1c")]
files["triceratops"] = svg("Triceratops", [
    P("M62 118 Q34 122 12 146 Q9 153 18 151 Q50 148 76 136 Z", B),
    leg(84, 18, 126, 172, D), leg(124, 18, 126, 172, D),
    P("M50 118 Q50 84 96 82 Q138 82 142 112 Q144 140 100 146 Q52 148 50 118 Z", B),
    P("M66 130 Q100 152 134 130 Q128 146 100 148 Q72 146 66 130 Z", L, False),
    leg(60, 20, 126, 172, B), leg(112, 20, 126, 172, B),
] + frill + [
    E(cx, cy, 19, 19, "#ffc266", False),
    RAW('<circle cx="114" cy="64" r="4" fill="#ef476f"/><circle cx="128" cy="66" r="4" fill="#ef476f"/><circle cx="106" cy="78" r="3.4" fill="#ef476f"/><circle cx="134" cy="80" r="3.4" fill="#ef476f"/><circle cx="118" cy="82" r="3" fill="#ef476f"/>'),
    P("M138 68 L158 46 L152 76 Z", "#fff3d6"),
    P("M130 100 Q132 76 156 72 Q182 70 192 90 Q194 104 180 108 L150 110 Q134 108 130 100 Z", B),
    P("M178 84 Q196 86 194 100 Q190 108 176 106 Z", "#ffd166"),
    P("M148 74 L172 50 L162 80 Z", "#fff3d6"),
    P("M184 80 L194 62 L192 86 Z", "#fff3d6"),
    eye(158, 84, 5.6),
    line("M150 77 Q158 73 166 78", 3),
    line("M156 100 Q168 104 178 99", 2.5, INK, .8),
], shadow=(100, 174, 72, 7))

# ---------- Ankylosaurus ----------
B, D, L, PL, PD = "#a1785a", "#7b5640", "#d4b79a", "#e2c29c", "#c49a6c"
files["ankylosaurus"] = svg("Ankylosaurus", [
    P("M58 124 Q46 126 40 138 L44 152 Q58 148 70 142 Z", B),
    E(36, 141, 15, 13, PD),
    P("M24 134 L16 130 L26 128 Z M26 150 L16 156 L24 144 Z M38 123 L36 113 L44 125 Z M44 154 L42 164 L50 152 Z", "#fff3d6"),
    leg(80, 18, 136, 172, D), leg(124, 18, 136, 172, D),
    P("M48 134 Q44 90 100 86 Q160 84 162 128 Q162 150 100 152 Q50 154 48 134 Z", B),
    P("M62 140 Q100 158 150 142 Q140 154 100 154 Q66 154 62 140 Z", L, False),
    leg(58, 20, 136, 172, B), leg(110, 20, 136, 172, B),
    P("M150 120 Q154 102 172 102 Q192 104 194 120 Q192 134 172 134 Q154 134 150 120 Z", B),
    P("M158 108 L154 90 L168 104 Z", "#fff3d6"),
    P("M60 112 L52 96 L72 104 Z M80 98 L76 78 L94 94 Z M102 92 L104 72 L118 90 Z M124 94 L134 76 L140 98 Z M144 104 L158 92 L156 112 Z", "#fff3d6"),
    E(70, 108, 11, 8, PL), E(88, 98, 11, 8, PL), E(108, 94, 11, 8, PL), E(128, 98, 11, 8, PL), E(144, 110, 10, 8, PL),
    E(60, 126, 9, 7, PD), E(76, 120, 9, 7, PD), E(94, 116, 9, 7, PD), E(112, 116, 9, 7, PD), E(130, 120, 9, 7, PD), E(146, 128, 8, 6, PD),
    P("M184 112 Q194 114 192 124 Q188 130 180 128 Z", L),
    eye(172, 114, 5),
    line("M166 126 Q176 130 186 125", 2.5, INK, .8),
], shadow=(100, 174, 76, 7))

for k, v in files.items():
    open(os.path.join(OUT, k + ".svg"), "w", encoding="utf-8", newline="\n").write(v)
print("wrote", list(files))
