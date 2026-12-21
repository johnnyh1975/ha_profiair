"""Guard-Tests fuer disclosure.yaml (https://ha-barkley.github.io/disclosure/).

Die Datei sagt, womit sich die Integration verbindet. Sie muss zum Schema
passen (CI: scripts/check_disclosure.py) und zum Code: Ports, Verschluesselung,
keine Cloud, keine Telemetrie, Uhr-Sync nur per Option.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import yaml

_ROOT = Path(__file__).resolve().parent.parent
_DISC = yaml.safe_load((_ROOT / "disclosure.yaml").read_text(encoding="utf-8"))
_SRC = _ROOT / "custom_components" / "kwl_fraenkische"


class TestFile:
    def test_schema_is_the_pinned_copy(self):
        digest = hashlib.sha256((_ROOT / ".github" / "disclosure.schema.json").read_bytes()).hexdigest()
        assert digest in (_ROOT / "scripts" / "check_disclosure.py").read_text(encoding="utf-8")

    def test_matches_schema_when_jsonschema_is_available(self):
        try:
            import jsonschema
        except ImportError:
            return
        schema = json.loads((_ROOT / ".github" / "disclosure.schema.json").read_text(encoding="utf-8"))
        errors = list(jsonschema.Draft202012Validator(schema).iter_errors(_DISC))
        assert not errors, [e.message for e in errors]

    def test_ci_runs_the_check(self):
        wf = (_ROOT / ".github" / "workflows" / "validate.yml").read_text(encoding="utf-8")
        assert "python scripts/check_disclosure.py" in wf


class TestMatchesCode:
    def test_every_connection_is_local_unencrypted_and_set_at_setup(self):
        for c in _DISC["connections"]:
            assert c["destination_set_by"] == "setup"
            assert c["run_by"] == "user" and c["network"] == "home"
            assert c["encrypted"] == "never"
            assert "destination" not in c  # kein fester Host im Code

    def test_modbus_port_is_the_default_in_const(self):
        const = (_SRC / "const.py").read_text(encoding="utf-8")
        port = int(re.search(r"DEFAULT_MODBUS_PORT\s*=\s*(\d+)", const).group(1))
        assert port in {c.get("port") for c in _DISC["connections"]}

    def test_no_http_url_in_code_points_to_a_fixed_host(self):
        # Alle URLs im Code werden aus dem Setup-Host gebaut (f"http://{host}...").
        for f in _SRC.glob("*.py"):
            for line in f.read_text(encoding="utf-8").splitlines():
                m = re.search(r"https?://([^/\s\"'{]+)", line)
                if m and not line.lstrip().startswith(("#", '"""', "``")):
                    assert m.group(1) in {"home-assistant.io", "github.com", "hacs.xyz"} or "{" in line, (f.name, line)

    def test_clock_write_is_an_off_by_default_setting(self):
        clock = next(c for c in _DISC["connections"] if "time.htm" in c["purpose"] and "Writes" in c["purpose"])
        assert clock["when"] == "setting" and clock["on_by_default"] is False

    def test_installer_credentials_are_declared_and_sent_only_to_the_unit(self):
        cred = _DISC["credentials"]
        assert len(cred) == 1 and cred[0]["sent_to"] == ["setup_address"]
        assert any(c.get("sends") == ["credentials"] for c in _DISC["connections"])

    def test_nothing_else_leaves_the_network(self):
        for key in ("pages", "login_tokens", "home_assistant_access", "telemetry",
                    "compiled_code", "runtime_downloads"):
            assert _DISC[key] == [], key
