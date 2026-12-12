import math, os, sys
OUT = sys.argv[1]
W, H = 730, 383
OL = "#26213a"   # outline
SW = 5
CREAM = "#fffaf0"
YEL = "#ffd54a"
GRN = "#3bb273"
RED = "#ef5b5b"
MONO = "'PT Mono', monospace"
SANS = "'PT Sans', sans-serif"

def bg(color, variant=0):
    circles = [
        [(110, 330, 90, .16), (650, 60, 110, .14), (560, 420, 130, -.08)],
        [(640, 330, 100, .16), (70, 40, 80, .14), (250, 440, 120, -.08)],
        [(370, -20, 120, .14), (700, 370, 100, -.08), (30, 230, 60, .16)],
    ][variant]
    s = f'<rect width="{W}" height="{H}" fill="{color}"/>'
    for x, y, r, a in circles:
        fill = f"rgba(255,255,255,{a})" if a > 0 else f"rgba(0,0,0,{-a})"
        s += f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'
    # small sparkles
    return s

def sparkle(x, y, r, color="#fff", op=.7):
    p = f"M{x},{y-r} Q{x},{y} {x+r},{y} Q{x},{y} {x},{y+r} Q{x},{y} {x-r},{y} Q{x},{y} {x},{y-r}Z"
    return f'<path d="{p}" fill="{color}" opacity="{op}"/>'

def badge(text):
    w = 14 + len(text) * 8.6
    return (f'<g><rect x="22" y="22" rx="15" width="{w}" height="30" fill="#fff" opacity=".95"/>'
            f'<text x="{22 + w/2}" y="42.5" text-anchor="middle" font-family="{SANS}" font-weight="700" '
            f'font-size="13" letter-spacing="1" fill="{OL}">{text}</text></g>')

def card(x, y, w, h, fill=CREAM, r=14, extra=""):
    return (f'<rect x="{x+8}" y="{y+8}" width="{w}" height="{h}" rx="{r}" fill="rgba(0,0,0,.15)"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{OL}" stroke-width="{SW}" {extra}/>')

def window(x, y, w, h, title):
    s = card(x, y, w, h)
    s += f'<path d="M{x},{y+44} H{x+w}" stroke="{OL}" stroke-width="{SW}"/>'
    for i, c in enumerate([RED, YEL, GRN]):
        s += f'<circle cx="{x+24+i*22}" cy="{y+22}" r="7" fill="{c}" stroke="{OL}" stroke-width="3"/>'
    s += f'<text x="{x+w-20}" y="{y+28}" text-anchor="end" font-family="{MONO}" font-size="15" fill="{OL}">{title}</text>'
    return s

def text(x, y, t, size=18, color=OL, font=MONO, weight=400, anchor="start"):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{t}</text>'

def gear(cx, cy, r, teeth=8, fill=YEL):
    pts = []
    for i in range(teeth * 4):
        a = 2 * math.pi * i / (teeth * 4)
        rr = r + 14 if (i % 4) in (1, 2) else r
        pts.append(f"{cx + rr*math.cos(a):.1f},{cy + rr*math.sin(a):.1f}")
    return (f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r*0.38:.0f}" fill="{CREAM}" stroke="{OL}" stroke-width="{SW}"/>')

