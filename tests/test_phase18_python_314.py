"""CI läuft auf Python 3.14 gegen das aktuelle Home Assistant (hacs.json verlangt 2026.3.0+)."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

_ROOT = Path(__file__).resolve().parent.parent
_WF = _ROOT / ".github" / "workflows"


def _pins() -> dict[str, str]:
    pins = {}
    for line in (_ROOT / "requirements-test-frozen.txt").read_text(encoding="utf-8").splitlines():
        m = re.fullmatch(r"([A-Za-z0-9_.-]+)==(\S+)", line.strip())
        if m:
            pins[m.group(1).lower()] = m.group(2)
    return pins


def test_all_workflows_use_python_314():
    found = 0
    for path in _WF.glob("*.yml"):
        wf = yaml.safe_load(path.read_text(encoding="utf-8"))
        for job in wf["jobs"].values():
            for step in job.get("steps", []):
                if str(step.get("uses", "")).startswith("actions/setup-python@"):
                    found += 1
                    assert step["with"]["python-version"] == "3.14", path.name
    assert found >= 6


def test_homeassistant_pin_is_at_least_the_declared_minimum():
    declared = json.loads((_ROOT / "hacs.json").read_text(encoding="utf-8"))["homeassistant"]

    def key(v: str) -> tuple[int, ...]:
        return tuple(int(x) for x in re.findall(r"\d+", v)[:3])

    assert key(_pins()["homeassistant"]) >= key(declared)


def test_aiohttp_pin_is_listed_for_scanners():
    assert "aiohttp" in _pins()


def test_homeassistant_in_the_test_environment_matches_the_pin():
    # Läuft nur, wenn das echte Paket installiert ist (CI und lokale venv).
    from importlib.metadata import version

    assert version("homeassistant") == _pins()["homeassistant"]


def test_interpreter_is_new_enough_for_the_pinned_homeassistant():
    # homeassistant 2026.3+ verlangt Python >= 3.14.2.
    assert sys.version_info >= (3, 14, 2)
