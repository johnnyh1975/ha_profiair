# Security

## Reporting a vulnerability

Please report a security issue **privately**, not in a public issue:
[Report a vulnerability](https://github.com/johnnyh1975/ha_profiair/security/advisories/new)
on the repository's *Security* tab.

You get an answer within 7 days. The fix is prepared in the advisory's
private fork, released, and the advisory is published after the release,
with credit to you unless you prefer otherwise.

Only the **latest release** gets security fixes, the latest beta as well
while one is current. There are no backports to older lines.

## What counts

A flaw in this integration itself, for example:

- an installer password, serial number, MAC address or IP address that
  reaches a log, the diagnostics download, an entity attribute or an event;
- data sent anywhere other than the ventilation unit on your network;
- a way for another device or user to make the integration act on a unit.

A flaw in the unit's firmware or in the manufacturer's app is the
manufacturer's; a flaw in Home Assistant itself goes to
[Home Assistant](https://www.home-assistant.io/security/).

## What the integration talks to

Only the ventilation unit, on your local network. There is **no cloud
connection, no account and no runtime download of code.** The units offer
no encryption and, for most functions, no authentication; that is a
property of the devices, not something the integration can add:

- **touch (HTTP/XML):** plain HTTP. Reading needs no login. The optional
  installer area uses HTTP Basic authentication, so the installer
  password travels **unencrypted** on your network. Fan level, party
  timer, bypass mode and bypass thresholds are written without a login.
- **flex / flat (Modbus TCP, port 502):** no authentication and no
  encryption; anyone on the network can read and write registers.
- **lite (REST/JSON, experimental):** plain HTTP, no authentication.

Keep the units in a trusted network segment and do not expose them to
the internet. The integration writes the device clock only if you turn on
*Set device clock from Home Assistant* (off by default).

Diagnostics downloads leave out the installer credentials, serial
number, MAC address and name.