def check(cx, cy, ok=True):
    c = GRN if ok else RED
    mark = (f'<path d="M{cx-7},{cy} l5,6 l10,-12" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
    return f'<circle cx="{cx}" cy="{cy}" r="14" fill="{c}" stroke="{OL}" stroke-width="3"/>' + mark

def svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{body}</svg>'

# 1. Configuration --------------------------------------------------------
def configuration():
    s = bg("#7bc473", 0) + badge("ESCAPING THE MAGICS · 1/5")
    s += f'<g transform="rotate(-3 300 200)">'
    s += window(150, 85, 320, 230, "app.env")
    lines = [("PORT", "8080"), ("DB_URL", "postgres://…"), ("LOG_LEVEL", "info"), ("ENV", "production")]
    for i, (k, v) in enumerate(lines):
        y = 172 + i * 36
        s += text(176, y, k, 18, "#7a3fa0", weight=700) + text(176 + len(k) * 11 + 8, y, "= " + v, 18)
    s += '</g>'
    s += gear(570, 165, 52)
    s += gear(500, 275, 30, teeth=6, fill=CREAM)
    s += sparkle(640, 285, 14) + sparkle(660, 110, 9, op=.5)
    return svg(s)

# 2. HTTP routing ------------------------------------------------------------
def routing():
    s = bg("#03abea", 1) + badge("ESCAPING THE MAGICS · 2/5")
    s += f'<ellipse cx="365" cy="352" rx="190" ry="22" fill="rgba(0,0,0,.12)"/>'
    s += f'<rect x="352" y="70" width="26" height="285" rx="6" fill="#b07a4a" stroke="{OL}" stroke-width="{SW}"/>'
    s += f'<circle cx="365" cy="70" r="16" fill="{YEL}" stroke="{OL}" stroke-width="{SW}"/>'
    def sign(y, label, right, fill):
        w = 24 + len(label) * 11.5
        if right:
            x0 = 372; pts = f"{x0},{y} {x0+w},{y} {x0+w+26},{y+24} {x0+w},{y+48} {x0},{y+48}"; tx = x0 + 16
        else:
            x0 = 358; pts = f"{x0},{y} {x0-w},{y} {x0-w-26},{y+24} {x0-w},{y+48} {x0},{y+48}"; tx = x0 - w + 10
        return (f'<polygon points="{pts}" fill="{fill}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
                + text(tx, y + 31, label, 19, weight=700))
    s += sign(100, "GET /users", True, YEL)
    s += sign(170, "POST /orders", False, CREAM)
    s += sign(240, "GET /orders/:id", True, CREAM)
    s += sparkle(130, 110, 12) + sparkle(640, 280, 10, op=.5)
    return svg(s)

# 3. Tests -------------------------------------------------------------------
def tests():
    s = bg("#e7b34d", 2) + badge("ESCAPING THE MAGICS · 3/5")
    s += window(150, 75, 430, 250, "AppTest.kt")
    rows = ["starts the app on a random port", "creates an order", "rejects an invalid order", "returns 404 for unknown id"]
    for i, r in enumerate(rows):
        y = 150 + i * 36
        s += check(185, y - 6) + text(212, y, r, 17)
    s += f'<rect x="174" y="285" width="382" height="18" rx="9" fill="{GRN}" stroke="{OL}" stroke-width="3"/>'
    s += f'<g transform="translate(615 205)"><circle r="46" fill="{CREAM}" stroke="{OL}" stroke-width="{SW}"/>'
    s += f'<path d="M-14,-22 L24,0 L-14,22 Z" fill="{GRN}" stroke="{OL}" stroke-width="4" stroke-linejoin="round"/></g>'
    s += sparkle(650, 100, 12) + sparkle(90, 300, 10, op=.5)
    return svg(s)

# 4. Dependencies ------------------------------------------------------------
def dependencies():
    s = bg("#ea6b48", 0) + badge("ESCAPING THE MAGICS · 4/5")
    boxes = [("Router", 60, YEL), ("Service", 275, CREAM), ("Repository", 490, CREAM)]
    for name, x, fill in boxes:
        s += card(x, 110, 180, 100, fill=fill)
        s += text(x + 90, 168, name, 22, font=SANS, weight=700, anchor="middle")
    for x in (240, 455):
        s += (f'<path d="M{x},160 C{x+12},120 {x+23},200 {x+35},160" fill="none" stroke="{OL}" stroke-width="6" stroke-linecap="round"/>'
              f'<rect x="{x-6}" y="150" width="12" height="20" rx="3" fill="{OL}"/><rect x="{x+29}" y="150" width="12" height="20" rx="3" fill="{OL}"/>')
    s += card(95, 262, 540, 56, fill="#fff")
    s += text(365, 298, "Router(Service(Repository(db)))", 21, anchor="middle", weight=700)
    s += sparkle(680, 80, 12) + sparkle(40, 250, 9, op=.5)
    return svg(s)

# 5. The framework -----------------------------------------------------------
def framework():
    s = bg("#cf8bfc", 1) + badge("ESCAPING THE MAGICS · 5/5")
    def brick(x, y, w, label, fill):
        studs = "".join(f'<rect x="{x + 18 + i*44}" y="{y-12}" width="26" height="14" rx="4" fill="{fill}" stroke="{OL}" stroke-width="4"/>' for i in range(int((w - 20) // 44)))
        return studs + (f'<rect x="{x}" y="{y}" width="{w}" height="62" rx="8" fill="{fill}" stroke="{OL}" stroke-width="{SW}"/>'
                        + text(x + w/2, y + 39, label, 20, font=MONO, weight=700, anchor="middle"))
    s += f'<ellipse cx="365" cy="345" rx="230" ry="20" fill="rgba(0,0,0,.12)"/>'
    s += brick(150, 268, 140, "http", CREAM) + brick(296, 268, 140, "db", "#9fe3ff") + brick(442, 268, 140, "config", "#c8f0c0")
    s += brick(222, 196, 140, "routing", "#ffd2c4") + brick(368, 196, 140, "json", CREAM)
    s += brick(270, 124, 190, "your app", YEL)
    s += sparkle(560, 120, 16) + sparkle(600, 170, 9) + sparkle(130, 150, 11, op=.6)
    return svg(s)

# ORM ------------------------------------------------------------------------
def entity_card(x, y, w, h, title, fields):
    s = card(x, y, w, h)
    s += f'<path d="M{x},{y+46} H{x+w}" stroke="{OL}" stroke-width="{SW}"/>'
    s += text(x + w/2, y + 32, title, 22, font=SANS, weight=700, anchor="middle")
    for i, f in enumerate(fields):
        s += text(x + 20, y + 82 + i * 32, f, 17)
    return s

def sticker(x, y, label, fill, angle):
    w = 18 + len(label) * 10.4
    return (f'<g transform="rotate({angle} {x + w/2} {y + 17})">'
            f'<rect x="{x+4}" y="{y+5}" width="{w}" height="34" rx="4" fill="rgba(0,0,0,.18)"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="4" fill="{fill}" stroke="{OL}" stroke-width="3"/>'
            + text(x + w/2, y + 23, label, 16, weight=700, anchor="middle") + '</g>')

def cylinder(cx, top, w, h, fill="#9fe3ff"):
    rx, ry = w / 2, 14
    return (f'<path d="M{cx-rx},{top} V{top+h} A{rx},{ry} 0 0 0 {cx+rx},{top+h} V{top}" fill="{fill}" stroke="{OL}" stroke-width="{SW}"/>'
            f'<ellipse cx="{cx}" cy="{top}" rx="{rx}" ry="{ry}" fill="{CREAM}" stroke="{OL}" stroke-width="{SW}"/>')

def orm():
    s = bg("#8e569d", 2)
    fields = ["id: Int", "name: String", "email: String"]
    # domain coupled to the ORM
    s += entity_card(45, 85, 215, 200, "User", fields)
    s += sticker(30, 72, "@Entity", YEL, -9)
    s += sticker(150, 118, "@Table", "#ffd2c4", 7)
    s += sticker(110, 165, "@Id", "#c8f0c0", -6)
    s += sticker(60, 212, "@Column", "#9fe3ff", 5)
    s += sticker(150, 250, "@GeneratedValue", CREAM, -4)
    # arrow
    s += f'<path d="M290,170 H335" stroke="#fff" stroke-width="8" stroke-linecap="round"/>'
    s += f'<path d="M322,154 L340,170 L322,186" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'
    # clean domain + adapter + db
    s += entity_card(365, 70, 190, 165, "User", fields)
    s += f'<path d="M460,235 V282 M555,302 H598" stroke="#fff" stroke-width="5" stroke-dasharray="2 10" stroke-linecap="round"/>'
    s += f'<rect x="372" y="282" width="176" height="40" rx="20" fill="{YEL}" stroke="{OL}" stroke-width="4"/>'
    s += text(460, 308, "UserRepository", 16, weight=700, anchor="middle")
    s += cylinder(650, 250, 90, 80)
    s += text(650, 306, "SQL", 18, weight=700, anchor="middle")
    s += sparkle(690, 70, 12, op=.6) + sparkle(600, 170, 9, op=.5)
    return svg(s)

items = {
  "escaping-the-magics-1-configuration": configuration,
  "escaping-the-magics-2-http-routing": routing,
  "escaping-the-magics-3-tests": tests,
  "escaping-the-magics-4-dependencies": dependencies,
  "escaping-the-magics-5-the-framework": framework,
  "why-i-avoid-orms": orm,
}
os.makedirs(OUT, exist_ok=True)
for name, fn in items.items():
    open(os.path.join(OUT, name + ".svg"), "w").write(fn())
print("\n".join(items))
