# Reference

Entities, options and limits. For setup and daily use see the [user guide](USER_GUIDE.md).

## All entities

> **New here? Which entities should I enable?**
> The integration ships ~36 diagnostic entities disabled by default to avoid
> overwhelming the entity list. Here's what's worth enabling, and when:
>
> | Enable this | When | Why |
> |---|---|---|
> | `energy_total` | Right away | One entry for the HA Energy Dashboard instead of four per-level sensors |
> | `night_cooling_last_k` + `night_cooling_7d_avg_k` | If you use summer night cooling | See whether cooling actually works and by how much |
> | `night_cooling_inactive_nights_7d` | If you use summer night cooling | Catches a silently broken automation early |
> | `filter_clogging_suspected` | After ~2–4 weeks | Self-calibrating clog warning, ahead of the time-based interval |
> | `rpm_anomaly`, `motor_asymmetry_trend` | After ~2–4 weeks | Early bearing-wear detection once baselines mature |
> | `bypass_pendeln` | Right away | Actuator-wear warning, no baseline needed |
> | `filter_rpm_drift_pct` | flex/flat only, right away | Filter clog indicator from commissioning reference RPM |
> | `eps_exhaust`, `energy_balance_ratio`, `wrg_unter_referenzwert` | First winter | Only meaningful once heating-season baselines exist |
> | `analytics_maturity` | Right away | Shows how far the self-learning baselines have progressed (enable the others once this is past ~30%) |
>
> Everything not listed here is fine to leave disabled unless you have a
> specific reason — the digital-input and per-event detail entities only
> matter for special hardware or are exposed as attributes elsewhere.

### Sensors — always active

| Key | Description |
|---|---|
| `temp_abluft` | Extract air temperature |
| `temp_zuluft` | Supply air temperature |
| `temp_aussenluft` | Outdoor intake temperature |
| `temp_fortluft` | Exhaust air temperature |
| `motor_zuluft_rpm` | Supply fan RPM |
| `motor_abluft_rpm` | Exhaust fan RPM |
| `motor_zuluft_volt` | Supply motor voltage setpoint |
| `motor_abluft_volt` | Exhaust motor voltage setpoint |
| `bypass_status` | Bypass state string |
| `current_level_text` | Current fan level |
| `party_timer` | Party mode remaining (min) |
| `system_message` | Device status string |
| `heat_recovery_efficiency` | Supply-side η (%) — gated δ ≥ 3K |
| `heat_recovery_watts` | Recovered heat estimate (W) — RPM-based |
| `power_current` | Real-time power from RPM (W) |
| `energy_level_1` through `_4` | Cumulative energy per level (kWh) |
| `energy_total` | Cumulative energy across all levels (kWh) — for the Energy Dashboard |
| `hours_level_1` through `_4` | Operating hours per level (h) |
| `hours_frost` | Frost protection hours (h) |
| `filter_total_days` | Filter total interval (days) |
| `filter_residual_days` | Filter remaining days |

### Sensors — analytics (diagnostic, disabled by default)

| Key | Active from | Description |
|---|---|---|
| `analytics_maturity` | Day 1 | Baseline readiness 0–100% |
| `analytics_season` | Day 1 | Current season (summer/winter) |
| `bypass_open_pct` | Day 1 | % time bypass open (cumulative) |
| `bypass_avg_open_min` | Day 1 | Avg open episode duration (min) |
| `bypass_transitions_1h` | Day 1 | Transitions in last 60 min |
| `night_cooling_last_k` | Day 1 | Last cooling result, 22:00–07:00 window (K). Attributes: active minutes, bypass-open %, thermal potential |
| `night_cooling_7d_avg_k` | Day 1 | 7-day average cooling result (K) |
| `night_cooling_7d_avg_efficiency` | Day 1 | 7-day average efficiency (K/h) |
| `night_cooling_inactive_nights_7d` | Day 1 | Nights with zero Stufe-4 activity in last 7 days |
| `night_cooling_7d_avg_active_minutes` | Day 1 | Average active runtime across all nights (incl. inactive) |
| `rpm_ratio` | Week 1 | Current Zu/Ab RPM ratio |
| `fan_law_max_deviation` | Week 1 | Max watt vs fan law deviation (%) |
| `spi_stufe4` | Week 1 | Specific Power Input Stufe 4 (W/m³/h) |
| `eps_exhaust` | Winter | Exhaust-side HRE efficiency ε (%) |
| `energy_balance_ratio` | Winter | Four-sensor energy balance ratio |

### Binary sensors — always active

| Key | Fires when |
|---|---|
| `filter_ok` | Filter needs replacement |
| `frost_risk` | T_aussen < −5°C and T_zuluft < 5°C |
| `bypass_leaking` | Fortluft tracks Aussenluft despite bypass closed |
| `motor_asymmetry` | >22% RPM deviation or reversed direction |
| `bypass_recommended` | Outdoor ≥ 3K cooler than indoor, T_ab > 22°C, T_au > 10°C |

### Binary sensors — analytics (diagnostic, disabled by default)

