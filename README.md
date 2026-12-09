# profi-air (Fränkische Rohrwerke) for Home Assistant

[![Marketplace](https://img.shields.io/badge/Marketplace%20%2F%20HACS-Default-blue.svg)](https://github.com/hacs/default)
[![Version](https://img.shields.io/badge/Version-2.2.1-brightgreen.svg)](https://github.com/johnnyh1975/ha_profiair/releases)
[![HA Version](https://img.shields.io/badge/HA-2026.3%2B-blue.svg)](https://www.home-assistant.io/)
[![Quality Scale](https://img.shields.io/badge/Quality%20Scale-Platinum-blueviolet.svg)](https://www.home-assistant.io/docs/quality_scale/)
[![Local Polling](https://img.shields.io/badge/IoT%20Class-Local%20Polling-green.svg)](https://www.home-assistant.io/blog/2016/02/12/classifying-the-internet-of-things/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Validate](https://github.com/johnnyh1975/ha_profiair/actions/workflows/validate.yml/badge.svg)](https://github.com/johnnyh1975/ha_profiair/actions/workflows/validate.yml)
[![Downloads](https://img.shields.io/github/downloads/johnnyh1975/ha_profiair/total?label=downloads)](https://github.com/johnnyh1975/ha_profiair/releases)

**Your profi-air ventilation unit in Home Assistant, locally.** Temperatures,
fan levels, bypass, filter and alarms for the touch, flex and flat models over
your own network, plus diagnostics the unit does not show itself: heat recovery
efficiency, motor and bypass health, night-cooling results and an energy
estimate for the Energy dashboard. No cloud account, no extra hardware, no
firmware change.

![A dashboard with the controls, temperatures, energy and filter status of a profi-air 400 touch](docs/images/dashboard.png)

*Screenshot from Home Assistant 2026.12 with the example dashboard from the
[user guide](docs/USER_GUIDE.md#example-dashboard), fed by a simulated touch
unit (sample data), not by a real installation.*

**[Install](#installation)** · **[User guide](docs/USER_GUIDE.md)** ·
**[Reference](docs/REFERENCE.md)** · **[Compatibility](docs/COMPATIBILITY.md)**

## Why this integration

- **Local first.** Everything talks to the unit on your network: HTTP for the
  touch models, Modbus TCP for flex and flat, the unit's local REST interface
  for the lite models. No cloud, no subscription.
- **It finds out which unit you have.** Enter the IP address; the integration
  tries touch, lite and flex/flat in turn. Entities your unit does not provide
  are not created.
- **Heat recovery you can see.** Real-time efficiency η, recovered heat,
  frost-risk detection.
- **Maintenance before the alarm.** Remaining filter days with a notice ahead
  of the device alarm; repairs for filter, annual service, bypass leakage and
  motor asymmetry.
- **It learns your unit.** Baselines for motor speed, efficiency and bypass
  behaviour flag bearing wear, bypass hunting and a fouled heat exchanger,
  calibrated to your device rather than to a fixed threshold.
- **Summer night cooling you can measure.** Tracks how many kelvin a night
  actually cooled and whether your automation ran at all. You supply the
  trigger automation; the integration reports the result.
- **Energy estimate.** Power from motor speed (EC motor model) and cumulative
  kWh per fan level for the Energy dashboard; flex/flat energy values are
  marked as estimated.
- **Control from Home Assistant.** Fan level, bypass mode and thresholds, party
  timer, and on flex/flat the operating mode and alarm reset.

## Supported devices

| Family | Models | Protocol | Status |
|---|---|---|---|
| touch | profi-air 250 touch, 400 touch | HTTP (XML) | Full support; validated on a 400 touch |
| flex / flat | 360 flex, 130 flat | Modbus TCP | Confirmed on real hardware |
| flex / flat | 250 flex, 180 flat | Modbus TCP | Built from the manufacturer's Modbus documentation; hardware feedback welcome |
| lite | 140 lite, 200 lite | REST/JSON (local) | Experimental, not yet confirmed on real hardware |

What each family offers, and what differs between them:
[Compatibility](docs/COMPATIBILITY.md). The lite models have their own page:
[docs/lite-rest.md](docs/lite-rest.md). If you own a model marked as built from
documentation or experimental, a short report on GitHub saying what reads
correctly helps a lot.

## Installation

Requires **Home Assistant 2026.3** or newer and the unit reachable on your
network at a fixed address (flex/flat: Modbus TCP port 502).

### Marketplace — Home Assistant 2026.11 and later

[![Open your Home Assistant instance and show profi-air in the Marketplace (HACS before Home Assistant 2026.11).](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=johnnyh1975&repository=ha_profiair&category=integration)

1. Settings → **Marketplace** → search for **profi-air**.
2. Install it, then restart Home Assistant if it asks you to.

profi-air is in the catalog every Marketplace user sees, so there is no
repository to add and no GitHub account to connect. If you installed it from
HACS before updating Home Assistant, it moved to the Marketplace by itself and
keeps getting updates.

### HACS — Home Assistant before 2026.11

1. HACS → search for **profi-air**.
2. Download the newest release, then restart Home Assistant.

### Manual

Copy `custom_components/kwl_fraenkische/` into the `custom_components` folder
of your configuration and restart Home Assistant.

## Get started

1. **[Add the unit](docs/USER_GUIDE.md#first-time-setup)**: Settings → Devices &
   services → Add integration → **profi-air (Fränkische Rohrwerke)**, then enter
   its IP address.
2. **[Set your model and power values](docs/USER_GUIDE.md#first-time-setup)**
   (touch): this makes the energy and airflow estimates accurate.
3. **[Use the example dashboard](docs/USER_GUIDE.md#example-dashboard)** as a
   starting point.
4. **[Add the Energy dashboard source](docs/USER_GUIDE.md#energy-dashboard)**.
5. **[Plan summer night cooling](docs/USER_GUIDE.md#summer-night-cooling-automation)**
   if you want the integration to report how well it works.

![The device page of a profi-air 400 touch with controls, sensors and activity](docs/images/device.png)

*Device page, same simulated unit.*

## What it writes to your unit

Reading is the default, but this integration can also change settings on the
unit, and you should know which:

- **Touch:** fan level, party timer, bypass mode and bypass thresholds are
  written through the unit's open web interface (`stufe.cgi`, `setup.htm`),
  which needs no login. There is **no true read-only mode** for touch devices.
  The installer area (`install.htm`: temperature corrections, airflow per
  level) is only reachable with the installer credentials you enter during
  setup. If you want no writes at all, leave the control entities unused or
  disable them.
- **Setting the unit's clock is Off by default.** Under *Configure* the option
  **Set device clock from Home Assistant** makes the integration write the
  Home Assistant time to the unit (touch and flex/flat) at start-up and every
  24 hours. Details: [Reference → Options](docs/REFERENCE.md#set-device-clock-from-home-assistant-touch-and-flexflat).
- **Flex/flat:** fan level, operating mode, filter interval, filter reset and
  alarm reset are written over Modbus TCP, which has no authentication.

Both protocols are unencrypted. Keep the unit on a trusted network.

## Documentation

| Document | Read it when |
|---|---|
| **[User guide](docs/USER_GUIDE.md)** | You set up and use the integration: setup, what the diagnostics mean, night cooling, dashboard, filter change, troubleshooting. Start here. |
| [Reference](docs/REFERENCE.md) | You look up an entity, an option or a polling detail. |
| [Compatibility](docs/COMPATIBILITY.md) | You want to know whether your model works and how well it is confirmed. |
| [Lite models](docs/lite-rest.md) | You own a 140 or 200 lite. |
| [Flex Modbus notes](docs/flex-modbus.md) | You want to know how the Modbus side was built and verified. |
| [Changelog](CHANGELOG.md) and [release notes](release-notes/) | You want to know what changed in a version. |
| [Contributing](CONTRIBUTING.md) | You report a problem, test a model or change code. |
| [Security policy](SECURITY.md) | You found a vulnerability. |

## Credits

Thanks to the owners of a 360 flex and a 130 flat who tested on real hardware,
and to everyone who reported issues. Flex and flat support is built on the
manufacturer's published Modbus TCP/IP documentation.

## Trademarks and acknowledgements

This is an independent, unofficial project. It is **not affiliated with,
endorsed by, sponsored by, or supported by** Fränkische Rohrwerke or any other
company named here. All product and company names,
logos and brands are the property of their respective owners and are used for
identification only (nominative use); their use does not imply any affiliation
or endorsement.

- **Fränkische**, **profi-air** and the model names belong to their owner,
  Fränkische Rohrwerke.
- **Home Assistant** and its logo are trademarks of the Open Home
  Foundation — <https://www.openhomefoundation.org>
- **HACS** (Home Assistant Community Store) — <https://hacs.xyz>

## Licence

MIT — see [LICENSE](LICENSE).
