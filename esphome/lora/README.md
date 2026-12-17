# Hamlet Pump – LoRa version (no Wi-Fi at the pump) · DEMO

This version is for pumps that are too far from the house for Wi-Fi. It uses two boards:

- **Pump node** ([`pump-node.yaml`](pump-node.yaml)): sits in the pump panel. It has the relay (run + reset), the starter AUTO and run-signal inputs, and the flow pulses. It has **no Wi-Fi**.
- **Gateway** ([`gateway.yaml`](gateway.yaml)): sits at the house (or wherever there is Wi-Fi) and is **also a full pump controller** for the pump there, with the same relays, starter AUTO, run signal and flow as the node. It talks to the node over LoRa and to Home Assistant over Wi-Fi.

Both boards use the **same pins and the same panel wiring**. Home Assistant sees **two pumps** on the gateway device: the gateway's own pump ("House pump") and the node's pump ("Borehole 1"). You can rename both in `local_pump` / `remote_pump`.

![LoRa demo](demo.png)

**This is the bench demo:** two ESP32 DevKits, each with an **Ai-Thinker Ra-02** LoRa module (SX1278, 433 MHz), on the table, with buttons or jumpers standing in for the starter contacts, an LED standing in for the relay, and a jumper making fake water-meter pulses. Once the link and range check out, build the real one. It's the same firmware with the relay module and the dry-contact input board from [`../README.md`](../README.md), and the demo pulse output removed.

## Parts for the demo

- 2 × **ESP32 DevKit V1** (the same board as the Wi-Fi relay board)
- 2 × **Ai-Thinker Ra-02** (SX1278, 410–525 MHz) on a breakout board, each with a **433 MHz antenna** on the IPEX connector
- Jumper wires: 8 per board, from the Ra-02 to the DevKit
- 2 push buttons or jumper wires, 2 LEDs with 330 Ω resistors (or a 2-channel relay module), and a jumper wire
- A USB-C power bank for the range test

**Fit the antennas before you power a board.** Transmitting without an antenna can damage the radio.

## How it works

| | Direction | When |
|---|---|---|
| Starter AUTO, run signal, relay state, flow, water total, RSSI | node → gateway | at once on a change, plus all of it every 60 s |
| Run command, reset, heartbeat | gateway → node | at once on a change, plus every 60 s |

- **Radio:** 433.175 MHz, LoRa SF9 / 125 kHz, 10 dBm (10 mW). Packets are **AES-encrypted with a rolling code**, so a recorded packet can't be played back to start the pump.
- **Pump switch in Home Assistant:** it shows the **node's real relay state**. It only turns ON once the node confirms the relay closed. If a packet is lost, the command goes out again with the next update, and Hamlet Pump also retries after 30 s.
- **Node failsafe:** if the node hears nothing from the gateway for **10 minutes**, it switches the relay off and its blue LED blinks fast (**NO LINK**). It never runs longer than **6 hours** in one go.
- **Gateway failsafe:** if the gateway loses Home Assistant for 10 minutes, it stops **its own pump** and tells the node to stop. Its own pump also never runs longer than 6 hours in one go, and starts with the relay off after a power cut.
- **Diagnostics in Home Assistant:** *Borehole 1 LoRa link*, *Gateway hears Borehole 1* (dBm), *Borehole 1 hears gateway* (dBm), *Borehole 1 LoRa SNR* and *Borehole 1 last heard*.

## Install

1. **Copy the files:** in the ESPHome add-on, create two new devices (`borehole-1-lora` and `pump-gateway`). Paste in the two YAML files.
2. **Add the secrets:** add these to ESPHome's **Secrets**, using [`secrets.yaml.example`](secrets.yaml.example):
   - `lora_key`: any long phrase, the same for both boards
   - the gateway's Wi-Fi details, `api_key` and `ota_key`
3. **Flash both boards:** **Install → Plug into this computer** (USB).
   - The **node has no Wi-Fi**, so it can't update over the air. Updates go over USB, or use **Manual download** and flash it with web.esphome.io.
4. **Add the gateway:** Home Assistant finds "Pump gateway". Click **Configure** to add it.
5. **Set up Hamlet Pump:** add it **twice**, once per pump, and map the gateway's entities (all start with `pump_gateway_`):

