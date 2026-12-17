"""Draws esphome/wiring.svg – the Hamlet Pump relay board wiring diagram. Run: python3 esphome/make_wiring.py"""
from pathlib import Path

W, H = 1500, 1060
out: list[str] = []
RED, BLK, BLU, ORG, GRN, PUR, GRY = "#d32f2f", "#222", "#1e6fd9", "#ef8a00", "#2e9e4f", "#8e44ad", "#888"


def a(x):
    out.append(x)


def text(x, y, s, size=13, weight=400, anchor="start", color="#222", italic=False):
    s = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    st = ' font-style="italic"' if italic else ""
    a(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}"{st}>{s}</text>')


def box(x, y, w, h, title, sub="", fill="#fff", stroke="#333"):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>')
    text(x + w / 2, y + 22, title, 15, 600, "middle")
    if sub:
        for i, line in enumerate(sub.split("\n")):
            text(x + w / 2, y + 40 + i * 15, line, 11.5, 400, "middle", "#555")


def pin(x, y, label, side="r", color="#333"):
    a(f'<circle cx="{x}" cy="{y}" r="4" fill="#fff" stroke="{color}" stroke-width="1.8"/>')
    if side == "r":
        text(x - 10, y + 4, label, 12, 500, "end")
    else:
        text(x + 10, y + 4, label, 12, 500, "start")


