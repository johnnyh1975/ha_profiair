# Compatibility

Which profi-air units work, how well they are confirmed, and how the integration tells them apart.

## HTTP XML (profi-air touch)

| Device | Protocol | Status |
|---|---|---|
| **profi-air 400 touch** | HTTP XML | ✅ Full support |
| **profi-air 250 touch** | HTTP XML | ✅ Full support |
| profi-air with external sensors (Artikelnr. 78300831/78300832) | HTTP XML | ✅ External sensor entities included |
| Older profi-air models (classic firmware) | HTTP XML | ✅ Core entities via capability discovery |

## Modbus TCP (profi-air flex / flat) — new in v2.0.0

| Device | Protocol | Status |
|---|---|---|
| **profi-air 360 flex** | Modbus TCP | ✅ Confirmed reading correctly on real hardware |
| **profi-air 130 flat** | Modbus TCP | ✅ Register map confirmed on real hardware |
| **profi-air 250 flex** | Modbus TCP | ⚙️ Built from the official Modbus documentation; hardware feedback welcome |
| **profi-air 180 flat** | Modbus TCP | ⚙️ Built from the official Modbus documentation; hardware feedback welcome |

The flex/flat side was implemented from the official Fränkische Modbus TCP/IP documentation. The touch side is validated against a real 400 touch; the 360 flex and 130 flat are now confirmed on real hardware, and the 250 flex and 180 flat still rely on the documentation. Feedback from owners of those two is what drives them toward full validation — reports on GitHub, even just confirming that temperatures and fan levels read correctly, are very welcome.

## REST/JSON (profi-air 140 / 200 lite) — experimental

| Model | Protocol | Status |
|---|---|---|
| **profi-air 140 lite / 200 lite** | REST/JSON (Innova WLAN module) | 🧪 Experimental — derived from the manufacturer app, **not yet confirmed on real hardware** |

The lite units are a separate protocol family: no Modbus, no fan-level data. The integration offers on/off, the ventilation function (Auto, Night, Min, Max), room temperature, humidity, air quality and alarms. Airflow, fan speed, filter and bypass values are not available over this interface. See [docs/lite-rest.md](lite-rest.md) for what is known, what is not, and how to help validate it.

The integration detects the protocol automatically: it tries HTTP first (touch), then the lite REST interface, then Modbus (flex/flat). No manual protocol selection needed.

For touch devices, entity capabilities are discovered from the XML response — entities your firmware does not provide are not created. For flex/flat, optional sensors (VOC, humidity, CO₂, room temperature) are enabled only when hardware is detected at first poll.

## Known firmware behaviour


**Bypass reverts `manual_open` automatically**
The firmware treats `manual_open` as a temporary state and reverts to `Auto` within seconds. This is intentional. The summer cooling automation is designed around this: it controls fan level (stable) and relies on the firmware Auto logic for bypass, with thresholds set to their minimum values.

**Operating hours and clock drift**
The device has no NTP access (the integration can set the clock from Home Assistant if you enable *Set device clock*, see Options). Clock drift accumulates over the device lifetime (typical 10–20% fast over 10+ years). Operating hours are accurate relative to each other and for per-level comparison; absolute values may be inflated. The maintenance alert fires on the device's own counter, which is internally consistent.

**Party mode**
Party mode activates Stufe 4 for a device-side timer. The fan entity correctly reports preset_mode `level_4` during party mode. The `kwl_sommer_kuehlung_aktiv` helper reads `on` during party mode, which is correct.
