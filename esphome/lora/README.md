# Hamlet Pump – LoRa version (no Wi-Fi at the pump) · DEMO

This version is for pumps that are too far from the house for Wi-Fi. It uses two boards:

- **Pump node** ([`pump-node.yaml`](pump-node.yaml)): sits in the pump panel. It has the relay (run + reset), the starter AUTO and run-signal inputs, and the flow pulses. It has **no Wi-Fi**.
- **Gateway** ([`gateway.yaml`](gateway.yaml)): sits at the house on Wi-Fi. It talks to the node over LoRa and to Home Assistant. Hamlet Pump sees an ordinary pump switch and sensors.

![LoRa demo](demo.png)

**This is the bench demo:** two Heltec boards on the table, with buttons or jumpers standing in for the starter contacts, an LED standing in for the relay, and a jumper making fake water-meter pulses. Once the link and range check out, build the real one. It's the same firmware with the relay module and the dry-contact input board from [`../README.md`](../README.md), and the demo pulse output removed.

## Parts for the demo

- 2 × **Heltec WiFi LoRa 32 V3, 868 MHz version** (ESP32-S3 + SX1262 + OLED), each with its antenna
- 2 push buttons or jumper wires, 2 LEDs with 330 Ω resistors (or a 2-channel relay module), and a jumper wire
- A USB-C power bank for the range test

**Screw the antennas on before you power a board.** Transmitting without an antenna can damage the radio.

## How it works

| | Direction | When |
|---|---|---|
| Starter AUTO, run signal, relay state, flow, water total, RSSI | node → gateway | at once on a change, plus all of it every 60 s |
| Run command, reset, heartbeat | gateway → node | at once on a change, plus every 60 s |

- **Radio:** 868.1 MHz, LoRa SF9 / 125 kHz, 14 dBm (25 mW). Packets are **AES-encrypted with a rolling code**, so a recorded packet can't be played back to start the pump.
- **Pump switch in Home Assistant:** it shows the **node's real relay state**. It only turns ON once the node confirms the relay closed. If a packet is lost, the command goes out again with the next update, and Hamlet Pump also retries after 30 s.
- **Node failsafe:** if the node hears nothing from the gateway for **10 minutes**, it switches the relay off and shows **NO LINK**. It never runs longer than **6 hours** in one go.
- **Gateway failsafe:** if the gateway loses Home Assistant for 10 minutes, it tells the node to stop.
- **Diagnostics in Home Assistant:** *LoRa link*, *Gateway hears node* (dBm), *Node hears gateway* (dBm), *LoRa SNR* and *Last heard*.

## Install

1. **Copy the files:** in the ESPHome add-on, create two new devices (`borehole-1-lora` and `pump-gateway`). Paste in the two YAML files.
2. **Add the secrets:** add these to ESPHome's **Secrets**, using [`secrets.yaml.example`](secrets.yaml.example):
   - `lora_key`: any long phrase, the same for both boards
   - the gateway's Wi-Fi details, `api_key` and `ota_key`
3. **Flash both boards:** **Install → Plug into this computer** (USB).
   - The **node has no Wi-Fi**, so it can't update over the air. Updates go over USB, or use **Manual download** and flash it with web.esphome.io.
4. **Add the gateway:** Home Assistant finds "Pump gateway". Click **Configure** to add it.
5. **Set up Hamlet Pump:** Add integration → Hamlet Pump → Borehole, and map the gateway's entities:

| Hamlet Pump field | Entity |
|---|---|
| Pump switch | `switch.pump_gateway_pump` |
| Pump running signal | `binary_sensor.pump_gateway_run_signal` |
| Starter selector on AUTO | `binary_sensor.pump_gateway_starter_auto` |
| Flow | `sensor.pump_gateway_flow` |
| Water meter total | `sensor.pump_gateway_water_total` |

6. **Test:** work through the steps on the demo sheet (section 4).

## Range

The OLED on each board shows the last packet's age, RSSI and SNR, so you can do the range test with the node on a power bank.

- **Signal strength:** SF9 still decodes down to about **-120 dBm, or an SNR of about -10 dB**.
- **Distances:** expect roughly 1–2 km with the small antennas near the ground. With an outdoor 868 MHz antenna on a mast at each end, 5 km and more with a clear line of sight.
- **Height matters most:** raise the antennas before you add more transmit power.
- **Faster updates:** to send updates more often, drop to SF8 (half the airtime, a bit less range). Change `spreading_factor` on **both** boards.
- **Airtime limit:** the 868 MHz band allows about 1 % airtime per board, which is why full updates go out once a minute.

## Changing names, or more pumps

- **Names:** the node's `name` must match the gateway's `pump_node`, and the gateway's `name` must match the node's `gateway`.
- **More pumps:** one gateway can serve several nodes. Add a provider and a set of entities per node. The demo is set up for one node.

## Demo pins (Heltec V3 header)

| Pin | Use |
|---|---|
| GPIO5 | Relay RUN (demo: LED; the board's white LED lights too) |
| GPIO4 | Relay RESET, 1 s pulse |
| GPIO47 | STARTER AUTO, dry contact to GND |
| GPIO48 | RUN SIGNAL, dry contact to GND |
| GPIO7 | FLOW pulses in |
| GPIO6 | Demo pulses out: put a jumper to GPIO7 for a fake 30 L/min meter. Remove it in the real one. |

The demo sheet comes from `make_demo_sheet.py`.
