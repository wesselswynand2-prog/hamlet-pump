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


def board(x, y, label, sub):
    """ESP32 DevKit + Ai-Thinker Ra-02 on its breakout, drawn simply."""
    box(x, y, 120, 110, "#212121", "#000", 6)                       # DevKit
    a(f'<rect x="{x + 30}" y="{y + 14}" width="60" height="50" rx="3" fill="#bdbdbd" stroke="#616161"/>')
    text(x + 60, y + 44, "ESP32", 11, 800, "middle", "#333")
    a(f'<rect x="{x + 50}" y="{y + 96}" width="20" height="12" rx="2" fill="#9e9e9e"/>')    # USB
    text(x + 60, y + 84, label, 10, 700, "middle", "#eee")
    a(f'<circle cx="{x + 104}" cy="{y + 84}" r="4" fill="#42a5f5"/>')                     # blue LED
    text(x + 60, y + 126, "ESP32 DevKit V1", 10.5, 700, "middle", "#555")
    # wires
    for k in range(4):
        line(x + 120, y + 30 + k * 12, x + 150, y + 30 + k * 12, ["#e53935", "#212121", "#fbc02d", "#43a047"][k], 2)
    box(x + 150, y + 18, 64, 64, "#212121", "#000", 4)              # Ra-02 breakout
    a(f'<rect x="{x + 158}" y="{y + 26}" width="48" height="48" rx="3" fill="#cfcfa0" stroke="#8d8d5a"/>')
    text(x + 182, y + 54, "Ra-02", 10, 800, "middle", "#555")
    text(x + 182, y + 96, sub, 10, 700, "middle", "#555")
    # antenna on the IPEX pigtail
    a(f'<path d="M{x + 166} {y + 30} C {x + 180} {y - 10}, {x + 220} {y - 6}, {x + 232} {y - 4}" fill="none" stroke="#757575" stroke-width="2"/>')
    a(f'<rect x="{x + 228}" y="{y - 50}" width="10" height="64" rx="5" fill="#424242"/>')
    text(x + 233, y - 56, "433 MHz", 10, 700, "middle", LORA)


a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Roboto, Arial, sans-serif">')
a('<defs><marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
  '<path d="M0 0 L10 5 L0 10 z" fill="context-stroke"/></marker></defs>')
a(f'<rect width="{W}" height="{H}" fill="#fafafa"/>')
a(f'<rect x="0" y="0" width="{W}" height="58" fill="#111"/>')
text(28, 37, "HAMLET", 24, 800, color="#fff")
text(126, 37, "elektries", 18, 300, color="#fff")
text(W / 2 + 60, 37, "LoRa pump board – DEMO on the bench · ESP32 DevKit + Ra-02 (no Wi-Fi at the pump)", 20, 500, "middle", "#fff")

# ======================================================== 1: how it talks
panel(20, 76, 1460, 330, "1 · HOW IT TALKS")
# pump side
box(40, 112, 470, 276, "#f6f8ff", "#9fa8da")
text(56, 136, "AT THE PUMP – no Wi-Fi", 13, 800, color="#3949ab")
board(60, 196, "PUMP NODE", "SX1278")
text(300, 170, "pump-node.yaml", 12, 700, color="#3949ab")
for i, s in enumerate(["relay RUN (GPIO26) + RESET (GPIO27)", "STARTER AUTO (GPIO32)", "RUN SIGNAL (GPIO33)",
                       "FLOW pulses (GPIO25)", "own failsafe: no gateway 10 min", "  → relay off; max run 6 h"]):
    text(300, 194 + i * 20, s, 12, 400, color="#333")
# gateway side
box(990, 112, 470, 276, "#f6fff8", "#a5d6a7")
text(1006, 136, "AT THE HOUSE – on Wi-Fi", 13, 800, color="#2e7d32")
board(1000, 196, "GATEWAY", "SX1278")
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
text(750, 330, "LoRa 433.175 MHz · SF9 / 125 kHz · 10 mW · AES-encrypted · rolling code", 12.5, 700, "middle", LORA)
text(750, 350, "changes go straight away · full status every 60 s · ~1–5 km (antenna height!)", 12, 400, "middle", "#666")
# HA
text(1006, 366, "Wi-Fi → Home Assistant → Hamlet Pump (sees a normal pump switch)", 12, 600, color="#2e7d32")
text(56, 366, "same relay / input / flow pins as the Wi-Fi board – same panel layout", 12, 600, color="#3949ab")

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
text(56, 646, "Also on the gateway: LoRa link, Gateway hears node / Node hears gateway (dBm), SNR, Last heard.", 11.5, 400, color="#555")
text(56, 662, "The Pump switch only shows ON once the node confirms its relay closed – a lost packet is retried.", 11.5, 400, color="#555")