| Hamlet Pump field | House pump (gateway's own) | Borehole 1 (over LoRa) |
|---|---|---|
| Pump switch | `switch.pump_gateway_house_pump` | `switch.pump_gateway_borehole_1` |
| Pump running signal | `binary_sensor.pump_gateway_house_pump_run_signal` | `binary_sensor.pump_gateway_borehole_1_run_signal` |
| Starter selector on AUTO | `binary_sensor.pump_gateway_house_pump_starter_auto` | `binary_sensor.pump_gateway_borehole_1_starter_auto` |
| Flow | `sensor.pump_gateway_house_pump_flow` | `sensor.pump_gateway_borehole_1_flow` |
| Water meter total | `sensor.pump_gateway_house_pump_water_total` | `sensor.pump_gateway_borehole_1_water_total` |

6. **Test:** work through the steps on the demo sheet (section 4).

## Flash in the office, install on site

You don't need the client's Home Assistant to build, flash or test the boards.

**1. ESPHome on the office PC (one time).** Install Python 3.12, then in a terminal:
```
pip install esphome
mkdir hamlet-sites && cd hamlet-sites
esphome dashboard .
```
Open **http://localhost:6052**. It's the same ESPHome dashboard as in Home Assistant. The first build downloads the ESP32 tools (a few hundred MB) once.

**2. One folder of files per site.** Copy `pump-node.yaml`, `gateway.yaml` and a `secrets.yaml` into the folder, and change the names in each file's `substitutions` (pump names, node name).
- **`lora_key`:** use a new phrase **for every farm**, so two sites can never control each other's pumps.
- **`api_key` and `ota_key`:** make them with `python -c "import secrets,base64;print(base64.b64encode(secrets.token_bytes(32)).decode())"`.
- **Client's Wi-Fi:** if you know it, put it in. If not, put in the office Wi-Fi for testing; you set the client's on site in step 5.
- **Keep the site's files together** with the project files, but **not on GitHub**, because the secrets are in them.

**3. Flash over USB.** Plug in each board, then in the dashboard go to **Install → Plug into the computer running ESPHome Dashboard** and pick the COM port.
- **No COM port shows:** install the CP210x or CH340 USB driver for the DevKit.
- **From the command line instead:** `esphome run gateway.yaml` and `esphome run pump-node.yaml`.

**4. Test in the office, without Home Assistant.** Open the gateway's web page (user `admin`, password `web_password`):
- With the office Wi-Fi in the secrets, go to **http://pump-gateway.local**.
- Otherwise the gateway opens its hotspot **"pump-gateway setup"** after about a minute. Connect your phone to it (password `ap_password`) and go to **http://192.168.4.1**.

The page shows **both pumps**: switches, starter AUTO, run signal, flow, water total, LoRa link and RSSI. Work through the demo test steps there. `esphome logs gateway.yaml` over USB shows every LoRa packet.

**5. On site.**
1. Fit the antennas, then power up both boards.
2. If the gateway can't find a known Wi-Fi, it opens **"pump-gateway setup"**. Connect your phone, and the page that pops up (or http://192.168.4.1) lets you **pick the client's Wi-Fi and enter its password**. The gateway saves it and joins.
3. In Home Assistant, go to **Settings → Devices & services**. **ESPHome: Pump gateway** is discovered. Click **Configure** and enter the site's **`api_key`**.
4. Add Hamlet Pump twice and map the entities (see Install, step 5).

**6. Later updates.**
- **Gateway:** copy the site's YAML files and secrets into the **ESPHome add-on on the client's Home Assistant**, so it updates over Wi-Fi from there. Or update it from the office dashboard when you're on the same network.
- **Pump node:** it has no Wi-Fi, so it needs **USB**. Take a laptop to the pump, or bring the node back to the office.

## Range

There's no screen, so watch **Gateway hears Borehole 1** (dBm) and **Borehole 1 LoRa SNR** in Home Assistant on your phone while someone carries the node, on a power bank, further away. The node's blue LED blinks fast when it has lost the gateway.

- **Signal strength:** SF9 still decodes down to about **-120 dBm, or an SNR of about -10 dB**.
- **Distances:** expect roughly 1–2 km with the small antennas near the ground. With an outdoor 433 MHz antenna on a mast at each end, 5 km and more with a clear line of sight. 433 MHz goes through trees and over hills a little better than 868 MHz.
- **Height matters most:** raise the antennas before you add more transmit power.
- **Faster updates:** to send updates more often, drop to SF8 (half the airtime, a bit less range). Change `spreading_factor` on **both** boards.
- **Airtime and power:** the 433 MHz band is shared and limited to 10 mW, which is why full updates go out once a minute and the power is set to 10 dBm. Check the limits that apply on site before raising it.

## Changing names, or more pumps

- **Names:** the node's `name` must match the gateway's `pump_node`, and the gateway's `name` must match the node's `gateway`.
- **More pumps:** one gateway can serve several nodes. Add a provider and a set of entities per node. The demo is set up for one node.

## Wiring the Ra-02 (both boards)

| Ra-02 breakout | ESP32 DevKit |
|---|---|
| 3.3V | 3V3 (**never 5 V**) |
| GND | GND |
| SCK | GPIO18 |
| MISO | GPIO19 |
| MOSI | GPIO23 |
| NSS | GPIO5 |
| RST | GPIO14 |
| DIO0 | GPIO4 |

## Pump pins – BOTH boards (same as the Wi-Fi relay board)

| Pin | Use |
|---|---|
| GPIO26 | Relay RUN (demo: an LED, plus the DevKit's blue LED) |
| GPIO27 | Relay RESET, 1 s pulse |
| GPIO32 | STARTER AUTO, dry contact to GND |
| GPIO33 | RUN SIGNAL, dry contact to GND |
| GPIO25 | FLOW pulses in |
| GPIO13 | Demo pulses out: put a jumper to GPIO25 for a fake 30 L/min meter. Remove it in the real one. |
| GPIO2 | Blue LED. Node: solid = relay on, off = relay off, fast blink = NO LINK. Gateway: blinks until Wi-Fi + Home Assistant are connected. |

With a relay module, keep `relays_active_low: "true"`. With only LEDs on the bench, set it to `"false"`.

## Heltec WiFi LoRa 32 V3 instead?

An earlier version for the Heltec V3 (868 MHz, with a screen) is in [`heltec-v3/`](heltec-v3/). Its gateway is a bridge only, with no pump of its own. The two versions can't talk to each other, because they use different radios and bands.

The demo sheet comes from `make_demo_sheet.py`.