| Key | Active from | Fires when |
|---|---|---|
| `bypass_hunting` | Day 1 | >5 transitions/hour or avg open episode <15 min |
| `rpm_anomaly` | Week 1 | Abluft RPM >3σ below level+season baseline |
| `ratio_anomaly` | Week 1 | Zu/Ab ratio >3σ from baseline |
| `eta_below_baseline` | Winter | η drops ≥8pp below seasonal baseline mean |
| `fan_law_anomaly` | Week 1 | Any level >15% deviation from fan law prediction |

### Controls

| Entity | Description |
|---|---|
| `fan.profi_air_400` | Fan level 1–4 |
| `select.profi_air_400_bypass_select` | `automatic` / `manual_open` / `manual_closed` (displayed localised) |
| `number.profi_air_400_bypass_threshold_aul` | Bypass Auto threshold — outdoor (°C) |
| `number.profi_air_400_bypass_threshold_abl` | Bypass Auto threshold — extract (°C) |
| `number.profi_air_400_korrektur_*` | Temperature sensor offsets |
| `number.profi_air_400_party_timer` | Party mode duration |
| `button.profi_air_400_filter_reset` | Confirm filter replacement on device |
| `button.profi_air_400_analytics_reset` | Reset all learned baselines |
| `button.profi_air_400_sensor_toggle` | Toggle external sensors |

> Entity IDs follow the `{model_slug}_{key}` scheme — for a 250 touch they read
> `fan.profi_air_250` etc. Your actual IDs may differ if the entities were
> first registered under an older naming scheme; check **Settings → Devices →
> profi-air** for the exact IDs on your system.

## Flex / flat entities (v2.0.0)

These entities are created for profi-air flex and flat devices only. All entities from the **Binary sensors — always active** section above (frost_risk, bypass_leaking, motor_asymmetry, bypass_recommended) are also available on flex/flat devices.

### Sensors

| Key | Description | Optional |
|---|---|---|
| `current_mode_text` | Active operating mode | — |
| `alarm_text` | Active alarm text (E1–E15) or empty | — |
| `temp_abluft / zuluft / aussenluft / fortluft` | Air temperatures T1–T4 | — |
| `motor_abluft_rpm_flex` | Extract fan RPM | — |
| `motor_zuluft_rpm_flex` | Supply fan RPM | — |
| `bypass_status` | Bypass state (Auto: Zu / Offen / Bewegt) | — |
| `filter_residual_days` | Days remaining until filter service | — |
| `filter_total_days` | Configured filter service interval | — |
| `heat_recovery_efficiency` | Supply-side η, gated to ΔT ≥ 3 K | — |
| `preheater_duty_pct` | Pre-heater duty cycle % | — |
| `hours_total` | Total operating hours | — |
| `bypass_tmin / bypass_tmax` | Bypass temperature thresholds from device | — |
| `temp_room` | Room temperature via wireless remote (T5) | ✅ if remote installed |
| `voc_ppm` | VOC concentration | ✅ if sensor installed |
| `rh_percent` | Relative humidity | ✅ if sensor installed |
| `co2_ppm` | CO₂ concentration | ✅ if sensor installed |

### Binary sensors (flex-only)

| Key | Fires when |
|---|---|
| `alarm_active` | Any alarm code E1–E15 is active |

### Controls

| Entity | Description |
|---|---|
| `select.operating_mode` | Mode: Manual / Demand / Weekly / Away / Summer / Night / Fireplace |
| `number.filter_total_days_flex` | Filter service interval (30–360 days) |
| `button.filter_reset_flex` | Confirm filter replacement on device |
| `button.alarm_clear` | Clear active alarm |

### Polling

Operative data (temperatures, RPM, level, mode, alarm) is read every poll cycle (default 30 s). Quasi-static data (filter days, bypass thresholds, operating hours) is read every 10 cycles (~5 min). All write operations trigger an immediate refresh.

## Options and calibration

Settings → Devices & Services → KWL → Configure

### Device model (touch only)
Select **profi-air 250 touch** or **profi-air 400 touch**. Sets model-appropriate default watt values and activates model-specific airflow estimation. Not shown for flex/flat (model is detected automatically).

### Power reference values
Four individually configurable watt values — one per fan level.

**Touch:** The 400 touch defaults are actual clamp meter measurements (11 / 17.5 / 43.5 / 80 W, measured since v1.1). The 250 touch defaults are estimates. All four values feed cumulative energy calculation and drive the EC motor model.

**Flex/flat:** Fields are optional (blank = energy calculation disabled for that level). No measured values exist yet — measure your own installation with a clamp meter and enter them here for accurate energy accounting. The EC motor model will be applied once values are provided.

### Poll interval
Default 30 seconds. Range 30–300 s. Shorter intervals give more accurate analytics and more responsive automations.

### Set device clock from Home Assistant (touch and flex/flat)
**Off by default.** When enabled, the integration **writes the current Home Assistant time to the device** at startup and every 24 hours: on touch devices via `POST /time.htm` (time and summer/winter time, no login required), on flex/flat devices to register 40111 (local time). The device has no NTP access, so without this its clock drifts. Enable it only if you want Home Assistant to manage the device clock. Not available for lite devices (no clock is written).

Upgrading from v2.2.0 or earlier: the clock was synchronised automatically before. It now stays untouched until you enable this option under *Configure*.
