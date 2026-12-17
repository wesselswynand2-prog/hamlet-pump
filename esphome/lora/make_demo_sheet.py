"""Draws esphome/lora/demo.svg – the LoRa demo: how it talks, bench wiring, test steps. Run: python3 make_demo_sheet.py"""
from pathlib import Path

W, H = 1500, 1000
out: list[str] = []
GRN, BLK, ORG, RED, BLU, PUR, TEAL, LORA = "#2e9e4f", "#222", "#ef8a00", "#d32f2f", "#1e6fd9", "#8e44ad", "#00897b", "#c2185b"


def a(x):
    out.append(x)


def text(x, y, s, size=13, weight=400, anchor="start", color="#222", italic=False):
    s = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    st = ' font-style="italic"' if italic else ""
    a(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}"{st}>{s}</text>')


def line(x1, y1, x2, y2, c=BLK, w=2.2, dash="", arrow=False):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    m = ' marker-end="url(#arr)"' if arrow else ""
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"{d}{m}/>')


def box(x, y, w, h, fill="#fff", stroke="#333", r=10, sw=1.6):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def panel(x, y, w, h, title):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#fff" stroke="#bbb" stroke-dasharray="6 5"/>')
    text(x + 16, y + 24, title, 14, 700, color="#555")


def heltec(x, y, label, sub):
    """A Heltec WiFi LoRa 32 V3, drawn simply."""
    box(x, y, 190, 110, "#1a237e", "#0d1442", 8)
    box(x + 30, y + 14, 92, 46, "#0b0f2a", "#555", 3, 1)          # OLED
    text(x + 76, y + 33, label, 10, 700, "middle", "#7fd3ff")
    text(x + 76, y + 48, sub, 9, 400, "middle", "#7fd3ff")
    a(f'<rect x="{x + 150}" y="{y + 16}" width="24" height="24" rx="3" fill="#cfd8dc" stroke="#37474f"/>')  # SX1262 can
    text(x + 162, y + 54, "SX1262", 8.5, 700, "middle", "#cfd8dc")
    a(f'<rect x="{x - 14}" y="{y + 40}" width="16" height="28" rx="3" fill="#9e9e9e" stroke="#555"/>')      # USB-C
    text(x + 95, y + 98, "Heltec WiFi LoRa 32 V3", 10.5, 700, "middle", "#c5cae9")
    # antenna
    line(x + 186, y + 22, x + 214, y + 22, "#bdbdbd", 3)
    a(f'<rect x="{x + 212}" y="{y - 40}" width="10" height="70" rx="5" fill="#424242"/>')
    text(x + 217, y - 46, "868 MHz", 10, 700, "middle", LORA)


a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Roboto, Arial, sans-serif">')
a('<defs><marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
  '<path d="M0 0 L10 5 L0 10 z" fill="context-stroke"/></marker></defs>')
a(f'<rect width="{W}" height="{H}" fill="#fafafa"/>')
a(f'<rect x="0" y="0" width="{W}" height="58" fill="#111"/>')
text(28, 37, "HAMLET", 24, 800, color="#fff")
text(126, 37, "elektries", 18, 300, color="#fff")
text(W / 2 + 60, 37, "LoRa pump board – DEMO on the bench (no Wi-Fi at the pump)", 20, 500, "middle", "#fff")

# ======================================================== 1: how it talks
panel(20, 76, 1460, 330, "1 · HOW IT TALKS")
# pump side
box(40, 112, 470, 276, "#f6f8ff", "#9fa8da")
text(56, 136, "AT THE PUMP – no Wi-Fi", 13, 800, color="#3949ab")
heltec(70, 186, "BOREHOLE 1", "LoRa -72dBm", )
text(300, 170, "pump-node.yaml", 12, 700, color="#3949ab")
for i, s in enumerate(["relay RUN (GPIO5) + RESET (GPIO4)", "STARTER AUTO (GPIO47)", "RUN SIGNAL (GPIO48)",
                       "FLOW pulses (GPIO7)", "own failsafe: no gateway 10 min", "  → relay off; max run 6 h"]):
    text(300, 194 + i * 20, s, 12, 400, color="#333")
# gateway side
box(990, 112, 470, 276, "#f6fff8", "#a5d6a7")
text(1006, 136, "AT THE HOUSE – on Wi-Fi", 13, 800, color="#2e7d32")
heltec(1010, 186, "GATEWAY", "link OK 12s")
text(1250, 170, "gateway.yaml", 12, 700, color="#2e7d32")
for i, s in enumerate(["Pump switch (real relay state)", "Starter AUTO · Run signal", "Flow · Water total",
                       "LoRa link · RSSI · Last heard", "Reset pulse button", "no HA 10 min → tells pump stop"]):
    text(1250, 194 + i * 20, s, 12, 400, color="#333")
# LoRa link
for k, (y, txt, d) in enumerate([(232, "starter AUTO · run signal · relay · flow · water total · RSSI", "r"),
                                 (290, "run command · reset · heartbeat", "l")]):
    if d == "r":
        line(560, y, 940, y, LORA, 3, "", True)
    else:
        line(940, y, 560, y, LORA, 3, "", True)
    text(750, y - 10, txt, 12, 600, "middle", LORA)
text(750, 330, "LoRa 868.1 MHz · SF9 / 125 kHz · AES-encrypted · rolling code", 12.5, 700, "middle", LORA)
text(750, 350, "changes go straight away · full status every 60 s · ~1–5 km (antenna height!)", 12, 400, "middle", "#666")
# HA
text(1006, 366, "Wi-Fi → Home Assistant → Hamlet Pump (sees a normal pump switch)", 12, 600, color="#2e7d32")
text(56, 366, "real one: relay module + dry-contact inputs, like the Wi-Fi board", 12, 600, color="#3949ab")