def wire(pts, color, w=2.4, dash=""):
    d = " ".join(f"{'M' if i == 0 else 'L'}{x} {y}" for i, (x, y) in enumerate(pts))
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    a(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"{ds}/>')


def dot(x, y, color):
    a(f'<circle cx="{x}" cy="{y}" r="3.6" fill="{color}"/>')


def contact_no(x, y, label="", color="#333", horiz=True):
    """Normally-open contact on a horizontal wire, 40 px wide, starting at x."""
    a(f'<line x1="{x}" y1="{y}" x2="{x + 12}" y2="{y}" stroke="{color}" stroke-width="2"/>')
    a(f'<line x1="{x + 12}" y1="{y - 10}" x2="{x + 12}" y2="{y + 10}" stroke="{color}" stroke-width="2"/>')
    a(f'<line x1="{x + 28}" y1="{y - 10}" x2="{x + 28}" y2="{y + 10}" stroke="{color}" stroke-width="2"/>')
    a(f'<line x1="{x + 28}" y1="{y}" x2="{x + 40}" y2="{y}" stroke="{color}" stroke-width="2"/>')
    if label:
        text(x + 20, y - 15, label, 11, 500, "middle", "#333")


def contact_nc(x, y, label="", color="#333"):
    contact_no(x, y, "", color)
    a(f'<line x1="{x + 8}" y1="{y + 10}" x2="{x + 32}" y2="{y - 10}" stroke="{color}" stroke-width="2"/>')
    if label:
        text(x + 20, y - 15, label, 11, 500, "middle", "#333")


def coil(x, y, label):
    a(f'<rect x="{x}" y="{y - 12}" width="40" height="24" fill="#fff" stroke="#333" stroke-width="2"/>')
    text(x + 20, y + 4, label, 11, 600, "middle")


def term(x, y, label, color="#333", side="below"):
    a(f'<rect x="{x - 7}" y="{y - 7}" width="14" height="14" fill="#f6f6f6" stroke="{color}" stroke-width="1.6"/>')
    if side == "below":
        text(x, y + 22, label, 11, 600, "middle")
    elif side == "above":
        text(x, y - 13, label, 11, 600, "middle")
    elif side == "left":
        text(x - 12, y + 4, label, 11, 600, "end")
    else:
        text(x + 12, y + 4, label, 11, 600, "start")


a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Roboto, Arial, sans-serif">')
a(f'<rect width="{W}" height="{H}" fill="#fafafa"/>')
# ---------------------------------------------------------------- header
a(f'<rect x="0" y="0" width="{W}" height="58" fill="#111"/>')
text(28, 37, "HAMLET", 24, 800, color="#fff")
text(126, 37, "elektries", 18, 300, color="#fff")
text(W / 2 + 60, 37, "Pump relay board – ESP32 + 2 relays + 2 dry-contact inputs + flow", 20, 500, "middle", "#fff")
text(W - 28, 37, "firmware: esphome/hamlet-pump-relay.yaml", 12, 400, "end", "#bbb")

# ---------------------------------------------------------------- the board
a('<rect x="20" y="76" width="745" height="560" rx="12" fill="#fff" stroke="#bbb" stroke-dasharray="6 5"/>')
text(36, 100, "1 · THE BOARD (in a small DIN enclosure inside the panel)", 14, 700, color="#555")

# PSU
box(40, 130, 170, 150, "5 V supply", "HLK-PM05 or\nMean Well IRM-05-5\n230 V AC → 5 V DC")
pin(40, 220, "L", "l"); pin(40, 252, "N", "l")
text(140, 300, "L / N from the panel's control supply (fused 2 A)", 10.5, 400, "middle", "#777")
wire([(22, 220), (36, 220)], "#8b5a2b"); wire([(22, 252), (36, 252)], "#1565c0")
pin(210, 220, "+5V"); pin(210, 252, "GND")

# ESP32
box(280, 130, 200, 400, "ESP32 DevKit V1", "esp32dev · ESPHome", fill="#eef4ff")
pins = [("VIN 5V", 220), ("GND", 252), ("GPIO26", 300), ("GPIO27", 332), ("3V3", 390), ("GPIO32", 430), ("GPIO33", 462), ("GPIO2 LED", 500)]
for lab, y in pins:
    pin(480, y, lab)
pin(280, 220, "VIN", "l"); pin(280, 252, "GND", "l")
wire([(214, 220), (276, 220)], RED); wire([(214, 252), (276, 252)], BLK)
text(380, 516, "on-board blue LED = status", 10.5, 400, "middle", "#777", True)

# Flow pulse input (water meter reed contact or hall-effect flow sensor)
TEAL = "#00897b"
box(40, 330, 185, 200, "Water meter /", "flow sensor", fill="#e9f7f5")
text(52, 396, "reed (meter):", 11, 600, color="#333"); text(52, 411, "SIG + GND", 11, 400, color="#555")
text(52, 436, "hall (YF-S201):", 11, 600, color="#333"); text(52, 451, "SIG, +5V, GND", 11, 400, color="#555")
for lab, y in [("SIG", 362), ("+5V", 412), ("GND", 462)]:
    term(225, y, lab, TEAL, "left")
pin(280, 362, "GPIO25", "l")
wire([(232, 362), (276, 362)], TEAL)
wire([(250, 220), (250, 412), (232, 412)], RED); dot(250, 220, RED)
wire([(262, 252), (262, 462), (232, 462)], BLK); dot(262, 252, BLK)
text(132, 490, "reed: 10 kΩ to 3V3 + 100 nF", 10.5, 500, "middle", TEAL)
text(132, 506, "hall at 5 V: 10k / 20k divider", 10.5, 500, "middle", TEAL)
text(132, 521, "on SIG (keep 3.3 V max)", 10.5, 400, "middle", "#666")

# Relay module
box(575, 130, 170, 230, "2-ch relay module", "5 V coils, opto inputs\n(SRD-05VDC, 10 A)", fill="#fff7ee")
for lab, y in [("VCC", 220), ("GND", 252), ("IN1", 300), ("IN2", 332)]:
    pin(575, y, lab, "l")
wire([(484, 220), (530, 220), (530, 220), (571, 220)], RED)
wire([(484, 252), (540, 252), (571, 252)], BLK)
wire([(484, 300), (571, 300)], BLU); wire([(484, 332), (571, 332)], PUR)
text(510, 294, "RUN", 10.5, 700, "middle", BLU); text(510, 326, "RESET", 10.5, 700, "middle", PUR)
# relay contacts on the right
for lab, y in [("K1 COM", 230), ("K1 NO", 256), ("K2 COM", 300), ("K2 NO", 326)]:
    term(745, y, lab, side="left")

# Dry-contact inputs (volt-free contacts straight to the ESP32, with a small RC filter)
box(575, 390, 170, 200, "Dry-contact inputs", "10 kΩ pull-up · 1 kΩ series\n100 nF to GND (per input)", fill="#effaf2")
for lab, y in [("3V3", 470), ("GND", 498), ("GPIO32", 526), ("GPIO33", 554)]:
    pin(575, y, lab, "l")
wire([(484, 390), (510, 390), (510, 470), (571, 470)], ORG)
text(498, 384, "3V3", 10.5, 700, "middle", ORG)
wire([(540, 252), (540, 498), (571, 498)], BLK); dot(540, 252, BLK)
wire([(484, 430), (520, 430), (520, 526), (571, 526)], GRN)
wire([(484, 462), (500, 462), (500, 554), (571, 554)], GRN)
for lab, y in [("IN1", 476), ("IN2", 516), ("GND", 556)]:
    term(745, y, lab, side="left")
text(660, 610, "contact closed = input ON", 10.5, 400, "middle", "#777", True)

# legend
lx, ly = 40, 560
for c, lab, x, y in [(RED, "+5 V", 40, ly), (BLK, "GND", 152, ly), (ORG, "3.3 V", 264, ly), ("#00897b", "flow pulses", 376, ly),
                     (BLU, "relay 1 – RUN", 40, ly + 22), (PUR, "relay 2 – RESET", 200, ly + 22), (GRN, "inputs", 376, ly + 22)]:
    wire([(x, y), (x + 26, y)], c, 3)
    text(x + 34, y + 4, lab, 12)
text(40, 618, "IN1 / IN2 take volt-free (dry) contacts only – never connect panel voltage to them.", 11.5, 500, color="#a33")

# ---------------------------------------------------------------- panel A: DOL starter
a('<rect x="785" y="76" width="695" height="390" rx="12" fill="#fff" stroke="#bbb" stroke-dasharray="6 5"/>')
text(801, 100, "2A · DOL / star-delta STARTER (230 V control)", 14, 700, color="#555")
Lx, Nx = 820, 1455
wire([(Lx, 120), (Lx, 440)], "#8b5a2b", 3); wire([(Nx, 120), (Nx, 440)], "#1565c0", 3)
text(Lx, 116, "L", 13, 700, "middle", "#8b5a2b"); text(Nx, 116, "N", 13, 700, "middle", "#1565c0")
text(Lx + 8, 132, "via control MCB", 10, 400, "start", "#777")
# rung 1: stop, selector HAND / AUTO, coil, overload
y1 = 175
wire([(Lx, y1), (850, y1)], "#333", 2); dot(Lx, y1, "#333")
contact_nc(850, y1, "STOP")
wire([(890, y1), (925, y1)], "#333", 2)
dot(925, y1, "#333")
# HAND branch straight
contact_no(925, y1, "HAND")
wire([(965, y1), (1180, y1)], "#333", 2)
# AUTO branch down then through board K1
y1b = 235
wire([(925, y1), (925, y1b), (945, y1b)], "#333", 2)
contact_no(945, y1b, "AUTO")
wire([(985, y1b), (1015, y1b)], "#333", 2)
term(1030, y1b, "K1 COM", BLU, "below"); wire([(1037, y1b), (1068, y1b)], BLU, 2.4, "6 4")
term(1075, y1b, "K1 NO", BLU, "below")
wire([(1082, y1b), (1180, y1b), (1180, y1)], "#333", 2)
dot(1180, y1, "#333")
text(1053, y1b - 16, "board relay 1", 10.5, 600, "middle", BLU)
wire([(1180, y1), (1250, y1)], "#333", 2)
coil(1250, y1, "K1M")
text(1270, y1 - 18, "contactor coil A1–A2", 10, 400, "middle", "#555")
wire([(1290, y1), (1330, y1)], "#333", 2)
contact_nc(1330, y1, "O/L 95-96")
wire([(1370, y1), (Nx, y1)], "#333", 2); dot(Nx, y1, "#333")
# inputs: volt-free contacts, NOT on the L-N ladder
a('<rect x="840" y="282" width="595" height="150" rx="8" fill="#f4fbf6" stroke="#2e9e4f" stroke-dasharray="5 4"/>')
text(856, 302, "Volt-free contacts – separate contact blocks, no L or N on them", 11.5, 700, color=GRN)
for y, lab, inp, what in [(345, "selector AUTO (extra NO block)", "IN1", "= STARTER AUTO"), (405, "K1M aux 13-14 (NO)", "IN2", "= RUN SIGNAL")]:
    term(900, y, inp, GRN, "below")
    wire([(907, y), (1010, y)], GRN)
    contact_no(1010, y, lab, GRN)
    wire([(1050, y), (1153, y)], GRN)
    term(1160, y, "GND", GRN, "below")
    text(1300, y + 4, what, 11.5, 700, "middle", GRN)
text(1132, 452, "HAND and STOP work without the board – the relay only replaces the AUTO path.", 11, 400, "middle", "#555", True)

# ---------------------------------------------------------------- panel B: VFD
a('<rect x="785" y="482" width="695" height="336" rx="12" fill="#fff" stroke="#bbb" stroke-dasharray="6 5"/>')
text(801, 506, "2B · VFD (Delta CP2000 shown – terminals on the control board)", 14, 700, color="#555")
# VFD terminal strip
vx, vy = 1205, 566
a(f'<rect x="{vx}" y="{vy}" width="250" height="240" rx="8" fill="#f2f2f2" stroke="#333" stroke-width="1.6"/>')
text(vx + 125, vy + 22, "CP2000 control terminals", 13, 600, "middle")
text(vx + 125, vy + 232, "check parameter numbers in the drive manual", 10, 400, "middle", "#888", True)
vt = [("FWD", 600), ("MI5", 640), ("DCM", 680), ("RA", 752), ("RC", 776)]
for lab, y in vt:
    term(vx, y, lab, "#333", "right")
text(vx + 70, 604, "run forward", 10.5, 400, "start", "#666")
text(vx + 70, 644, "set 02-05 = 5 (reset)", 10.5, 400, "start", "#666")
text(vx + 70, 684, "digital common", 10.5, 400, "start", "#666")
text(vx + 70, 764, "relay: 02-13 = 1 (running)", 10.5, 400, "start", "#666")
# board terminals on left
bx = 860
term(bx, 600, "K1 NO", BLU, "left"); term(bx, 680 - 20, "K1 COM", BLU, "left")
wire([(bx + 7, 600), (vx - 7, 600)], BLU)
wire([(bx + 7, 660), (1000, 660), (1000, 680), (vx - 7, 680)], BLU)
term(bx, 625, "K2 NO", PUR, "left"); term(bx, 700 - 5, "K2 COM", PUR, "left")
wire([(bx + 7, 625), (1150, 625), (1150, 640), (vx - 7, 640)], PUR)
wire([(bx + 7, 695), (1020, 695), (1020, 680)], PUR); dot(1020, 680, PUR); dot(1000, 680, BLU)
# IN2 straight from the VFD relay RA/RC (volt-free)
term(bx, 752, "IN2", GRN, "left"); term(bx, 776, "GND", GRN, "left")
wire([(bx + 7, 752), (vx - 7, 752)], GRN)
wire([(bx + 7, 776), (vx - 7, 776)], GRN)
text(1040, 744, "volt-free relay contact – straight to the board", 10.5, 600, "middle", GRN)
text(820, 534, "Relay 1 closes FWD–DCM = run.", 11.5, 600)
text(820, 552, "Relay 2 pulses MI5–DCM = fault reset.", 11.5, 600)
text(1070, 534, "Run source 00-21 = 1 (terminals)", 11, 400, color="#555")
text(1070, 552, "IN1: selector AUTO contact to IN1 / GND", 11, 400, color="#555")

# ---------------------------------------------------------------- notes
a('<rect x="20" y="652" width="745" height="390" rx="12" fill="#fff" stroke="#bbb" stroke-dasharray="6 5"/>')
text(36, 676, "3 · PARTS AND NOTES", 14, 700, color="#555")
notes = [
    ("ESP32 DevKit V1 (30-pin)", "ESPHome, Wi-Fi to the site's Home Assistant"),
    ("2-ch 5 V relay module with optocouplers", "SRD-05VDC-SL-C, contacts 10 A / 250 V – only switch control circuits"),
    ("Inputs: 10 kΩ, 1 kΩ, 100 nF per input", "on a strip board – screw terminals IN1, IN2, GND, twisted pair to the contacts"),
    ("HLK-PM05 or Mean Well IRM-05-5", "5 V 1 A from the panel's control supply, with a 2 A fuse"),
    ("DIN-rail enclosure + 3 A MCB / fuse", "label the board's 230 V terminals"),
]
y = 704
for part, why in notes:
    text(40, y, "•", 14, 700); text(56, y, part, 12.5, 600); text(56, y + 16, why, 11.5, 400, color="#555")
    y += 40
y += 6
for line in [
    "Safety built into the board:",
    "  – starts with the relay OFF after a power cut; Hamlet Pump decides within seconds",
    "  – no Home Assistant for 10 min while running → relay off (failsafe_minutes)",
    "  – never runs longer than 6 h in one go (max_run_minutes)",
    "Hamlet Pump → Configure: Pump switch = switch.<name>_pump · Pump running signal =",
    "  binary_sensor.<name>_run_signal · Starter on AUTO = binary_sensor.<name>_starter_auto",
    "  Flow = sensor.<name>_flow · Water meter total = sensor.<name>_water_total",
]:
    text(40, y, line, 11.5, 600 if line.endswith(":") else 400, color="#333")
    y += 18

# panel C hint for other types
a('<rect x="785" y="830" width="695" height="212" rx="12" fill="#fff" stroke="#bbb" stroke-dasharray="6 5"/>')
text(801, 852, "4 · CHECK IT", 14, 700, color="#555")
for i, line in enumerate([
    "1. Selector on OFF → Pumps page shows “Not in AUTO”. On AUTO → “Starter: AUTO”.",
    "2. Pumps page → Run 10 min → relay 1 clicks, contactor pulls in, page shows “Running”.",
    "3. Trip the overload (or open the isolator) and press Run → after 20 s “Pump didn't start”.",
    "4. Selector to HAND → pump runs, page shows “In HAND” and sends one alert.",
    "5. Unplug the Wi-Fi router while it runs → the relay drops out after 10 min.",
    "6. Open a tap / run the pump → Flow shows L/min, Water total counts up. Set it to the meter dial.",
    "7. Installer settings → Learn from this run (with a power / current sensor).",
]):
    text(801, 878 + i * 22, line, 12.5)
a("</svg>")

Path(__file__).with_name("wiring.svg").write_text("\n".join(out), encoding="utf-8")
print("wrote wiring.svg")
