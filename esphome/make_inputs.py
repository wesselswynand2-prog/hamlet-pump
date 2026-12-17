"""Draws esphome/inputs.svg – detail of the dry-contact input filter (pull-up, series resistor, capacitor)
and a strip-board layout for IN1, IN2 and FLOW. Run: python3 esphome/make_inputs.py"""
from pathlib import Path

W, H = 1500, 940
out: list[str] = []
GRN, BLK, ORG, RED, TEAL, CU = "#2e9e4f", "#222", "#ef8a00", "#d32f2f", "#00897b", "#c98a4b"


def a(x):
    out.append(x)


def text(x, y, s, size=13, weight=400, anchor="start", color="#222", italic=False):
    s = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    st = ' font-style="italic"' if italic else ""
    a(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}"{st}>{s}</text>')


def line(x1, y1, x2, y2, c=BLK, w=2.2, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"{d}/>')


def dot(x, y, c=BLK):
    a(f'<circle cx="{x}" cy="{y}" r="4.5" fill="{c}"/>')


def res_v(x, y1, y2, label, value, c=BLK):
    """Resistor, vertical, zig-zag between y1 and y2."""
    mid = (y1 + y2) / 2
    top, bot = mid - 36, mid + 36
    line(x, y1, x, top, c)
    pts = [(x, top)]
    n = 6
    for i in range(n):
        yy = top + (bot - top) * (i + 0.5) / n
        pts.append((x + (12 if i % 2 == 0 else -12), yy))
    pts.append((x, bot))
    a(f'<polyline points="{" ".join(f"{px},{py}" for px, py in pts)}" fill="none" stroke="{c}" stroke-width="2.2" stroke-linejoin="round"/>')
    line(x, bot, x, y2, c)
    text(x + 22, mid - 4, label, 14, 700)
    text(x + 22, mid + 14, value, 13, 500, color="#444")


def res_h(x1, x2, y, label, value, c=BLK):
    mid = (x1 + x2) / 2
    l, r = mid - 36, mid + 36
    line(x1, y, l, y, c)
    pts = [(l, y)]
    n = 6
    for i in range(n):
        xx = l + (r - l) * (i + 0.5) / n
        pts.append((xx, y + (12 if i % 2 == 0 else -12)))
    pts.append((r, y))
    a(f'<polyline points="{" ".join(f"{px},{py}" for px, py in pts)}" fill="none" stroke="{c}" stroke-width="2.2" stroke-linejoin="round"/>')
    line(r, y, x2, y, c)
    text(mid, y - 22, f"{label}  {value}", 13.5, 700, "middle")


def cap_v(x, y1, y2, label, value):
    mid = (y1 + y2) / 2
    line(x, y1, x, mid - 6)
    line(x - 20, mid - 6, x + 20, mid - 6, BLK, 3)
    line(x - 20, mid + 6, x + 20, mid + 6, BLK, 3)
    line(x, mid + 6, x, y2)
    text(x + 28, mid - 2, label, 14, 700)
    text(x + 28, mid + 16, value, 13, 500, color="#444")


def term(x, y, label, side="right"):
    a(f'<rect x="{x - 9}" y="{y - 9}" width="18" height="18" fill="#e8f5e9" stroke="{GRN}" stroke-width="2"/>')
    a(f'<circle cx="{x}" cy="{y}" r="4" fill="none" stroke="{GRN}" stroke-width="1.6"/>')
    if side == "right":
        text(x + 16, y - 12, label, 13, 700, color=GRN)
    else:
        text(x - 16, y - 12, label, 13, 700, "end", GRN)


a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Roboto, Arial, sans-serif">')
a(f'<rect width="{W}" height="{H}" fill="#fafafa"/>')
a(f'<rect x="0" y="0" width="{W}" height="58" fill="#111"/>')
text(28, 37, "HAMLET", 24, 800, color="#fff")
text(126, 37, "elektries", 18, 300, color="#fff")
text(W / 2 + 60, 37, "Pump relay board – dry-contact input filter (pull-up + resistor + capacitor)", 20, 500, "middle", "#fff")

# ======================================================== A: schematic, one channel
a('<rect x="20" y="76" width="690" height="500" rx="12" fill="#fff" stroke="#bbb" stroke-dasharray="6 5"/>')
text(36, 100, "A · ONE INPUT – schematic (IN1 shown; IN2 and FLOW are the same)", 14, 700, color="#555")

Y3, YA, YG = 160, 330, 500           # 3V3 rail, signal node A, GND rail
XT, XA, XB, XE = 200, 320, 500, 620  # terminal, node A, node B, ESP32 pins
# board outline
a(f'<rect x="{XT - 30}" y="128" width="{XE - XT + 20}" height="404" rx="8" fill="none" stroke="#999" stroke-dasharray="4 4"/>')
text(XT - 20, 146, "strip board", 11, 600, color="#888")
# ESP32 block
a(f'<rect x="{XE}" y="128" width="78" height="404" rx="8" fill="#eef4ff" stroke="#333" stroke-width="1.6"/>')
text(XE + 39, 150, "ESP32", 13, 700, "middle")
for lab, y, c in [("3V3", Y3, ORG), ("GPIO32", YA, GRN), ("GND", YG, BLK)]:
    a(f'<circle cx="{XE}" cy="{y}" r="5" fill="#fff" stroke="{c}" stroke-width="2"/>')
    text(XE + 10, y + 4, lab, 12, 700, color=c)
# rails
line(XA, Y3, XE - 5, Y3, ORG, 2.6); text(XA + 130, Y3 - 10, "3.3 V", 12, 700, "middle", ORG)
line(XT + 9, YG, XE - 5, YG, BLK, 2.6); text(XA + 130, YG + 22, "GND", 12, 700, "middle")
# terminals
term(XT, YA, "IN1", "left")
term(XT, YG, "GND", "left")
# field contact (outside the board)
XC = 80
line(XT - 9, YA, XC, YA, GRN, 2.4); line(XT - 9, YG, XC, YG, GRN, 2.4)
line(XC, YA, XC, 392, GRN, 2.4)
line(XC - 14, 392, XC + 14, 392, GRN, 2.6)          # NO contact (vertical)
line(XC - 14, 438, XC + 14, 438, GRN, 2.6)
line(XC, 438, XC, YG, GRN, 2.4)
text(XC - 6, 372, "", 10)
text(36, 470, "", 10)
for i, s in enumerate(["volt-free", "contact", "(NO)"]):
    text(XC + 22, 400 + i * 15, s, 11.5, 600, color=GRN)
text(XC, YA - 14, "twisted pair", 11, 400, "middle", "#666", True)
# R1 pull-up: 3V3 -> A
line(XA, Y3, XA, Y3); dot(XA, Y3, ORG)
res_v(XA, Y3, YA, "R1", "10 kΩ  pull-up")
# A node
line(XT + 9, YA, XA, YA, GRN, 2.4); dot(XA, YA)
text(XA - 8, YA + 26, "A", 14, 700, "end", "#555")
# R2 series: A -> B
res_h(XA, XB, YA, "R2", "1 kΩ")
dot(XB, YA)
text(XB + 8, YA + 26, "B", 14, 700, "start", "#555")
line(XB, YA, XE - 5, YA, GRN, 2.4)
# C1: B -> GND
cap_v(XB, YA, YG, "C1", "100 nF")
dot(XB, YG)

# ======================================================== B: how it works
a('<rect x="20" y="592" width="690" height="330" rx="12" fill="#fff" stroke="#bbb" stroke-dasharray="6 5"/>')
text(36, 616, "B · HOW IT WORKS", 14, 700, color="#555")
rows = [
    ("Contact open", "R1 pulls A and the GPIO up to 3.3 V  →  input OFF"),
    ("Contact closed", "A goes to 0 V (0.33 mA through the contact)  →  input ON"),
    ("R1 10 kΩ pull-up", "sets the level when the contact is open – stronger than the ESP32's own (~45 kΩ)"),
    ("R2 1 kΩ series", "limits current into the pin if a spike or a wiring mistake hits the cable"),
    ("C1 100 nF", "with R2 it soaks up short spikes from contactors and motors next to the cable"),
    ("Firmware", "50 ms debounce on IN1 / IN2 – the pin must stay changed for 50 ms to count"),
]
y = 648
for head, body in rows:
    text(40, y, head, 13, 700)
    text(200, y, body, 13)
    y += 30
text(40, y + 8, "Old or dusty contacts (silver aux blocks)? Use 2.2 kΩ for R1 – 1.5 mA keeps the contact clean.", 12.5, 600, color="#a35b00")
text(40, y + 32, "Never put panel voltage on IN1 / IN2 / FLOW – only a contact that just opens and closes.", 12.5, 600, color="#c62828")

# ======================================================== C: strip board layout
a('<rect x="725" y="76" width="755" height="590" rx="12" fill="#fff" stroke="#bbb" stroke-dasharray="6 5"/>')
text(741, 100, "C · STRIP BOARD LAYOUT – all three inputs (copper strips run left to right)", 14, 700, color="#555")
BX0, BX1 = 810, 1330
HOLE0, PITCH = 832, 25
def hx(n):
    return HOLE0 + n * PITCH
# 10 strips: every part sits between two neighbouring strips; the two 3V3 and two GND strips are joined by wire links
rows10 = [("3V3", ORG, "3V3"), ("IN1 · A", GRN, ""), ("IN1 · B", GRN, "GPIO32"), ("GND", BLK, ""),
          ("IN2 · B", GRN, "GPIO33"), ("IN2 · A", GRN, ""), ("3V3", ORG, ""), ("FLOW · A", TEAL, ""),
          ("FLOW · B", TEAL, "GPIO25"), ("GND", BLK, "GND")]
RY = [148 + i * 40 for i in range(10)]
a(f'<rect x="{BX0}" y="{RY[0] - 22}" width="{BX1 - BX0}" height="{RY[-1] - RY[0] + 44}" rx="6" fill="#e9dcc7" stroke="#8d6e4a" stroke-width="1.6"/>')
for (lab, c, _), y in zip(rows10, RY):
    a(f'<rect x="{BX0 + 6}" y="{y - 9}" width="{BX1 - BX0 - 12}" height="18" rx="3" fill="{CU}" opacity=".55"/>')
    for n in range(20):
        a(f'<circle cx="{hx(n)}" cy="{y}" r="2.6" fill="#5d4630"/>')
    text(BX0 - 10, y + 5, lab, 12, 700, "end", c)

# screw terminal (IN1, GND, IN2, FLOW)
a(f'<rect x="{hx(0) - 16}" y="{RY[1] - 18}" width="32" height="{RY[7] - RY[1] + 36}" rx="4" fill="#2e7d32" opacity=".9"/>')
for r, lab in [(1, "IN1"), (3, "GND"), (5, "IN2"), (7, "FLOW")]:
    a(f'<circle cx="{hx(0)}" cy="{RY[r]}" r="10" fill="#cfd8dc" stroke="#37474f" stroke-width="1.5"/>')
    line(hx(0) - 6, RY[r] - 6, hx(0) + 6, RY[r] + 6, "#37474f", 2)
    text(hx(0) + 20, RY[r] - 10, lab, 11, 800, "start", "#1b5e20")
text(BX0, RY[0] - 30, "4-way screw terminal (5 mm pitch = every 2nd strip)", 10.5, 700, "start", "#2e7d32")


def part(n, r1, r2, label, kind):
    x, y1, y2 = hx(n), RY[r1], RY[r2]
    if y1 > y2:
        y1, y2 = y2, y1
    for y in (y1, y2):
        a(f'<circle cx="{x}" cy="{y}" r="4.5" fill="#9e9e9e" stroke="#333" stroke-width="1.3"/>')
    line(x, y1, x, y2, "#555", 1.8)
    mid = (y1 + y2) / 2
    if kind == "R":
        a(f'<rect x="{x - 8}" y="{mid - 13}" width="16" height="26" rx="7" fill="#d9c7a1" stroke="#7a6346" stroke-width="1.3"/>')
    else:
        a(f'<rect x="{x - 9}" y="{mid - 10}" width="18" height="20" rx="4" fill="#ffd54f" stroke="#a37b00" stroke-width="1.3"/>')
    text(x + 13, mid + 4, label, 10.5, 700, "start", "#333")


# channel 1:  3V3 -10k- A1 -1k- B1 -100n- GND
part(3, 0, 1, "10k", "R"); part(6, 1, 2, "1k", "R"); part(9, 2, 3, "100n", "C")
# channel 2:  GND -100n- B2 -1k- A2 -10k- 3V3
part(9, 3, 4, "100n", "C"); part(6, 4, 5, "1k", "R"); part(3, 5, 6, "10k", "R")
# channel 3:  3V3 -10k- A3 -1k- B3 -100n*- GND
part(3, 6, 7, "10k", "R"); part(6, 7, 8, "1k", "R"); part(9, 8, 9, "100n*", "C")


def link(n, r1, r2, color, label):
    x, y1, y2 = hx(n), RY[r1], RY[r2]
    for y in (y1, y2):
        a(f'<circle cx="{x}" cy="{y}" r="4.5" fill="#9e9e9e" stroke="#333" stroke-width="1.3"/>')
    a(f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="{color}" stroke-width="7" stroke-linecap="round" opacity=".9"/>')
    a(f'<text x="{x - 10}" y="{(y1 + y2) / 2}" font-size="11" font-weight="700" fill="{color}" text-anchor="middle" transform="rotate(-90 {x - 10} {(y1 + y2) / 2})">{label}</text>')


link(13, 0, 6, ORG, "wire link 3V3")
link(15, 3, 9, BLK, "wire link GND")
# wires off the right edge to the ESP32
for (lab, c, to), y in zip(rows10, RY):
    if to:
        a(f'<circle cx="{hx(19)}" cy="{y}" r="4.5" fill="#9e9e9e" stroke="#333" stroke-width="1.3"/>')
        line(hx(19), y, BX1 + 18, y, c, 3)
        text(BX1 + 22, y + 5, f"→ ESP32 {to}", 11.5, 700, color=c)
text((BX0 + BX1) / 2, RY[-1] + 44, "Every part sits between two neighbouring strips – no track cuts. Mount R / C upright or bent flat.", 11.5, 600, "middle", "#555")
text((BX0 + BX1) / 2, RY[-1] + 62, "* FLOW with a hall sensor (YF-S201 etc.): leave this 100 nF out – it would round off the fast pulses.", 11.5, 600, "middle", TEAL)

# ======================================================== D: parts / checks
a('<rect x="725" y="682" width="755" height="240" rx="12" fill="#fff" stroke="#bbb" stroke-dasharray="6 5"/>')
text(741, 706, "D · PARTS AND CHECKS", 14, 700, color="#555")
lines = [
    ("Parts (3 inputs):", "3 × 10 kΩ, 3 × 1 kΩ (¼ W), 3 × 100 nF ceramic (marked 104), strip board 10 strips × 20 holes,"),
    ("", "4-way screw terminal (5 mm), 2 wire links + 5 wires to the ESP32 (3V3, GND, GPIO32, GPIO33, GPIO25)."),
    ("Before power:", "meter on ohms – 3V3 to GND must NOT be a short. Each A strip to 3V3 = 10 kΩ, A to B = 1 kΩ."),
    ("After power:", "IN1 open → 3.3 V on GPIO32. Short IN1 to GND with a wire → 0 V, “Starter AUTO” turns ON in HA."),
    ("Hall flow sensor:", "most are open-collector – the 10 kΩ pull-up to 3.3 V is all they need (power the sensor at 5 V)."),
    ("", "If SIG measures 5 V with nothing connected, it has its own pull-up: use a 10k / 20k divider instead."),
]
y = 738
for head, body in lines:
    if head:
        text(741, y, head, 12.5, 700)
    text(860, y, body, 12.5)
    y += 28
a("</svg>")

Path(__file__).with_name("inputs.svg").write_text("\n".join(out), encoding="utf-8")
print("wrote inputs.svg")
