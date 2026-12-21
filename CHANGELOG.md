# Changelog

Alle relevanten Änderungen an dieser Integration werden hier dokumentiert.
Format orientiert sich an [Keep a Changelog](https://keepachangelog.com/de/1.0.0/).

---

## [Unreleased]

## [2.2.2] – 2026-12

Kein Laufzeit-Code geändert: Dokumentation, Screenshots, `disclosure.yaml` und CI. Der Versionssprung bringt README und Screenshots nach HACS und in den Marketplace.

### Dokumentation: README als Einstiegsseite

Nach dem Vorbild der Denon-AVR-Plus-README:

- `README.md` ist jetzt eine kurze Einstiegsseite (Badges, Nutzen, unterstützte Geräte, Installation, Einstieg, „Was wird auf das Gerät geschrieben“, Dokumentationstabelle, Marken­hinweis). Der Changelog-Abschnitt entfällt (veraltet, doppelt zu `CHANGELOG.md`).
- Neu: `docs/USER_GUIDE.md` (Einrichtung, Diagnosen, Nachtkühlung, Beispiel-Dashboard, Filterwechsel, Fehlersuche), `docs/REFERENCE.md` (Entitäten, Optionen), `docs/COMPATIBILITY.md` (Geräte, Firmware-Verhalten). Die Texte sind verschoben, nicht umgeschrieben.
- Installation wie bei Roomba+: Marketplace ab Home Assistant 2026.11 (mit „Open your Home Assistant instance“-Badge), HACS davor, manuell; kein „Custom repository“ mehr, da im HACS-Default-Katalog.
- Badges wie bei Roomba+: Marketplace/HACS Default, Version (verlinkt auf Releases), HA-Mindestversion, Quality Scale Platinum (Manifest und `quality_scale.yaml` vorhanden), IoT-Klasse, Lizenz, Validate, Downloads.
- Zwei Screenshots (`docs/images/`), erzeugt mit echtem Home Assistant 2026.12.0 und einem simulierten Touch-Gerät; als solche beschriftet.
- Korrigiert, weil beim Screenshot gegen echtes Home Assistant aufgefallen: Die Doku nannte `fan.profi_air_400_fan` (real: `fan.profi_air_400`) sowie veraltete IDs für Bypass-Schwellen, Kalibrierung, Party-Timer und Buttons (real: `…_bypass_threshold_aul/abl`, `…_korrektur_*`, `…_party_timer`, `…_filter_reset`, `…_analytics_reset`). Nur touch gegen echte Registry geprüft; flex/flat- und lite-IDs sind unverändert.
- 10 Guard-Tests (`tests/test_phase19_docs_structure.py`): README-Länge, alle relativen Links und Anker, Bilder vorhanden, Review-Zusagen (kein echter Nur-Lesen-Modus, Uhr-Sync standardmäßig aus) bleiben dokumentiert, keine veralteten Entity-IDs.

### CI: CodeQL-Action 4.39.6 gemeinsam, Dependabot gruppiert sie

- `init` und `analyze` von `github/codeql-action` stehen beide auf v4.39.6. Dependabot hatte beide einzeln vorgeschlagen (#53, #54); jeder Einzel-PR schlug fehl, weil alle Schritte dieselbe Version brauchen. Neue Dependabot-Gruppe `codeql-action` und zwei Guard-Tests (gleiche Version in allen Schritten, Gruppe vorhanden).

### Neu: disclosure.yaml

- `disclosure.yaml` im Format von ha-barkley (<https://ha-barkley.github.io/disclosure/>) sagt, womit sich die Integration verbindet: pro Protokoll HTTP Port 80 (touch, lite) und Modbus TCP 502 (flex/flat), jeweils nur zum eingerichteten Gerät im Heimnetz und unverschlüsselt; Schreibzugriffe nur auf Bedienung; Geräteuhr nur per Option (standardmäßig aus); Installateur-Login (HTTP Basic im Klartext); keine Cloud, keine Telemetrie, keine Downloads zur Laufzeit.
- Das Schema liegt als `.github/disclosure.schema.json` im Repo (Kopie aus ha_denonavr_plus, SHA-256 geprüft), dazu `scripts/check_disclosure.py` und ein CI-Schritt im Lint-Job.
- 9 Guard-Tests (`tests/test_phase20_disclosure.py`): Schema-Kopie unverändert, Datei schemakonform, Ports und Verschlüsselung passen zum Code, keine festen Hosts, Uhr-Sync als Option.

### CI-Härtung

Nach dem Vorbild der gehärteten Roomba+-CI:

- Alle Actions auf Commit-SHAs gepinnt (Versionskommentar daneben), `permissions: contents: read` in jedem Workflow, Schreibrechte nur im Release-Job; `persist-credentials: false` bei allen Checkouts.
- Release: Tag nur über `env:` und per Regex als Version geprüft, bevor er benutzt wird; signierte Build-Provenance für beide ZIPs (`gh attestation verify ha-profiair.zip -R johnnyh1975/ha_profiair`); kein pip-Cache im Release-Job; Release wird auf dem ausgecheckten Commit erzeugt.
- CodeQL prüft zusätzlich die Workflow-Dateien (`actions`); Dependabot wartet 7 Tage auf neue Versionen; `ruff` ist gepinnt.
- Neu: `SECURITY.md` (private Meldung, was die Integration ansprechen darf), Issue-Formulare ohne leere Issues, `scripts/check_private_data.py` als CI-Job (prüft nur neu hinzugefügte Zeilen auf private IPs, MACs, E-Mail-Adressen und Tokens).
- Release-Workflow: Ein Release wird verweigert, wenn der Commit nicht auf `main` liegt (`git merge-base --is-ancestor "$GITHUB_SHA" origin/main`, Checkout mit `fetch-depth: 0`); ein Tag auf einem Seitenzweig kann so keinen ungeprüften Code veröffentlichen.
- 30 Guard-Tests (`tests/test_phase17_ci_hardening.py`).

### CI: Python 3.14 und aktuelles Home Assistant

- Alle Workflows laufen auf Python 3.14, die Tests gegen `homeassistant==2026.12.0` mit dem dazu passenden `aiohttp==3.14.5` (vorher Python 3.12 und HA 2025.1.4, 15 Monate alt). `hacs.json` verlangt HA 2026.3.0, das Python 3.14.2 braucht; getestet wurde das bisher nicht.
- Beseitigt die 25 Dependabot-Alerts, die alle nur `requirements-test-frozen.txt` betrafen (Testumgebung, nicht das ausgelieferte Paket).
- Dependabot bumpt `homeassistant` und `aiohttp` gemeinsam in einer Gruppe, weil HA aiohttp exakt pinnt.
- Kein Laufzeit-Code geändert; alle Tests laufen unverändert durch.
- Beispiel- und Standardadresse im Einrichtungsdialog, README und Tests ist jetzt `192.0.2.10` (Dokumentationsbereich, RFC 5737) statt einer echten Heimnetz-Adresse.
- Geprüft: actionlint sauber, zizmor ohne Funde über „informational“.

## [2.2.1] – 2026-11

Reaktion auf das HACS-Default-Review (frenck).

### Geändert: Geräteuhr-Synchronisation ist jetzt eine Option (Standard: aus)

Bisher schrieb die Integration bei jedem Setup und alle 24 h die Uhrzeit auf das
Gerät (touch: `POST /time.htm`, flex/flat: Register 40111) — auch ohne
Installateur-Zugangsdaten und ohne dass das dokumentiert war. Jetzt:

- Neue Option **„Geräteuhr aus Home Assistant stellen“** (Einstellungen →
  Konfigurieren, touch und flex/flat). **Standard: aus**, es wird nichts
  geschrieben und kein Timer angelegt.
- **Upgrade-Hinweis:** Wer sich auf die automatische Synchronisation verlassen
  hat (seit v2.1.1), muss die Option einmal aktivieren.
- README dokumentiert die Option und was sie schreibt.

### Korrigiert: Wortlaut zum „Nur-Lesen“-Modus (touch)

„Überspringen“ der Installateur-Zugangsdaten ist **kein** Nur-Lesen-Modus:
Lüftungsstufe, Party-Timer, Bypass-Modus und Bypass-Schwellen schreiben weiter
über `stufe.cgi` / `setup.htm` (ohne Login). Gesperrt bleibt nur der
Installateur-Bereich (`install.htm`). README, Config-Flow-Menü und
Übersetzungen (de/en) sind entsprechend korrigiert.

### Behoben: Release-Zip enthielt Bytecode

- `ha-profiair.zip` enthielt `__pycache__/*.pyc` aus dem Testlauf des
  Release-Workflows. Der Workflow lässt den Testlauf jetzt keinen Bytecode
  schreiben, schließt `__pycache__`/`*.pyc` beim Packen aus und bricht ab, falls
  doch welcher im Zip landet.
- 42 versehentlich committete `__pycache__`-Dateien (aus dem v2.2.0-Release-
  Commit) sind aus dem Repository entfernt, `.gitignore` ergänzt.
- 21 neue Tests (`tests/test_phase16_hacs_review.py`).

## [2.2.0] – 2026-10

### flex/flat: Abgleich mit der Hersteller-App (Cockpit 1.0.23)

Alle bisherigen Offsets und Encodings stimmen mit der App überein. Die Punkte
unten sind noch **nicht an Hardware bestätigt**; die Änderungen sind so gebaut,
dass das bisherige Verhalten erhalten bleibt, wenn ein Gerät sie nicht stützt.

- **Betriebsmodus:** Die App kennt für „Nacht“ den BL-Zustand 16 und für „Kamin“
  den Zustand 9 (Doku: 7 und 12). Beide Zählungen werden erkannt. Ist Register
  168 lesbar, löst dessen Flag-Maske den Konflikt auf (7 nur mit Night-Flag, 12
  nur mit Fireplace-Flag). Weitere App-Zustände (Standby, Servoflow, Abtauen,
  Störungsbetrieb …) erscheinen als Klartext statt „Modus N“.
- **Alarme:** Aktive Alarme werden zusätzlich aus der Bitmaske in Register 170
  gelesen. „Alarm aktiv“ berücksichtigt sie, der Alarm-Text nennt bei mehreren
  gleichzeitigen Alarmen alle.
- **Alarm quittieren** schreibt wie die App den letzten Alarmcode nach Register
  514 (bisher 0; 0 bleibt Fallback ohne bekannten Code).
- **Sommer** schreibt wie die App zusätzlich Register 476 (ein: `476 ← 6`; aus:
  `476 ← 6`, 1,5 s, `476 ← 0`). Ein abgelehnter Schreibzugriff ist nicht fatal.
- Register 168–171 werden in einem fehlertoleranten Block gelesen; nach drei
  Fehlern wird er ausgelassen. Diagnose-Download enthält `unit_mode_mask` und
  `alarm_mask`.
- 35 neue Tests (`tests/test_phase14_app_findings.py`).

Details und offene Hardware-Fragen: `docs/flex-modbus.md`, Abschnitt
„Erkenntnisse aus der Hersteller-App“.


### Neu (experimentell): profi-air 140 / 200 lite

Dritte Protokollfamilie neben touch (HTTP/XML) und flex/flat (Modbus): das
WLAN-Modul der lite-Geräte spricht REST/JSON. **Aus der Hersteller-App
abgeleitet, noch nicht an echter Hardware bestätigt** — siehe
[docs/lite-rest.md](docs/lite-rest.md).

- Automatische Erkennung im Config Flow (nach touch, vor Modbus), rein lokal,
  ohne Cloud und ohne Zugangsdaten.
- Entitäten: Lüftung (Ein/Aus + Preset Auto/Nacht/Minimal/Maximal),
  Raumtemperatur, Raumfeuchte, Luftqualität (Stufe 1–5), Alarme, Fensterkontakt,
  Tastensperre (Schalter), optional Registertemperatur. Sollwert (Zahl) und
  Betriebsart Winter/Sommer (Auswahl) sind vorhanden, aber standardmäßig
  deaktiviert (wirken laut App nur mit Hydronik-Batterie); der Wechsel der
  Betriebsart schaltet das Gerät zuerst ein (Muster aus `innova-controls`).
- Nicht verfügbar über diese Schnittstelle: Volumenstrom, Drehzahl, Filter,
  Bypass, Energie. Bewusst nicht umgesetzt: alle Befehle, die Geräteregister
  oder Netzwerkeinstellungen schreiben.
- Diagnose-Download enthält das rohe Status-`RESULT` zur Validierung.
- Bestehende touch- und flex/flat-Einträge bleiben unberührt.
- 101 neue Tests (`tests/test_phase15_lite_rest.py`), darunter der Client gegen
  einen lokalen Mock-Server.

## [2.1.1] – 2026-09

### Bugfix: Geräteuhr der flex/flat-Geräte ging falsch (Issue #19)

- **Zeitsynchronisation schrieb UTC statt lokaler Zeit.** Der flex/flat-Pfad
  schrieb einen rohen UTC-Epoch (`int(time.time())`) in Register 40111 — die
  Firmware interpretiert dieses Register aber als **lokale** Zeit. Dadurch ging
  die Geräteuhr um den Zeitzonen-Offset nach (in Europe/Berlin 2 h im Sommer,
  1 h im Winter), bei jedem HA-Start und alle 24 h erneut. Der Fix verwendet
  jetzt — wie der touch-Pfad von Anfang an — die HA-Zeitzone (`dt_util.now()`)
  und addiert den aktuellen UTC-Offset auf, wodurch Sommer-/Winterzeit
  automatisch korrekt bleibt. Danke an @wfdbcw4wdn-ops für die präzise Analyse
  inkl. Register- und Ursachennachweis.
- Der analytics-interne Zeitstempel bleibt bewusst UTC — nur der Register-Write
  ans Gerät war betroffen. 4 neue Regressionstests (Sommer-/Winter-Offset).


## [2.1.0] – 2026-07

### ⚠️ BREAKING CHANGE: Entity-Zustände sind jetzt Slugs

**Automationen, Skripte und Templates, die die alten deutschen Zustände
referenzieren, funktionieren nach dem Update nicht mehr und müssen angepasst
werden.** Nach dem Update erscheint in Home Assistant ein Reparatur-Hinweis mit
der vollständigen Zuordnungstabelle.

Hintergrund: Home Assistant verlangt, dass Übersetzungsschlüssel für
Entity-Zustände Slugs sind (`[a-z0-9-_]+`). Diese Integration verwendete
deutschen Klartext („Manuell offen", „Stufe 4 - Intensivlueftung") — das wurde
von der offiziellen HA-Validierung (hassfest) abgelehnt und verhinderte zudem
eine echte englische Lokalisierung.

**Die Anzeige bleibt in beiden Sprachen unverändert** (und ist für englische
Nutzer erstmals wirklich übersetzt) — nur die technischen Zustandswerte ändern
sich:

| Entität | Alt | Neu |
|---|---|---|
| `fan` preset_mode | `Stufe 1 - Feuchteschutz` … `Stufe 4 - Intensivlueftung` | `level_1` … `level_4` |
| Bypass-Steuerung | `Manuell offen` / `Manuell zu` / `Automatisch` | `manual_open` / `manual_closed` / `automatic` |
| Betriebsmodus | `Manuell` / `Bedarfsgesteuert` / `Wochenprogramm` / `Urlaub` / `Sommer` / `Nacht` / `Kaminbetrieb` | `manual` / `demand` / `weekly_schedule` / `away` / `summer` / `night` / `fireplace` |
| Haustyp | `Eigenheim` / `Mietwohnung` | `single_family` / `apartment` |
| Vorheizregister | `Aktiv` / `Passiv` | `active` / `passive` |
| Safety Manager | `Mit` / `Ohne` | `enabled` / `disabled` |

**Nicht betroffen:**
- Der Sensor „Aktueller Modus" (`current_mode_text`) zeigt weiterhin deutschen
  Klartext — er hat keine Zustandsübersetzungen und wurde bewusst nicht
  mitgeändert, um den Bruch nicht unnötig auszuweiten.
- Das Geräteprotokoll (POST-Werte, Modbus-Bitmasken, Geräte-Statustexte) ist
  vollständig unverändert. Die Umstellung betrifft ausschliesslich die
  Home-Assistant-Fassade.

### Weitere Änderungen

- **Englische Lokalisierung der Auswahloptionen.** Erst durch die Slug-Keys
  können die Optionen überhaupt übersetzt werden — englische Nutzer sahen
  bisher deutsche Werte.
- **Reparatur-Hinweis nach dem Update** (`slug_states_2_1_0`) mit der
  vollständigen Zuordnungstabelle, damit niemand die Änderung übersieht.
- **Neue Guard-Tests**, die die hassfest-Regel nachbilden: alle
  Zustandsschlüssel müssen Slugs sein, und die Geräte-Payloads dürfen sich
  dabei nicht mitverändern. Ausserdem ein Test, der sicherstellt, dass die
  deutsche Sensor-Textmap und die Slug-Map nicht auseinanderlaufen.

Vollständige Suite: 770/770 grün.


## [2.0.7] – 2026-07

### CI-Pipeline (neu)

- **Hartkodierte Entwicklungspfade aus den Tests entfernt.** Sechs
  `test_phase*`-Dateien enthielten absolute Pfade der Entwicklungsumgebung
  (`/home/claude/...`). Lokal lief das, in CI existieren diese Pfade nicht --
  über 200 Tests scheiterten mit `FileNotFoundError`. Alle Pfade werden jetzt
  aus `__file__` abgeleitet; die Suite wurde gegengeprüft, indem das Repo an
  einen völlig anderen Ort kopiert und dort ausgeführt wurde.

- **Testsuite zusammengeführt (760 Tests).** Beim conftest-Neuaufbau für die CI
  gingen die Fixtures der ursprünglichen conftest verloren; die älteren Tests
  (`test_capabilities`, `test_coordinator`, `test_fan`, `test_select`,
  `test_sensor`, `test_config_flow`, `test_firmware_v2`) scheiterten dadurch.
  Beide Generationen sind jetzt vereint -- sie ergänzen einander: die
  `test_phase*`-Tests prüfen die *Struktur* (AST-basiert), die älteren das
  *Laufzeitverhalten* (echte Imports). Dabei gefundene echte Abweichungen:
  - **`temp_room` fehlte `force_update=True`** -- als einziger Temperatursensor.
    Der Recorder schrieb dadurch keine lückenlose Historie. Behoben.
  - Die älteren Tests kodierten **veraltete Schwellenwerte**: ETA-Guard 1,5 K
    (aktuell 3 K, wegen Messrauschen angehoben) und Motorasymmetrie 25 %
    (aktuell 22 %, nach Hardware-Rückmeldung gesenkt). Auf die aktuellen Werte
    nachgezogen, inklusive Begründung im Test.
  - Der ConfigFlow-Versionstest forderte fest `VERSION == 2` (aktuell 4). Er
    prüft jetzt, dass die Version nicht *zurückfällt*, statt eine feste Zahl zu
    fordern -- so überlebt er künftige Migrationen.
  - Tests, die *jeden* `value_fn` mit touch-Daten aufriefen, berücksichtigen
    jetzt `supported_protocols`. Modbus-only-Sensoren bekommen in der Produktion
    nie ein `KWLData`. (Bewusst NICHT über `getattr`-Fallbacks im Produktivcode
    gelöst -- die hätten echte Tippfehler still verschluckt.)

- **HACS-Konformität: `iot_class` aus `hacs.json` entfernt.** Die
  HACS-Validierung lehnt den Key ab („extra keys not allowed") -- er gehört
  ins `manifest.json`, wo er ohnehin schon korrekt stand. In `hacs.json` war
  er eine Dublette am falschen Ort. Ein Guard-Test prüft jetzt, dass
  `hacs.json` ausschliesslich von HACS erlaubte Keys enthält.
- **Hassfest: manifest.json-Key-Reihenfolge korrigiert.** hassfest verlangt
  `domain`, `name`, danach alle übrigen Keys alphabetisch. Ein Guard-Test hält
  die Reihenfolge jetzt fest, damit sie beim nächsten Versions-Bump nicht
  wieder bricht.
- **Hassfest-Konformität: zwei Verstöße behoben.** Der neue Hassfest-Job hat
  Fehler aufgedeckt, die vorher nie geprüft wurden:
  - `manifest.json` enthielt einen `icon`-Key (`mdi:fan`). Der ist im Manifest
    nicht erlaubt (Integrations-Icons gehören in `icons.json` bzw. ins
    HA-brands-Repo) -- entfernt.
  - `strings.json` (und beide Übersetzungen) enthielten unter
    `options.step.init.data` einen toten `model_selection`-Eintrag, der ein
    Dict statt eines Strings war. Der Key wird nirgends im Code verwendet --
    entfernt.
- **Bekannt und noch offen:** Hassfest beanstandet zusätzlich, dass die
  State-Übersetzungsschlüssel der Select-Entitäten und der Fan-Preset-Modi
  keine Slugs sind (`Manuell offen`, `Stufe 4 - Intensivlueftung`, ...).
  Das zu korrigieren ändert die Entity-States und bricht damit
  Nutzer-Automationen -- es ist bewusst einem Major-Release mit
  Migrationshinweis vorbehalten und nicht Teil dieses Patches.

- **HACS-Auslieferung auf `zip_release` umgestellt.** `hacs.json` setzt jetzt
  `zip_release: true` und `filename: ha-profiair.zip`. HACS lädt damit nicht
  mehr den Repo-Quellcode, sondern das fertige, in CI gebaute und
  strukturvalidierte Release-Asset — Nutzer bekommen exakt das, was die
  Pipeline getestet hat.
  - **Wichtig:** Jedes Release muss ab jetzt das Asset `ha-profiair.zip`
    enthalten; `release.yml` baut und prüft es automatisch. Ältere Releases
    (vor dieser Umstellung) haben dieses Asset nicht und lassen sich über
    HACS nicht mehr installieren — ein Downgrade auf eine alte Version ist
    darüber also nicht möglich. Der manuelle Weg (Full-ZIP herunterladen und
    entpacken) funktioniert weiterhin für alle Versionen.
  - Der Asset-Name ist bewusst **ohne Versionsnummer**: HACS sucht in jedem
    Release nach exakt diesem Dateinamen.
- **Doppelte `hacs.json` entfernt.** Es lag eine identische Kopie in
  `custom_components/kwl_fraenkische/`. HACS liest `hacs.json` ausschliesslich
  aus dem Repo-Root; die innere Kopie wurde sinnlos an Nutzer ausgeliefert —
  und wäre mit `zip_release` fälschlich ins ZIP gewandert, was HACS verbietet.
  Sechs neue Guard-Tests sichern den Packaging-Vertrag jetzt maschinell ab
  (Asset-Name, ZIP-Struktur, keine innere `hacs.json`), damit die bekannte
  Doppelverschachtelungs-Falle nicht auftreten kann.
- **`pytest.ini` entfernt, Test-Konfiguration nach `pyproject.toml` verschoben.**
  Beide Dateien parallel zu haben ist eine stille Falle: `pytest.ini` hat
  Vorrang und macht jede `[tool.pytest.ini_options]`-Sektion in
  `pyproject.toml` wirkungslos. Die zwei Einstellungen (`testpaths`,
  `asyncio_mode`) entsprechen aktuell zwar den Defaults, bleiben aber
  bewusst explizit -- `testpaths` verhindert, dass eine später irgendwo
  abgelegte `test_*.py` versehentlich mitgesammelt wird, und pytest-asyncio
  hat seinen Default-Modus schon einmal geändert.
- **GitHub-Actions-Pipeline eingeführt.** `validate.yml` (HACS, Hassfest,
  Testsuite mit Coverage, Ruff-Lint, Übersetzungs-Vollständigkeit,
  Versions-Badge-Konsistenz, Markdown-Link-Prüfung), `codeql.yml`
  (wöchentlicher Security-Scan) und `release.yml` (Tag → getestetes,
  strukturvalidiertes Release-Paket). Dazu Dependabot für Test-Abhängigkeiten
  und Workflow-Actions.
- **Code-Bereinigung durch den neuen Lint-Job (27 echte Findings, alle
  behoben, keine unterdrückt):** 23 ungenutzte Importe entfernt; 3 lokale
  Re-Importe, die die Modul-Importe überschatteten (`async_track_time_interval`,
  `RPM_DEFAULTS`), beseitigt; das aus dem A/B-Schalterregister gelesene, aber
  nie verwendete `hal_right` fließt jetzt in die Setup-Logzeile ein — damit
  sind die Rohwerte sichtbar, falls Zu-/Abluft je vertauscht zugeordnet wird.
  Kein Verhalten geändert, 517/517 Tests weiter grün.
- **Versions-Badge-Drift behoben:** Die README zeigte 2.0.2, während das
  Manifest bei 2.0.7 stand — fünf Releases unbemerkte Abweichung. Genau das
  prüft jetzt ein CI-Job bei jedem Push. Der Tests-Badge mit fest
  eingetragener Anzahl („453 passing") wurde durch einen Live-CI-Statusbadge
  ersetzt, der nicht veralten kann.

### Geschätzte Energiesensoren für flex/flat

- **Energieverbrauch pro Stufe + Gesamt für flex/flat** (`energy_level_1..4
  (geschätzt)` und `energy_total (geschätzt)`). Anders als touch liefern
  flex/flat keine Betriebsstunden pro Stufe über Modbus -- die Integration
  zählt die Zeit je Stufe deshalb selbst mit (poll-basiert) und multipliziert
  mit den konfigurierten Watt-Werten. Die Sensoren sind `TOTAL_INCREASING`
  und damit für das HA Energy Dashboard geeignet. Standardmäßig deaktiviert.
- **Ehrliche Kennzeichnung:** Es ist eine **Schätzung**, keine Messung -- die
  Genauigkeit hängt am Poll-Intervall (Stufenwechsel zwischen zwei Polls
  werden der zuletzt gesehenen Stufe zugerechnet). Deshalb „(geschätzt)" im
  Namen und eigene Entity-Keys, getrennt von den gemessenen touch-Sensoren.
- **Persistent:** Die Stufen-Zähler werden im Analytics-Store gespeichert und
  überstehen Neustarts, damit die Energiesensoren nicht auf 0 zurückfallen.

### 130 flat: reale Hardware-Validierung (Community, agmorpheus)

- **T5-Raumtemperatur: Platzhalter 88 °C wird unterdrückt.** Das 130 flat hat
  konstruktiv keinen Raumfühler und liefert dann exakt 88 °C. Dieser
  Platzhalter wird jetzt als „nicht verfügbar" behandelt, statt einen
  unplausiblen Messwert anzuzeigen (auf realer 130-flat-Hardware bestätigt).
- **Gemessene Watt-Werte für das 130 flat** (16/21/33/44 W pro Stufe, per
  Steckdosen-Messgerät ermittelt). Damit funktionieren sowohl die
  Live-Leistungsanzeige der Fan-Entität als auch die neuen geschätzten
  Energiesensoren out of the box.
- **Register-Karte des 130 flat auf realer Hardware bestätigt.** Ein
  vollständiger Register-Dump zeigte, dass Temperaturen, Lüfterdrehzahlen,
  Filter, Bypass, Modus und Referenz-RPM mit den flex-Modellen übereinstimmen.
  Die doku-basierte Implementierung hält.
- **README korrigiert:** Nachtkühlungs-Analytik und Selbstlernen standen
  fälschlich nur unter „touch"; sie laufen auf allen Modellen und stehen jetzt
  korrekt unter „Alle Geräte". Raumtemperatur- und Leistungs-Beschreibung für
  flex/flat präzisiert.
- **„experimentell"-Kennzeichnung an die reale Validierung angeglichen.** Der
  Marker im Modell-Anzeigenamen folgt jetzt dem Hardware-Status: 250 flex und
  180 flat (nur aus Doku) sind experimentell; 360 flex und 130 flat (auf realer
  Hardware bestätigt) nicht mehr. Zuvor war das inkonsistent (250 flex ohne
  Marker, 130 flat noch mit).

Neue Tests: LevelHoursTracker (Akkumulation, Persistenz, Monotonie), geschätzte
flex-Energiesensoren, T5-Sentinel, 130-flat-Watt-Defaults. Vollständige
Suite: 517/517 grün.


## [2.0.6] – 2026-07

### profi-air 130 flat wird erkannt (Typ 27)

- Durch die in 2.0.5 korrigierte Byte-Auswertung der System-ID liefert ein
  130 flat den Gerätetyp-Code 27 (realer Report: System-ID 0x1B0035C3,
  Firmware 3.22). Dieser Code ist **nicht** in der offiziellen Fränkische-
  Dokumentation aufgeführt und wurde aus einem Community-Report übernommen
  (im Code und in der Modellliste als „experimentell" gekennzeichnet). Damit
  läuft das Setup eines 130 flat durch, statt mit „Unbekannter Gerätetyp"
  abzubrechen.
- **Offen:** Ob die Registerkarte des 130 flat vollständig mit den flex-
  Geräten übereinstimmt, ist noch nicht auf realer Hardware verifiziert.
  Rückmeldungen zu Plausibilität von Temperaturen, Lüfterstufen, Bypass und
  Filter sind willkommen; der Register-Dump in der HA-Diagnose (seit 2.0.3)
  hilft bei der Analyse.

2 neue Tests (realer 130-flat-Wert 0x1B0035C3 = Typ 27, Mapping).
Vollständige Suite: 499/499 grün.


## [2.0.5] – 2026-07

### Bugfix: Gerätetyp-Erkennung (flex/flat)

- **Gerätetyp wird jetzt dokumentenkonform aus dem korrekten Byte gelesen.**
  Die Erkennung wertete bisher das niederwertigste Byte der System-ID
  (Register 40003) aus. Laut offizieller Fränkische Modbus-Dokumentation
  (Kap. 4.2.4, „Type is represented by Byte 4 in prmSystemID") liegt der Typ
  jedoch im höchstwertigen Byte. Auf älterer Firmware stimmten beide zufällig
  überein; neuere Firmware (z.B. 3.22) legt im unteren Byte eine Seriennummer
  ab, wodurch ein 360 flex fälschlich als „Unknown device type 195" abgewiesen
  wurde. Der Typ wird nun aus dem dokumentierten High-Byte gelesen, mit
  Low-Byte-Fallback für eventuell abweichend kodierte Altgeräte -- bestehende
  Installationen sind dadurch nicht betroffen.
- Vollständige Gegenprüfung **aller** genutzten Modbus-Register gegen die
  offizielle Dokumentation: 22 von 23 waren bereits korrekt, nur die
  System-ID-Byte-Position war fehlerhaft.

9 neue Tests (Doku-Beispiel, realer Reporter-Wert 0x0F0035C3, Altgeräte-
Fallback). Vollständige Suite: 497/497 Tests grün.


## [2.0.4] – 2026-07

### Diagnose: aussagekräftigere Fehlermeldung bei unbekanntem Gerätetyp

- Schlägt das Setup mit „Unbekannter Gerätetyp" fehl, zeigt die Meldung jetzt
  zusätzlich den vollständigen System-ID-Rohwert (0x…) und die Firmware-Version
  an -- nicht nur den maskierten Byte-Wert. Ein Nutzer kann damit alle für die
  Diagnose nötigen Angaben direkt aus der Home-Assistant-Anzeige in ein
  GitHub-Issue kopieren, ohne selbst Modbus abfragen zu müssen. Dieser
  Register-Rohwert war es, der die Ursache des „Unknown device type 195"-
  Problems auf firmware 3.22 sichtbar gemacht hat (siehe 2.0.5).


## [2.0.3] – 2026-06

### UX-Verbesserungen (systematisches UX-Review)

- **Vollständiger Modbus-Register-Dump in der Diagnose (flex/flat).** Der
  HA-Diagnose-Download enthält für flex/flat-Geräte jetzt einen kompletten,
  block-weisen Register-Sweep über den gesamten bekannten Adressraum -- roh
  (hex) und, wo bekannt, mit Bedeutung annotiert. Gedacht für
  Reverse-Engineering neuer Modelle/Firmware und für das Debugging einzelner
  Registerwerte, ohne dass der Nutzer selbst Modbus abfragen muss. Der Sweep
  ist bewusst fehlertolerant (block-weise, Lock pro Block, überspringt nicht
  existierende Register) und rein lesend. Hinweis: Der Diagnose-Download
  setzt ein erfolgreich eingerichtetes Gerät voraus -- für Geräte, deren
  Setup an einem unbekannten Typ scheitert, bleibt die erweiterte
  Fehlermeldung (2.0.4) bzw. das Standalone-Dump-Skript der Weg.
- **Nachtkühlungs-Kernwerte standardmäßig aktiv.** `night_cooling_last_k`
  (letzter Kühlerfolg) und `night_cooling_7d_avg_k` (7-Tage-Schnitt) sind jetzt
  standardmäßig sichtbar -- sie sind für jeden relevant, der die Sommerkühlung
  nutzt. Die drei spezielleren Diagnose-Metriken (Effizienz, inaktive Nächte,
  aktive Minuten) bleiben für die gezielte Fehlersuche deaktiviert.
- **Verständlichere Friendly Names** für 11 Diagnose-Entitäten. Fachbegriffe
  wie „WRG Abluftseite", „Analytics Reifegrad", „Spezifischer Leistungseintrag
  Stufe 4", „Fanlaufgesetz-Abweichung" wurden durch selbsterklärende Namen
  ersetzt (z.B. „Wärmerückgewinnung Abluftseite", „Selbstlernen Fortschritt",
  „Leistung pro Luftmenge (Stufe 4)", „Leistungsmodell-Anomalie"). Die
  Entity-IDs bleiben unverändert -- nur der angezeigte Name ändert sich, keine
  Automation bricht.
- **Neuer Gesamt-Energiesensor `energy_total`.** Summe des kumulativen
  Verbrauchs über alle vier Stufen -- für das HA Energy Dashboard als ein
  einziger Eintrag, statt vier `energy_level_X`-Sensoren manuell addieren zu
  müssen. Toleriert fehlende Einzelstufen (Summe der vorhandenen).
- **README: Orientierungstabelle "Welche Entität wann aktivieren".** Die ~36
  standardmäßig deaktivierten Diagnose-Entitäten haben jetzt eine klare
  Empfehlung, welche für welchen Anwendungsfall sinnvoll sind.
- **README: Beispiel-Dashboard** zum Kopieren (Steuerung, Temperaturen,
  Energie/Wartung, Nachtkühlung).
- **README: veraltete Entity-IDs korrigiert** -- die Controls-Tabelle nannte
  noch das alte `kwl_fraenkische_rohrwerke`-Schema statt `{model_slug}_{key}`.
- **Fehlende Icons ergänzt** für 8 Sensoren (Ventilator-RPM, Bypass-Status,
  Systemmeldung, Vorheizregister), die zuvor das generische Standard-Icon
  hatten.
- **Toter Geräte-Link entfernt.** Flex/flat setzte `configuration_url` auf
  `modbus://...` -- kein vom Browser öffenbares Schema. Da flex-Geräte kein
  Web-Interface haben, wird die URL jetzt weggelassen statt einen toten
  "Besuchen"-Link anzubieten.
- **Herstellername vereinheitlicht** ("Fränkische Rohrwerke" mit Umlaut, war
  beim touch-Coordinator ohne).

6 neue Tests für `energy_total` (inkl. None-Toleranz und realer Gerätewerte).
Vollständige Suite: 478/478 Tests grün.

### Code-Review-Härtung (systematisches Review)

Ein systematisches Code-Review deckte mehrere Robustheitslücken auf, primär
im Modbus-Pfad der flex/flat-Geräte:

- **Modbus-Registerlängen werden jetzt geprüft.** `_read_all_registers` und
  `_read_capabilities` validierten bislang nur `result.isError()`, nicht die
  tatsächliche Anzahl zurückgegebener Register. Manche pymodbus-Transport-
  fehler liefern eine zu kurze Registerliste *ohne* `isError()=True` — das
  hätte später beim Dekodieren zu einem ungefangenen `struct.error`/
  `IndexError` außerhalb der Fehlerbehandlung geführt und den Poll-Zyklus
  (bzw. das Setup) abstürzen lassen. Jetzt wird die Länge gegen `count`
  geprüft und sauber als `ModbusIOException` bzw. `UpdateFailed` behandelt.
- **Setup-Read abgesichert.** Die sechs harten `raw["s_*"]`-Zugriffe in
  `_read_capabilities` (System-ID, Firmware, MAC, A/B-Schalter, Referenz-RPM)
  sind durch die neue Längenprüfung garantiert sicher — ein Teil-Read führt
  jetzt zu einem sauberen Setup-Retry statt zu einem `KeyError`.
- **Timer-Cleanup vereinheitlicht.** Der Zeitsync-Timer wurde bisher manuell
  in `async_teardown` abgemeldet, der Analytics-Save-Timer über
  `async_on_unload`. Beide laufen jetzt über `async_on_unload` — ein
  einheitlicher Mechanismus, kein Risiko vergessener Abmeldungen.
- **Zeitsync-Logging gedrosselt.** Ein dauerhaft nicht erreichbares Gerät
  flutete bisher das Log mit einer Warnung pro Sync-Intervall. Jetzt: erste
  Warnung sichtbar, Folgefehler auf `debug`, plus eine Info-Meldung bei
  Wiederherstellung.
- **Diagnostics-Redaction gehärtet.** `username` wird jetzt ebenfalls
  geschwärzt, und für read-only-Touch-Setups ohne Passwort erscheint kein
  irreführender `REDACTED`-Eintrag mehr.

**Bugfix:** Die Tests für `inactive_nights()`/`avg_active_minutes()`
verwendeten feste Kalenderdaten, die aus dem rollenden 7-Tage-Fenster fielen,
sobald sie älter als 7 Tage waren. Auf relative Zeitstempel umgestellt.

4 neue Härtungstests. Vollständige Suite: 471/471 Tests grün.

### Neu: Filter-RPM-Drift-Diagnose (flex, Community-Beitrag)

Auf Basis eines Hinweises von **Torsten600**: zunehmender Filterwiderstand
zwingt die EC-Motoren bei gleicher Soll-Stufe zu höherer Drehzahl, um den
Volumenstrom zu halten. Das ist ein früherer Indikator für Filterverstopfung
als das feste zeitbasierte Filterintervall — relevant besonders in
Umgebungen mit hoher Staub- oder Pollenlast.

`filter_rpm_drift_pct` vergleicht die aktuelle RPM (bei Stufe 3) gegen die bei
der Inbetriebnahme erfasste Referenz-RPM (Register 40519/40521). Da diese
Referenz nur für Stufe 3 gilt, liefert der Sensor bei jeder anderen Stufe
bewusst `None` statt eines irreführenden Wertes. `filter_rpm_drift_warning`
feuert ab einer Abweichung von 8% (`FILTER_RPM_DRIFT_WARN_PCT`).

Beide neuen Entities sind standardmäßig deaktiviert und nur für `profi-air
flex/flat` Geräte verfügbar (Modbus-Protokoll).

### Klarstellung: Modbus-Registeradressen für Fan-RPM bestätigt

Im Rahmen der Community-Verifikation wurde ein gemeldeter Unterschied bei
den Fan-RPM-Registern (Vorschlag: Offset 162/164) gegen die offizielle
Fränkische-Modbus-XML-Dokumentation abgeglichen. Die Dokumentation bestätigt
die bereits implementierten Offsets **100/102** — keine Code-Änderung an
dieser Stelle. Die Diskrepanz wird mit dem Community-Mitwirkenden geklärt
(möglicher Firmware-Versionsunterschied).

### Tests (Stand dieser Ergänzung)

7 neue Tests für `filter_rpm_drift_pct`/`filter_rpm_drift_warning`, inklusive
des kritischen Edge-Cases "nur bei Stufe 3 gültig" und der A/B-Schalter-
Zuordnung. Vollständige Suite: 460/460 Tests grün.

### Neu: Filterverstopfungs-Verdacht (Touch + Flex, self-calibrating)

Torstens Beobachtung (zunehmender Filterwiderstand → höhere RPM bei gleicher
Stufe) ist nicht auf Modbus-Geräte mit Inbetriebnahme-Referenzregister
beschränkt — das physikalische Prinzip gilt für jedes Gerät mit Volumenstrom-
regelung. Die bereits vorhandene selbstkalibrierende RPM-Baseline pro
Stufe+Saison deckte bisher nur die entgegengesetzte Richtung ab.

**Bugfix:** `rpm_anomaly` dokumentierte eine Mindest-Stichprobengröße
(`MIN_N_RPM=500`) vor der ersten Warnung, prüfte diese aber nirgends im Code
— `WelfordEMA.z_score()` liefert bereits ab `n=2` einen Wert. Auf frischen
Installationen konnte die Warnung dadurch voreilig und potenziell falsch
feuern. Ein neues `_last_rpm_established`-Flag verfolgt jetzt korrekt, ob die
für den letzten Z-Score verwendete Baseline tatsächlich `MIN_N_RPM` Samples
erreicht hat.

**Neu:** `filter_clogging_suspected` ergänzt `rpm_anomaly` um die fehlende
Richtung (RPM signifikant *über* statt *unter* der Baseline). Beide nutzen
dieselbe Stufe+Saison-Baseline, sind aber bewusst getrennte Entities, da
unterschiedliche Ursache (Filter vs. Motor/Lager) und Handlungsempfehlung.
Funktioniert identisch für Touch- und Flex-Geräte — im Gegensatz zum
flex-spezifischen `filter_rpm_drift_pct` (fester Inbetriebnahme-Referenzwert,
nur für Stufe 3 gültig) deckt diese Diagnose alle vier Stufen ab und passt
sich automatisch an saisonale Luftdichteschwankungen an.

7 neue Tests in `test_phase7_rpm_diagnostics.py`, davon 3 explizite
Regressionstests für den `MIN_N_RPM`-Bug. Vollständige Suite: 467/467 Tests grün.

---

## [2.0.2] – 2026-06



### Fix: Nachtkühlungs-Erfolgsmessung komplett überarbeitet

**Bug:** Die session-basierte Erkennung (Stufe-4-Start bis Stufe-4-Ende)
schloss eine Session bereits beim ersten Poll der `fan_at_level_4=False`
zeigte. Da das Gerät nach ca. 2h intern auf eine niedrigere Stufe zurückfällt
und die HA-Automation dies binnen 1–11 Sekunden korrigiert, konnte ein
30s-Poll zufällig in dieses kurze Korrekturfenster fallen — die Nacht wurde
dadurch in mehrere kleine Fragmente zerrissen, von denen keines die
Mindestschwelle (0.5K) erreichte. Folge: `night_cooling_last_k` blieb
wochenlang „Unbekannt" trotz tatsächlich wirksamer Nachtkühlung.

**Fix:** `NightCoolingTracker` misst jetzt im festen Zeitfenster 22:00–07:00
Uhr direkt die Netto-Temperaturdifferenz, unabhängig von der Anzahl
zwischenzeitlicher kurzer Unterbrechungen.

**Zusätzlicher Guard:** Eine Nacht wird nur dann als Kühlerfolg gewertet,
wenn Stufe 4 im Fenster mindestens einmal aktiv war — reine natürliche
nächtliche Abkühlung ohne jede Aktivität zählt nicht als Erfolg, egal wie
groß das gemessene Delta ist.

### Neu: Aktivitäts- und Bypass-Korrelation statt reinem Delta-K

Der reine Temperaturabfall sagt nichts darüber aus, ob die Kühlstrategie
tatsächlich wirksam war oder ob die Bypass-Klappe mitgespielt hat. Neue
Metriken pro Nacht:

- **Effizienz (K/h)** — trennt echten Kühlerfolg von langer Laufzeit mit
  schwachem Ergebnis
- **Bypass-Offen-Anteil** während der aktiven Kühlzeit — deckt eine
  geschlossene oder pendelnde Bypass-Klappe auf, selbst wenn Stufe 4 lief
- **Thermisches Potenzial** (Ø T_Abluft − T_Außenluft während aktiver
  Kühlzeit) — zeigt ob die Nacht überhaupt geeignet war

### Neu: Automations-Gesundheitsmetriken

- `night_cooling_inactive_nights_7d` — Anzahl Nächte ohne jede Stufe-4-
  Aktivität in den letzten 7 Tagen. Direkte Sichtbarkeit für genau das
  Problem das den ursprünglichen Bug über Wochen verschleiert hat.
- `night_cooling_7d_avg_active_minutes` — Trend der aktiven Laufzeit über
  alle Nächte, auch ohne Kühlerfolg. Frühindikator für Automatisierungs-
  probleme, bevor sie sich im K-Wert zeigen.

### Sensor-Struktur überarbeitet

Detailwerte zum letzten Ereignis (aktive Minuten, Bypass-Anteil, thermisches
Potenzial) sind jetzt Attribute auf `night_cooling_last_k` statt eigene
Sensoren — der Recorder führt für Attribute keine Langzeitstatistik, was für
diese punktuellen Kontextwerte korrekt ist. Trend-relevante Werte
(`night_cooling_7d_avg_k`, `night_cooling_7d_avg_efficiency`,
`night_cooling_inactive_nights_7d`, `night_cooling_7d_avg_active_minutes`)
bleiben eigene Sensoren mit voller Recorder-Historie.

Alle neuen Sensoren sind standardmäßig deaktiviert (`entity_registry_enabled_default=False`).

### Tests

10 neue Tests in `test_phase6_night_cooling.py`, darunter ein expliziter
Regressionstest der das beobachtete Rückfall-Muster (kurze Unterbrechungen
durch Geräte/Automation-Korrekturzyklus) simuliert und verifiziert dass die
Session dadurch nicht mehr fragmentiert wird. Vollständige Suite: 453/453 Tests grün.

---

## [2.0.1] – 2026-06

### Neu: Lüftungsstufen-Steuerung für flex/flat

`async_set_level()` ist jetzt implementiert (zuvor `NotImplementedError`).
`prmRomIdxSpeedLevel` ist als UINT32 dokumentiert (2×16-Bit-Register,
40325+40326) — FC06 (Write Single Register) kann nur ein 16-Bit-Wort
schreiben und scheitert daher erwartungsgemäß; FC16 (Write Multiple
Registers) schreibt beide Wörter atomar, exakt das Muster das bereits für
Modus, Filter-Reset, Alarm-Clear und Filter-Intervall verwendet wird. Die
Implementierung wechselt automatisch in den Manual-Mode, falls das Gerät
sich in einem anderen Betriebsmodus befindet (Stufenänderungen werden laut
Gerätedokumentation nur im Manual-Mode übernommen).

Die Fan-Entity ist jetzt für flex/flat-Geräte verfügbar — der bisherige
Protocol-Guard in `fan.py` wurde entfernt, da `KWLFan` ohne Änderung für
beide Coordinator-Typen funktioniert.

> **Hinweis:** Implementiert nach dokumentiertem Register-Verhalten, noch
> nicht an echter flex/flat-Hardware validiert. Feedback von Testern
> willkommen.

### Behoben

- **Diagnose-Genauigkeit beim Setup (flex/flat):** Drei zuvor identische
  Fehlermeldungen ("Nicht erreichbar") sind jetzt unterscheidbar:
  TCP-Verbindung fehlgeschlagen, verbunden aber keine Antwort auf
  Register-Abfrage (`modbus_no_response` — deutet auf deaktiviertes
  Modbus TCP oder falsche Slave-ID hin), und verbunden mit unbekanntem
  Gerätetyp-Code (`unknown_device_type`, zeigt den Code direkt an).
- **Ungefangene Exception bei Verbindungs-Timeout (touch):** `_fetch_device_info`
  und `_test_auth` fingen nur `aiohttp.ClientError` ab. Ein Timeout (Gerät
  antwortet gar nicht, z. B. bei nicht erreichbarer IP) wirft
  `asyncio.TimeoutError`, was kein `ClientError` ist — die Exception lief
  unbehandelt durch und HA zeigte "Unknown error occurred" statt einer
  brauchbaren Meldung. Beide Funktionen fangen jetzt zusätzlich
  `TimeoutError` ab.
- **Modell-Selektor zeigte Rohwerte:** Die Options-Flow-Modellauswahl zeigte
  `profi_air_250`/`profi_air_400` statt Klarnamen. Auf `SelectSelector` mit
  `MODEL_DISPLAY`-Labels umgestellt.
- **`night_cooling_last_k`/`night_cooling_7d_avg_k` zeigten wochenlang
  "Unbekannt":** Diese Sensoren haben erst nach dem ersten qualifizierenden
  Nachtkühlungs-Ereignis einen Wert (Stufe 4 + messbarer Temperaturabfall).
  Jetzt standardmäßig deaktiviert, analog zu den anderen Analytics-Sensoren
  mit Einlaufzeit.

### Bekannte offene Punkte

- Watt-Messwerte (Klammermessung) für profi-air 250 flex und 360 flex stehen
  weiterhin aus.

---

## [2.0.0] – 2026-06

### Neu: profi-air flex und flat Unterstützung (Modbus TCP)

Diese Version fügt Unterstützung für drei neue Gerätefamilien hinzu, die über
Modbus TCP kommunizieren anstatt HTTP/XML:

| Gerät | Protokoll | Status |
|---|---|---|
| profi-air 250 touch | HTTP XML | ✅ Unverändert |
| profi-air 400 touch | HTTP XML | ✅ Unverändert |
| profi-air 250 flex | Modbus TCP | ✅ Vollständig |
| profi-air 360 flex | Modbus TCP | ✅ Vollständig |
| profi-air 180 flat | Modbus TCP | ⚠️ Experimentell |

#### Neue Entities für flex/flat

**Sensoren:** Betriebsmodus, Alarm, Raumtemperatur (T5), VOC, relative Feuchte,
CO₂, Vorheizregister-Auslastung, Bypass-Schwellenwerte, Gesamtbetriebsstunden,
Abluft-/Zuluft-RPM (flex-spezifisch)

**Steuerung:** Betriebsmodus-Select (Manuell, Bedarfsgesteuert, Wochenprogramm,
Urlaub, Sommer, Nacht, Kaminbetrieb), Filterintervall-Eingabe (30–360 Tage),
Alarm quittieren, Filterfehler bestätigen

**Diagnose:** Bypass-Leckage, Motor-Asymmetrie, Frost-Risiko, Bypass-Empfehlung
(alle shared mit touch)

**Lüftungsstufen-Steuerung** (Lüfter-Entity) für flex ist noch **nicht verfügbar**
— das FC16-Schreibformat für Stufenänderungen wird noch bestätigt.
Kommt als v2.0.1 sobald bestätigt.

#### Polling-Strategie (Modbus)

Zweiteiliges Polling: operative Register (Temperaturen, RPM, Stufe, Alarm,
Modus) bei jedem Poll-Zyklus; quasi-statische Register (Filterlaufzeit,
Bypass-Schwellenwerte, Betriebsstunden) alle 10 Zyklen (~5 min bei 30 s
Standardintervall). Schreibbefehle lösen sofort einen Refresh aus.

#### Setup

Protokoll-Erkennung vollautomatisch: HTTP-Probe zuerst (touch), dann Modbus-
Probe (flex). Kein manuelles Protokoll-Auswählen nötig.

Installateur-Zugangsdaten für touch-Geräte sind jetzt optional — "Überspringen"
ermöglicht Lese-only-Betrieb ohne Installer-Passwort.

---

### Geändert

- **Lüfter-Entity** (touch): Anzeigename ist jetzt der Gerätename ohne Suffix
  "Lüftung" (`_attr_name = None`, HA-Hauptentity-Muster)
- **Config Flow VERSION**: 3 → 4 (automatische Migration bestehender Einträge)
- **Options Flow**: Protokoll-bewusst — flex zeigt optionale Watt-Felder ohne
  Pflichtmodus, touch behält bisherigen Modell-Selektor

### Migration (v1.4.x → v2.0.0)

Bestehende touch-Einträge werden automatisch migriert:
1. `CONF_PROTOCOL = "http"` wird in `entry.data` ergänzt
2. Fan-Entity-ID `fan.{model}_fan` → `fan.{model}` (falls vorhanden)

Kein manueller Eingriff nötig. Die Migration läuft beim ersten Start nach dem Update.

---

## [1.4.0] – 2025

### Neu

- Self-kalibrierende Analytics-Engine (`KWLAnalytics`) mit Welford-Algorithmus
- Dynamische Leistungsberechnung (EC-Motor-Modell P = P_base + k × (n/n_ref)³)
- Diagnostik-Entities: Bypass-Leckage, Motor-Asymmetrie, Bypass-Empfehlung
- Gerätemodell-Auswahl (250 touch / 400 touch) im Options Flow
- Vollständige DE/EN Übersetzungsunterstützung
- Sommer/Winter-Baselines (48h-EMA Außentemperatur, 10°C Schwelle)
- Erste-Winter-Alarmierung für ε_exhaust und Energiebilanz

---

## [1.3.1] – 2025

### Neu

- Abgeleitete Diagnose-Sensoren (Wärmerückgewinnungsgrad, Frost-Risiko)
- Options Flow mit Scan-Intervall und Watt-Konfiguration
- Übersetzungen DE/EN
- Automation-Beispiele in der Dokumentation

---

## [1.1.x] – 2025

### Behoben

- Kritische `AttributeError`-Regression bei fehlenden XML-Tags behoben
- Robusteres XML-Parsing bei unvollständigen Antworten

---

## [1.0.0] – 2024

### Erstveröffentlichung

- Unterstützung für profi-air 250/400 touch (HTTP XML)
- Grundlegende Sensor-Entities (Temperaturen, RPM, Lüftungsstufe)
- Lüfter-Entity mit Stufen 1–4
- Config Flow mit Installateur-Authentifizierung
- HACS-Distribution