# ======================================================== 2: HA side
panel(20, 422, 560, 270, "2 · HOME ASSISTANT")
box(40, 458, 520, 214, "#fff", "#ddd")
text(56, 482, "Hamlet Pump → Configure (Borehole) – map the GATEWAY's entities:", 12.5, 700)
rows = [("Pump switch", "switch.pump_gateway_pump"), ("Pump running signal", "binary_sensor.pump_gateway_run_signal"),
        ("Starter selector on AUTO", "binary_sensor.pump_gateway_starter_auto"), ("Flow", "sensor.pump_gateway_flow"),
        ("Water meter total", "sensor.pump_gateway_water_total")]
for i, (k, v) in enumerate(rows):
    text(56, 512 + i * 24, k, 12.5, 600)
    text(250, 512 + i * 24, v, 12, 400, color="#1565c0")
text(56, 646, "Also on the gateway: LoRa link, Gateway hears node / Node hears gateway (dBm), Last heard.", 11.5, 400, color="#555")
text(56, 662, "The Pump switch only shows ON once the node confirms its relay closed – a lost packet is retried.", 11.5, 400, color="#555")

# ======================================================== 3: bench wiring (node)
panel(596, 422, 884, 270, "3 · BENCH WIRING – pump node (the gateway only needs USB power + antenna)")
hx, hy = 640, 470
box(hx, hy, 230, 190, "#1a237e", "#0d1442", 8)
text(hx + 115, hy + 22, "Heltec V3 – header pins", 12, 700, "middle", "#c5cae9")
pins = [("GPIO47", "STARTER AUTO", GRN), ("GPIO48", "RUN SIGNAL", GRN), ("GPIO6", "demo pulses out", TEAL), ("GPIO7", "FLOW in", TEAL),
        ("GPIO5", "RELAY RUN", BLU), ("GPIO4", "RELAY RESET", PUR), ("GND", "", BLK)]
for i, (p, f, c) in enumerate(pins):
    y = hy + 44 + i * 21
    a(f'<circle cx="{hx + 230}" cy="{y}" r="5" fill="#ffd54f" stroke="#a37b00"/>')
    text(hx + 220, y + 4, p, 11.5, 700, "end", "#fff")
X1 = hx + 236
# buttons to GND
def button(x, y, label, c):
    line(X1, y, x, y, c, 2.4)
    a(f'<rect x="{x}" y="{y - 11}" width="34" height="22" rx="4" fill="#eee" stroke="{c}" stroke-width="1.6"/>')
    a(f'<circle cx="{x + 17}" cy="{y}" r="6" fill="{c}"/>')
    line(x + 34, y, x + 60, y, BLK, 2)
    text(x + 66, y + 4, f"{label} → GND", 11.5, 700, "start", c)
button(930, hy + 44, "push button / jumper", GRN)
button(930, hy + 65, "push button / jumper", GRN)
# jumper 6 -> 7
a(f'<path d="M{X1} {hy + 86} C {X1 + 50} {hy + 86}, {X1 + 50} {hy + 107}, {X1} {hy + 107}" fill="none" stroke="{TEAL}" stroke-width="3"/>')
text(X1 + 58, hy + 101, "jumper GPIO6 → GPIO7 = fake water meter (30 L/min while the relay is on)", 11.5, 700, "start", TEAL)
# relay outputs
line(X1, hy + 128, 930, hy + 128, BLU, 2.4)
text(940, hy + 132, "LED + 330 Ω to GND, or relay module IN1 (the board's white LED lights too)", 11.5, 600, "start", BLU)
line(X1, hy + 149, 930, hy + 149, PUR, 2.4)
text(940, hy + 153, "LED + 330 Ω to GND, or relay module IN2 (1 s pulse on Reset)", 11.5, 600, "start", PUR)
line(X1, hy + 170, 930, hy + 170, BLK, 2.4)
text(940, hy + 174, "common GND for buttons and LEDs", 11.5, 600, "start", BLK)
text(640, hy + 212, "Screw the antennas on BEFORE plugging in USB – transmitting without one can damage the radio.", 12, 700, color=RED)

# ======================================================== 4: test steps
panel(20, 708, 1460, 272, "4 · DEMO TEST")
steps = [
    "1. Flash both boards (ESPHome → Install → Plug into this computer). The gateway joins Wi-Fi; Home Assistant finds “Pump gateway”.",
    "2. Within a minute both screens show the other side: “LoRa 12s  -45dBm”. Home Assistant: LoRa link = Connected.",
    "3. Close STARTER AUTO (jumper to GND) → screens & HA show AUTO.  Hamlet Pump → Run 10 min → node's LED lights, HA Pump switch turns ON.",
    "4. Close RUN SIGNAL → HA shows Running. Flow ~30 L/min, Water total counts up. Open it again → after 20 s Hamlet Pump: “Pump didn't start”.",
    "5. Unplug the gateway → node keeps running, after 10 min its relay drops and the screen shows NO LINK. Plug back in → it follows HA again.",
    "6. Range test: node on a power bank, walk / drive it out. Watch dBm and SNR on both screens – link is fine down to about -120 dBm / SNR -10 dB.",
    "   Higher antenna = more range. For the real one: outdoor 868 MHz antenna on a mast at each end, gateway inside the house on Wi-Fi.",
]
for i, s in enumerate(steps):
    text(40, 762 + i * 30, s, 13, 400 if not s.startswith("   ") else 400, color="#222" if not s.startswith("   ") else "#666")
a("</svg>")

Path(__file__).with_name("demo.svg").write_text("\n".join(out), encoding="utf-8")
print("wrote demo.svg")
