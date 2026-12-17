# Hamlet Pump relay board (ESP32)

An ESP32 with **2 relays** and **2 isolated inputs** that sits in the pump panel and lets Hamlet Pump run the pump:

| | Wired to | In Home Assistant | Map it in Hamlet Pump as |
|---|---|---|---|
| **Relay 1 – RUN** | AUTO leg of the starter (in series with the selector's AUTO contact, feeding the contactor coil) · or VFD **FWD–DCM** | `switch.<name>_pump` | **Pump switch** |
| **Relay 2 – RESET** | VFD multi-function input set to *Reset* (1 s pulse) · or spare | `button.<name>_reset_pulse` | – |
| **Input 1 – STARTER AUTO** | Selector switch: an extra NO contact block that closes on AUTO | `binary_sensor.<name>_starter_auto` | **Starter selector on AUTO** |
| **Input 2 – RUN SIGNAL** | Contactor aux **13-14** · or VFD running relay (RA/RC) | `binary_sensor.<name>_run_signal` | **Pump running signal** |

![Wiring](wiring.png)

## What Hamlet Pump does with the inputs

- **Selector not on AUTO:** the page says *Not in AUTO* (or *In HAND* while it runs) instead of raising false alarms. Running in HAND sends one alert, because the app can't stop or protect the pump then.
- **Pump didn't start:** the relay is on, but there's no run signal after 20 s. Usually the overload has tripped, the isolator is open or a phase is missing. It rests and retries like a dry-run, then locks out. This check is off for pressure pumps, where a VFD or pressure switch waiting is normal.
- **Running without a start:** there's a run signal, but the relay is off, for 60 s. That usually means a stuck contactor or wiring that bypasses the relay, and the app sends an alert.

Change the times under Pumps page → Installer settings → General.

## Safety on the board itself

These work even when Home Assistant or the Wi-Fi is down:

- After a power cut, the board always starts with the relay **off**. Hamlet Pump switches it back on within seconds if the pump should run.
- If the board loses Home Assistant for **10 minutes** while the pump is running, it switches the relay off. Change `failsafe_minutes` to adjust.
- The board never runs the pump for more than **6 hours** in one go. Change `max_run_minutes` to adjust.
- HAND and STOP on the starter keep working without the board.

## Parts

- ESP32 DevKit V1 (30- or 38-pin)
- 2-channel 5 V relay module with optocouplers (SRD-05VDC-SL-C). Use it only to switch control circuits (coils, VFD inputs), never the motor.
- 2-channel PC817 opto input module. Use the **230 V AC** type for starter contacts and the **24 V DC** type for VFD terminals.
- 5 V supply: HLK-PM05 or Mean Well IRM-05-5, on a 2 A fuse from the control supply
- A DIN-rail enclosure

The pins are set in the YAML's `substitutions`. If your relay module switches on with HIGH, set `relays_active_low: "false"`.

## Install

1. In Home Assistant, install the **ESPHome** add-on (Settings → Add-ons → ESPHome Device Builder).
2. Click **New device**, name it (e.g. `borehole-1`), choose **ESP32** and copy the encryption key it shows.
3. Click **Edit**, replace everything with [`hamlet-pump-relay.yaml`](hamlet-pump-relay.yaml), and change the `substitutions` (name, friendly name, times).
4. Open **Secrets** in the ESPHome dashboard and add the keys from [`secrets.yaml.example`](secrets.yaml.example): the site's Wi-Fi, a fallback hotspot password, `api_key` (the key from step 2) and `ota_key`.
5. Click **Install**. Choose **Plug into this computer** for the first install (USB cable to the ESP32); after that, updates go over Wi-Fi.
6. Home Assistant finds the board, so click **Configure** to add it. Then go to Hamlet Pump → **Configure** and map the three entities as in the table.
7. Test it with section 4 of the wiring sheet.

**No Wi-Fi at the pump?** The board opens its own hotspot, called `<name> setup`. Connect a phone to it and pick the site's network.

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
