# User guide

Setup, daily use and maintenance of the integration. Installation is in the [README](../README.md#installation). Entity lists and options are in the [reference](REFERENCE.md); which devices work is in [Compatibility](COMPATIBILITY.md).

## Contents

- [What you get](#what-you-get)
- [Requirements](#requirements)
- [First-time setup](#first-time-setup)
- [Day one — immediate features](#day-one--immediate-features)
- [Week one — baselines establish](#week-one--baselines-establish)
- [First winter — full diagnostics activate](#first-winter--full-diagnostics-activate)
- [Summer night cooling automation](#summer-night-cooling-automation)
- [Example dashboard](#example-dashboard)
- [After filter replacement](#after-filter-replacement)
- [Firmware bypass settings](#firmware-bypass-settings)
- [Energy dashboard](#energy-dashboard)
- [Troubleshooting](#troubleshooting)

## What you get

Fränkische profi-air units are excellent ventilators with built-in schedules and a local interface. What they lack is any awareness of the outside world — weather, indoor temperature trends, season changes, or their own performance over time.

This integration adds that layer entirely within Home Assistant, with no cloud and no firmware changes.

### All devices (touch + flex/flat)

| | Without this integration | With this integration |
|---|---|---|
| **Dashboard** | Device touchscreen only | Full HA control and monitoring |
| **Heat recovery** | No feedback | Real-time efficiency η, frost-risk detection |
| **Bypass diagnostics** | No feedback | Bypass leaking detection, summer bypass recommendation |
| **Motor diagnostics** | No feedback | RPM asymmetry detection with direction check |
| **Filter** | Display alarm only | Remaining days sensor, configurable interval, HA notification before alarm |
| **Temperatures** | Device screen only | All four air temperatures as HA sensors |
| **Summer cooling** | Manual bypass toggle | Night-cooling result tracking (K cooled, efficiency, automation health) — works on any model; you supply the trigger automation |
| **Self-learning** | None | Analytics engine: RPM baselines, efficiency baselines, bypass episode tracking, window-based night cooling metrics |
| **Maintenance alerts** | Display alarm when overdue | Early warning days before, plus bypass hunting, motor anomaly, efficiency baseline |

### touch (profi-air 250/400 touch) — additional

| | Without this integration | With this integration |
|---|---|---|
| **Energy tracking** | None | Cumulative kWh per level in HA Energy Dashboard |
| **Power monitoring** | None | Continuous watt estimate from motor RPM — EC motor model P = P_base + k × (RPM/RPM_ref)³ |

### flex/flat (profi-air 250/360 flex, 180/130 flat) — additional

| | Without this integration | With this integration |
|---|---|---|
| **Operating mode** | Device menu only | Mode selection from HA (Manual, Demand, Weekly, Away, Summer, Night, Fireplace) |
| **Alarm monitoring** | Device display only | E1–E15 alarm text as HA sensor, binary `alarm_active`, clear button |
| **Optional sensors** | Device screen only | VOC, relative humidity, CO₂ (when hardware present) — the 130 flat has no room-temperature sensor, so that value is shown as unavailable |
| **Power (current)** | None | Live power draw of the active fan level, shown as an attribute on the fan entity (uses per-level watt values; measured defaults ship for the 130 flat) |
| **Energy tracking** | None | Estimated cumulative kWh per level + total for the HA Energy Dashboard — flex/flat report no per-level hours over Modbus, so the integration counts level time itself (poll-based estimate); disabled by default, marked "(estimated)" |
| **Fan level control** | Device touchscreen | HA control via the fan entity (level 1–4) |

Everything runs locally. No cloud, no subscription, no external services.

## Requirements

- Home Assistant 2026.3 or newer
- profi-air device reachable on your local network at a static IP
- **Touch devices:** Installer credentials optional (factory default: `install` / `konfig12`). Without credentials the installer area (`install.htm`: temperature corrections, airflow per level) stays locked, but all sensors are active **and the integration can still write** fan level, bypass mode, party timer and bypass thresholds through the device's open interface (`stufe.cgi` / `setup.htm`), which needs no login. There is no true read-only mode for touch devices.
- **Flex/flat devices:** No credentials required. Modbus TCP port 502 must be reachable.

---

## First-time setup

Go to **Settings → Devices & Services → Add Integration**, search for **KWL Fränkische Rohrwerke**.

**Step 1 — IP address**
Enter the local IP of your KWL (e.g. `192.0.2.10`). The integration probes automatically: HTTP first (touch), then REST (140/200 lite), then Modbus (flex/flat).

---

### Touch path (profi-air 250/400 touch)

**Step 2 — Installer access**
A menu appears with two options:

- **Enter credentials** — additionally unlocks the installer area (`install.htm`): temperature corrections and airflow per level. Factory defaults: `install` / `konfig12`. Change this password on the device if you have not already done so.
- **Skip (no installer area)** — all sensor data is available and the installer-area controls do not work. Fan level, party timer, bypass mode and bypass thresholds still **write to the device** (`stufe.cgi` / `setup.htm` need no login). If you want no writes at all, leave those entities unused or disable them in Home Assistant.

**Step 3 — Power reference values**
These determine the accuracy of the Energy Dashboard and anchor the real-time power calculation. The 400 touch defaults are **measured values** (clamp meter, four levels). The 250 touch defaults are estimates — measure your own installation for accuracy.

| | profi-air 250 touch | profi-air 400 touch |
|---|---|---|
| Stufe 1 – Feuchteschutz | 4 W | **11 W** |
| Stufe 2 – Reduziert | 8 W | **17.5 W** |
| Stufe 3 – Nennlüftung | 23 W | **43.5 W** |
| Stufe 4 – Intensivlüftung | 45 W | **80 W** |

All four values are individually configurable. Stufe 4 is the primary anchor — the integration derives real-time power at all other speeds from it using the EC motor model (see below).

**After setup — set your device model**
Settings → Devices & Services → KWL → Configure → select your model. This activates model-appropriate defaults and enables model-specific airflow estimation.

---

### lite path (profi-air 140/200 lite, experimental)

The unit's WLAN module must be on your home network (not only in its own hotspot). Enter its IP address; the integration reads the name, serial number and firmware and shows a confirmation screen. No credentials and no power values are needed. Details and limits: [docs/lite-rest.md](lite-rest.md).

### Flex/flat path (profi-air 250/360 flex, 180 flat)

**Step 2 — Confirm device**
The integration reads the unit type, firmware version, and fan switch position from the device. A confirmation screen shows the detected model. Press **Submit** to create the entry.

No credentials required. No power values are entered during setup. For the **130 flat**, measured defaults ship with the integration (16 / 21 / 33 / 44 W, contributed by a community member with a plug-in energy meter). For the other flex/flat models no measured values exist yet — add your own in **Options** once you have metered your installation, and please share them so they can become defaults for everyone.

## Day one — immediate features

These work from the first poll, no learning required.

### Live sensor data

Every value from `status.xml` is exposed: all four air temperatures, motor RPM and voltage for both fans, bypass state, current fan level, filter remaining days, party timer, and operating hours per level.

### Real-time power from motor RPM — EC motor model

`power_current` is computed continuously from the actual motor RPM using a two-parameter EC motor model:

```
P = P_base + k × (RPM / RPM_ref)³
```

`P_base` (~9 W) is the fixed overhead of the EC motor's control electronics and minimum field excitation — present at any fan speed. `k` is the aerodynamic component that follows the cubic fan law. Both parameters are derived automatically via least-squares from your four configured watt values and the measured RPM ratios.

For the 400 touch with measured values 11 / 17.5 / 43.5 / 80 W:
**P = 8.93 + 71.71 × (RPM / 2538)³** — R² = 0.9989, max residual 1.5 W.

This model is significantly more accurate than a pure P ∝ n³ law, which would underestimate Stufe 1 by 72% (giving 3 W instead of the measured 11 W). The base overhead is why EC motors draw disproportionately more power at low speeds than the simple cubic law predicts. The sensor updates every poll and correctly tracks ramp-ups, party mode, and intermediate speeds.

### Heat recovery efficiency

`waermerueckgewinnungsgrad` shows supply-side η in real time, gated to temperature deltas ≥ 3K (below which sensor noise dominates). At 87–88% rated efficiency, summer values of 40–65% are completely normal when the bypass is open — the integration correctly suppresses misleading values in that regime.

`rueckgewonnene_waermeleistung` estimates recovered heat watts using RPM-based airflow (Q ∝ RPM, anchored to the vendor's Bezugs-Volumenstrom).

### Bypass hunting detection

`binary_sensor.bypass_hunting` activates immediately. It watches the bypass for rapid open/closed cycling — more than 5 transitions in 60 minutes, or average open episode duration below 15 minutes. The device firmware has no awareness of actuator cycling frequency; this integration surfaces it.

### Night cooling result tracking

`night_cooling_last_k` measures the actual T_abluft drop (K) within the fixed 22:00–07:00 window, with `night_cooling_7d_avg_k` as the rolling weekly trend. The measurement is window-based rather than session-based — short device-internal reverts (the unit drops back from Stufe 4 after ~2h and the automation corrects within seconds) no longer fragment a single cooling night into multiple sub-threshold pieces.

A night only counts as a cooling success if Stufe 4 was active at least once during the window — natural overnight cooling with zero fan activity never registers as a result, regardless of how much the temperature happened to drop on its own.

Three additional metrics go beyond a raw delta:

- **`night_cooling_7d_avg_efficiency`** (K/h) — separates genuine cooling effectiveness from long runtime with a weak result. A short, efficient night and a long, weak one can show the same delta; efficiency tells them apart.
- **`night_cooling_inactive_nights_7d`** — count of nights in the last 7 days with zero Stufe-4 activity at all. Direct visibility into automation health, independent of weather or temperature outcome.
- **`night_cooling_7d_avg_active_minutes`** — average active runtime across all nights, including inactive ones. An early warning for automation problems before they show up in the K-value.

Detail values for the most recent event — active minutes, bypass-open percentage during the active window, and average thermal potential (T_abluft − T_aussenluft while cooling) — are exposed as attributes on `night_cooling_last_k` rather than separate sensors, since only the latest value matters for these and the Recorder does not track attribute history anyway.

### Maintenance alerts (Repair Issues)

Active notifications appear in the HA Repairs panel:
- Filter replacement due (device-reported via `filter0`)
- Annual maintenance due (8760 cumulative operating hours)
- Bypass leakage — heating mode (delta ≥ 5K) and summer mode (2–5K, bypass explicitly closed)
- Motor asymmetry — >22% RPM deviation or reversed direction (exhaust faster than supply)

## Week one — baselines establish

The `analytics_maturity` sensor shows 0–100% readiness. After approximately 4–8 hours of operation at each fan level, summer RPM baselines reach their minimum sample count (500 readings). Once established, these analytics become active:

**`rpm_anomaly`** — fires when abluft RPM drops more than 3 standard deviations below the established baseline for the current level and season. Detects motor bearing wear. Unlike the hard-threshold asymmetry check, this alert is calibrated to your specific device's normal behaviour and adjusted for seasonal air density variation.

**`ratio_anomaly`** — fires when the Zuluft/Abluft RPM ratio deviates from its baseline by more than 3σ. Your device structurally runs supply ~20% faster than exhaust. A shift indicates asymmetric degradation on one side.

**`fan_law_max_deviation`** — maximum residual between your configured watt values and the two-parameter EC motor model prediction at the same RPMs, expressed as a percentage of P_Stufe4. For the 400 touch with measured values this reads ~1.9% (1.5 W max residual). Values above 5% trigger `fan_law_anomaly` and indicate either a measurement inconsistency or a motor anomaly. Note: a pure P ∝ n³ check would show 256% deviation at Stufe 1 on a perfectly healthy motor — that is why this integration uses the EC motor model instead.

**`spi_stufe4`** — Specific Power Input at Stufe 4 in W/(m³/h). Record this value when you first set up. An increase of 15% or more on a re-measurement after months of operation is a direct signal that the motor draws more power for the same airflow — bearing wear or increased system resistance.

---

## First winter — full diagnostics activate

These require the bypass to be closed, a minimum indoor-outdoor delta of 5–8K, and sufficient gated readings accumulated during the heating season.

**`hre_abluftseite`** (ε_exhaust) — exhaust-side heat recovery efficiency. Measures how much heat the HRE extracted from the exhaust stream. Independent of the supply-side η, it characterises the exhaust half of the heat exchanger separately. Vendor rated: 87–88%.

**`energy_balance_ratio`** — ratio of (T_abluft − T_fortluft) to (T_zuluft − T_aussenluft). In balanced flow this equals the Zuluft/Abluft RPM ratio (~1.20 for a typical installation). Deviation indicates sensor drift or asymmetric HRE fouling, and reveals which side is affected.

**`wrg_unter_referenzwert`** — fires when η drops 8 percentage points below its established seasonal mean. In winter, a sustained drop below ~75% on a clean device indicates filter restriction or HRE fouling.

## Summer night cooling automation

The integration ships with a validated two-part automation pair for automatic summer night pre-cooling.

### What it does
- Activates Stufe 4 between 22:00 and 07:00 when outdoor air is cooler than indoor by at least 3K (configurable)
- Guards on dew point — prevents humid summer nights from increasing indoor humidity
- Gates on `binary_sensor.kwl_sommertag`: either tomorrow's DWD forecast ≥ 25°C **or** indoor temperature already ≥ 24°C (captures warm-building nights independent of forecast)
- Resets to Stufe 1 or 2 at sunrise/07:00 based on presence
- Corrects firmware fan-level resets during the day without waiting for 22:00

### Prerequisites

Create two binary sensor helpers (Settings → Helpers → Template → Binary sensor):

**`kwl_sommer_kuehlung_aktiv`**
```
{{ is_state_attr('fan.profi_air_400', 'preset_mode', 'level_4') }}
```

**`kwl_sommertag`**
```
{% set schwelle = states('input_number.kwl_bypass_hitze_schwelle') | float(25) %}
{% set morgen   = states('sensor.dwd_tagesmax_temperatur_morgen') | float(0) %}
{% set abluft   = states('sensor.kwl_fraenkische_rohrwerke_abluft_temperatur') | float(0) %}
{{ morgen > schwelle or abluft >= 24 }}
```

Create these `input_number` helpers:

| Helper | Value | Purpose |
|---|---|---|
| `kwl_bypass_delta_schwelle` | 3.0 | Outdoor must be this many K cooler than indoor to activate |
| `kwl_bypass_delta_aus_schwelle` | 1.0 | Close threshold — gives 2K hysteresis |
| `kwl_komfort_min_temperatur` | your preference | Minimum indoor T_abluft for cooling to activate |
| `kwl_bypass_hitze_schwelle` | 25.0 | DWD forecast threshold for Sommertag |

### Firmware bypass settings (required)

Set both bypass Auto thresholds to minimum via the integration's number entities or the device web UI:
- **Bypass Außenluft-Schwelle** → **13°C**
- **Bypass Abluft-Schwelle** → **18°C**

This prevents the device firmware from fighting the HA automation during the night cooling window.

### Automation YAML

The automation is yours to build — the integration deliberately does not ship
one, because the right trigger conditions depend on your climate, your helpers
and your comfort preferences. The conditions described above are what a working
setup needs: the fixed 22:00–07:00 window, a ≥3 K outdoor advantage, a dew-point
guard, and the `kwl_sommertag` gate. Set `fan.<your_model>` to preset_mode
`level_4` when they are all met, and back to `level_1`/`level_2` at 07:00.

What the integration *does* give you is the feedback loop: `night_cooling_last_k`
tells you whether your automation actually cooled anything, and
`night_cooling_inactive_nights_7d` catches it silently failing.

## Example dashboard

A starting-point Lovelace dashboard. Paste into a new manual dashboard
(**Settings → Dashboards → Add → Edit → Raw configuration editor**) and adjust
the entity IDs to match your model slug.

```yaml
title: KWL
views:
  - title: Lüftung
    cards:
      - type: entities
        title: Steuerung
        entities:
          - entity: fan.profi_air_400
          - entity: select.profi_air_400_bypass_select
          - entity: sensor.profi_air_400_current_level_text
            name: Aktuelle Stufe
          - entity: sensor.profi_air_400_party_timer
            name: Party-Timer

      - type: entities
        title: Temperaturen
        entities:
          - entity: sensor.profi_air_400_temp_abluft
            name: Abluft
          - entity: sensor.profi_air_400_temp_zuluft
            name: Zuluft
          - entity: sensor.profi_air_400_temp_aussenluft
            name: Außenluft
          - entity: sensor.profi_air_400_temp_fortluft
            name: Fortluft

      - type: history-graph
        title: Temperaturverlauf
        hours_to_show: 24
        entities:
          - sensor.profi_air_400_temp_abluft
          - sensor.profi_air_400_temp_aussenluft

      - type: entities
        title: Energie & Wartung
        entities:
          - entity: sensor.profi_air_400_power_current
            name: Aktuelle Leistung
          - entity: sensor.profi_air_400_energy_total
            name: Energie gesamt
          - entity: sensor.profi_air_400_filter_residual_days
            name: Filter Restlaufzeit
          - entity: binary_sensor.profi_air_400_filter_ok
            name: Filterstatus

      - type: entities
        title: Nachtkühlung (Analyse — Entitäten ggf. erst aktivieren)
        entities:
          - entity: sensor.profi_air_400_night_cooling_last_k
            name: Letzter Kühlerfolg
          - entity: sensor.profi_air_400_night_cooling_7d_avg_k
            name: Ø 7 Tage
          - entity: sensor.profi_air_400_night_cooling_inactive_nights_7d
            name: Inaktive Nächte (7 Tage)
```

## After filter replacement

Motor RPM will shift slightly after filter replacement as the system runs against lower resistance. The analytics engine will detect this as an anomaly until it recalibrates.

After every filter replacement:
1. Press `button.kwl_analytics_baselines_zurucksetzen` to clear all learned baselines
2. Confirm the filter reset on the device (`button.kwl_filterfehler_bestatigen` or device touchscreen)
3. The analytics engine rebuilds baselines over the next 4–8 operating hours

The new baselines reflect your clean-filter state and provide a fresh reference for future degradation detection.

## Firmware bypass settings

The bypass has two configurable firmware thresholds in the installer section:

**For summer cooling automation users:** set both to minimum to give HA full control:
- Außenluft-Schwelle → **13°C**
- Abluft-Schwelle → **18°C**

**For users without automation:** consider raising slightly above factory defaults (15°C / 20°C) to add hysteresis. Bypass hunting at marginal temperatures accelerates actuator wear.

## Energy dashboard

1. Settings → Dashboards → Energy → Add Consumption
2. Add `sensor.<your_model>_energy_total` as a single source — this is the
   simplest setup and gives you one combined entry.
   (If you want the breakdown, add `energy_level_1` … `_4` individually instead.)

Entity IDs follow the `{model_slug}_{key}` scheme, e.g.
`sensor.profi_air_400_energy_total`.

The kWh values are calculated from operating hours × configured watt values.
Measure actual power at each level for best accuracy. On flex/flat units the
energy sensors are marked "(estimated)" — those devices report no per-level
hours over Modbus, so the integration counts level time itself.

## Troubleshooting

**Integration shows unavailable (touch)**
Verify `http://YOUR_KWL_IP/status.xml` returns XML data. Check network routing if the KWL is on a different subnet.

**Integration shows unavailable (flex/flat)**
Verify Modbus TCP port 502 is reachable: `nc -zv YOUR_KWL_IP 502` or a Modbus scanner. Some installations require the UVC controller to have Modbus access explicitly enabled in its configuration.

**Unknown device type error during setup (flex)**
The integration read a Modbus unit type code it does not recognise. Currently supported: code 11 (250 flex), code 15 (360 flex), code 4 (180 flat), code 27 (130 flat). Note the code and the raw System-ID shown in the error and open an issue — new unit types can be added quickly.

**Installer credentials rejected**
Try factory defaults `install` / `konfig12`. If they fail, retrieve the current password from `.storage/core.config_entries` in your HA config directory.

**Bypass hunting persists after firmware threshold change**
The outdoor temperature is oscillating around the control threshold. Increase both thresholds by 2–3°C. Alternatively check the bypass actuator for mechanical stiffness or the temperature sensor for calibration drift.

**Night cooling automation does not activate**
Check `binary_sensor.kwl_sommertag` — if off, tomorrow's DWD forecast is below your threshold and indoor temperature is below 24°C. Also verify the dew point condition: `sensor.kwl_taupunkt_aussen` must be below `sensor.kwl_taupunkt_innen`.

**`analytics_maturity` low after days of operation**
Summer RPM baselines establish after ~4h each. Winter baselines require actual heating season conditions. 100% maturity is only reachable after the first complete winter. All alerts from unestablished baselines are suppressed automatically.

**Entity names are in German on an English HA**
Entity IDs are frozen at first registration per HA convention. New installations on English HA will receive English IDs from the start. Existing installations keep their German IDs — renaming them would break automations and dashboards.
