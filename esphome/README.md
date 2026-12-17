# Hamlet Pump relay board (ESP32)

An ESP32 with **2 relays**, **2 dry-contact inputs** and a **water-flow pulse input**. It sits in the pump panel and lets Hamlet Pump run the pump:

| | Wired to | In Home Assistant | Map it in Hamlet Pump as |
|---|---|---|---|
| **Relay 1 – RUN** | AUTO leg of the starter (in series with the selector's AUTO contact, feeding the contactor coil) · or VFD **FWD–DCM** | `switch.<name>_pump` | **Pump switch** |
| **Relay 2 – RESET** | VFD multi-function input set to *Reset* (1 s pulse) · or spare | `button.<name>_reset_pulse` | – |
| **Input 1 – STARTER AUTO** | Volt-free: an extra NO contact block on the selector that closes on AUTO | `binary_sensor.<name>_starter_auto` | **Starter selector on AUTO** |
| **Input 2 – RUN SIGNAL** | Volt-free: contactor aux **13-14** · or the VFD running relay (RA/RC) | `binary_sensor.<name>_run_signal` | **Pump running signal** |
| **Flow pulses (GPIO25)** | Water meter pulse output (reed) · or hall-effect flow sensor | `sensor.<name>_flow` (L/min) | **Flow** |
| | | `sensor.<name>_water_total` (L) | **Water meter total** |

![Wiring](wiring.png)

## What Hamlet Pump does with the inputs

- **Selector not on AUTO:** the page says *Not in AUTO* (or *In HAND* while it runs) instead of raising false alarms. Running in HAND sends one alert, because the app can't stop or protect the pump then.
- **Pump didn't start:** the relay is on, but there's no run signal after 20 s. Usually the overload has tripped, the isolator is open or a phase is missing. It rests and retries like a dry-run, then locks out. This check is off for pressure pumps, where a VFD or pressure switch waiting is normal.
- **Running without a start:** there's a run signal, but the relay is off, for 60 s. That usually means a stuck contactor or wiring that bypasses the relay, and the app sends an alert.

Change the times under Pumps page → Installer settings → General.

## Dry-contact inputs

IN1 and IN2 take **volt-free contacts only**: a contact that just closes, with no voltage on it, wired between the input and GND.

- **Use separate contact blocks:** a spare NO block on the selector and an aux contact on the contactor. Never use a contact that also switches 230 V or 24 V in the panel.
- **VFD relay:** the CP2000's RA/RC relay is volt-free, so it goes straight to IN2 and GND. Don't connect anything from the drive's +24V or DCM to the board's inputs.
- **Cable:** use twisted pair and keep it away from motor cables. The 10 kΩ / 1 kΩ / 100 nF parts at the board stop interference from causing false switching. Keep the cable under about 20 m, all inside the panel.
- **Contact closed = ON:** the board debounces both inputs for 50 ms.

![Input filter and strip board](inputs.png)

The detail sheet ([`inputs.svg`](inputs.svg), made by `make_inputs.py`) shows the schematic for one input and a strip-board layout for all three. Every part sits between two neighbouring strips, so no track cuts are needed.

## Water flow (pulse input)

Pick the meter in the YAML's `substitutions`:

| Sensor | `litres_per_pulse` | `flow_filter` | `flow_timeout` | Wiring |
|---|---|---|---|---|
| Water meter, reed contact, 10 L/pulse | `"10"` | `50ms` | `2min` | 2 wires: SIG + GND |
| Water meter, reed contact, 1 L/pulse | `"1"` | `20ms` | `1min` | 2 wires: SIG + GND |
| YF-S201 (½"), about 450 pulses per litre | `"0.00222"` | `1ms` | `5s` | SIG, +5V, GND |
| YF-DN50 (2"), about 12 pulses per litre | `"0.0833"` | `2ms` | `10s` | SIG, +5V, GND |

- **Reed contact on a long cable:** fit a 10 kΩ resistor from SIG to 3.3 V and a 100 nF capacitor from SIG to GND at the board. Use shielded cable and earth the screen at the board end only.
- **Hall sensor powered at 5 V:** put a 10 kΩ / 20 kΩ divider on SIG so the GPIO never sees more than 3.3 V.
- **Flow** goes to 0 when no pulse arrives within `flow_timeout`. With a 10 L/pulse meter, a trickle under about 5 L/min reads 0, but it still adds to the total.
- **Water total** in litres counts up and survives reboots and power cuts. It's saved every 5 minutes, so a power cut can lose up to 5 minutes of counting. Use the board's **Set water total** box to make it match the meter dial.
- **Hamlet Pump** uses the total for *Water today* and the 14-day chart, and uses Flow on the page and the card. The Home Assistant Energy dashboard can also use the total as a water meter.
- **Calibrating a hall sensor:** fill a bucket of known size, compare it with the total and adjust `litres_per_pulse`. These sensors vary by about ±10 %.

## Safety on the board itself

These work even when Home Assistant or the Wi-Fi is down:

- After a power cut, the board always starts with the relay **off**. Hamlet Pump switches it back on within seconds if the pump should run.
- If the board loses Home Assistant for **10 minutes** while the pump is running, it switches the relay off. Change `failsafe_minutes` to adjust.
- The board never runs the pump for more than **6 hours** in one go. Change `max_run_minutes` to adjust.
- HAND and STOP on the starter keep working without the board.

## Parts

- ESP32 DevKit V1 (30- or 38-pin)
- 2-channel 5 V relay module with optocouplers (SRD-05VDC-SL-C). Use it only to switch control circuits (coils, VFD inputs), never the motor.
- Per input: a 10 kΩ pull-up to 3.3 V, a 1 kΩ series resistor and a 100 nF capacitor to GND, on a strip board with screw terminals IN1, IN2 and GND
- Water meter with a pulse output (reed), or a hall flow sensor (YF-S201 / YF-DN50), plus a 10 kΩ resistor and a 100 nF capacitor
- 5 V supply: HLK-PM05 or Mean Well IRM-05-5, on a 2 A fuse from the control supply
- A DIN-rail enclosure

The pins are set in the YAML's `substitutions`. If your relay module switches on with HIGH, set `relays_active_low: "false"`.

## Install

1. In Home Assistant, install the **ESPHome** add-on (Settings → Add-ons → ESPHome Device Builder).
2. Click **New device**, name it (e.g. `borehole-1`), choose **ESP32** and copy the encryption key it shows.
3. Click **Edit**, replace everything with [`hamlet-pump-relay.yaml`](hamlet-pump-relay.yaml), and change the `substitutions` (name, friendly name, times).
4. Open **Secrets** in the ESPHome dashboard and add the keys from [`secrets.yaml.example`](secrets.yaml.example): the site's Wi-Fi, a fallback hotspot password, `api_key` (the key from step 2) and `ota_key`.
5. Click **Install**. Choose **Plug into this computer** for the first install (USB cable to the ESP32); after that, updates go over Wi-Fi.
6. Home Assistant finds the board, so click **Configure** to add it. Then go to Hamlet Pump → **Configure** and map the entities as in the table.
7. Test it with section 4 of the wiring sheet.

**No Wi-Fi at the pump?** The board opens its own hotspot, called `<name> setup`. Connect a phone to it and pick the site's network.

## No Wi-Fi at the pump?

Use the **LoRa version** in [`lora/`](lora/README.md). A pump node in the panel talks over LoRa (433 MHz, km range) to a gateway at the house, and the gateway talks to Home Assistant. It starts as a bench demo with two ESP32 DevKits, each with an Ai-Thinker Ra-02 (433 MHz).

## Several pumps on one farm

Use one board per pump, each with its own `name` (`borehole-1`, `borehole-2`, `house-pump`), and add one Hamlet Pump per board. They can share the same secrets.

## VFD parameters (Delta CP2000; check them in the drive's manual)

| Parameter | Set to | Why |
|---|---|---|
| 00-21 | 1 | Run command from external terminals (FWD–DCM) |
| 02-05 | 5 | MI5 = fault reset (relay 2) |
| 02-13 | 1 | Relay RA/RC = running (input 2) |

To also see Hz, amps and pressure from the VFD, add the [Delta CP2000 card](https://github.com/wesselswynand2-prog/delta-cp2000-card) and its Modbus package.

The wiring sheet comes from `make_wiring.py`. Edit that file and run it to change the sheet.