# ======================================================== 3: bench wiring (node)
panel(596, 422, 884, 270, "3 · BENCH WIRING")
# Ra-02 -> DevKit (both boards)
text(616, 470, "Ra-02 → DevKit (both boards)", 12.5, 800, color=LORA)
ra = [("3.3V", "3V3", "#e53935"), ("GND", "GND", "#212121"), ("SCK", "GPIO18", "#fbc02d"), ("MISO", "GPIO19", "#43a047"),
      ("MOSI", "GPIO23", "#1e88e5"), ("NSS", "GPIO5", "#8e24aa"), ("RST", "GPIO14", "#6d4c41"), ("DIO0", "GPIO4", "#00897b")]
for k, (m, e, c) in enumerate(ra):
    y = 494 + k * 21
    text(660, y + 4, m, 12, 700, "end")
    line(668, y, 760, y, c, 3)
    text(768, y + 4, e, 12, 700)
text(616, 678, "3.3 V only – the Ra-02 is not 5 V tolerant", 11, 700, color=RED)
# pump node demo extras
X0 = 880
text(X0, 470, "Pump node only – demo stand-ins", 12.5, 800, color="#3949ab")
extras = [("GPIO32", "push button / jumper → GND", "= STARTER AUTO", GRN), ("GPIO33", "push button / jumper → GND", "= RUN SIGNAL", GRN),
          ("GPIO13", "jumper → GPIO25", "= fake water meter, 30 L/min", TEAL), ("GPIO26", "LED + 330 Ω → GND, or relay IN1", "= RELAY RUN", BLU),
          ("GPIO27", "LED + 330 Ω → GND, or relay IN2", "= RESET pulse", PUR)]
for k, (pinn, what, means, c) in enumerate(extras):
    y = 494 + k * 26
    text(X0 + 52, y + 4, pinn, 12, 700, "end", c)
    line(X0 + 58, y, X0 + 88, y, c, 3)
    text(X0 + 94, y + 4, what, 12, 600, color=c)
    text(X0 + 330, y + 4, means, 12, 700, color="#333")
text(X0, 640, "Node's blue LED: solid = relay on · off = off · fast blink = NO LINK", 11.5, 600, color="#1565c0")
text(X0, 660, "Gateway's blue LED: blinks until Wi-Fi + Home Assistant are connected", 11.5, 600, color="#1565c0")
text(X0, 680, "Fit the 433 MHz antennas BEFORE powering – transmitting without one can damage the radio.", 11.5, 700, color=RED)

# ======================================================== 4: test steps
panel(20, 708, 1460, 272, "4 · DEMO TEST")
steps = [
    "1. Flash both boards (ESPHome → Install → Plug into this computer). The gateway joins Wi-Fi; Home Assistant finds “Pump gateway”.",
    "2. Within a minute the node's LED stops blinking and Home Assistant shows LoRa link = Connected, Gateway hears node ≈ -40 dBm.",
    "3. Close STARTER AUTO (jumper to GND) → HA shows AUTO.  Hamlet Pump → Run 10 min → node's blue LED on, HA Pump switch turns ON.",
    "4. Close RUN SIGNAL → HA shows Running. Flow ~30 L/min, Water total counts up. Open it again → after 20 s Hamlet Pump: “Pump didn't start”.",
    "5. Unplug the gateway → node keeps running, after 10 min its relay drops and the LED blinks fast (NO LINK). Plug back in → it follows HA again.",
    "6. Range test: node on a power bank, walk / drive it out; watch “Gateway hears node” and “LoRa SNR” in HA on your phone. Fine down to about -120 dBm / SNR -10 dB.",
    "   Higher antenna = more range. For the real one: outdoor 433 MHz antenna on a mast at each end, gateway inside the house on Wi-Fi.",
]
for i, s in enumerate(steps):
    text(40, 762 + i * 30, s, 13, 400 if not s.startswith("   ") else 400, color="#222" if not s.startswith("   ") else "#666")
a("</svg>")

Path(__file__).with_name("demo.svg").write_text("\n".join(out), encoding="utf-8")
print("wrote demo.svg")
