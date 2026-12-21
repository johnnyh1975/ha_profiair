"""Guard tests für die gehärtete CI (Pins, Token-Rechte, Release-Tag, Repo-Dateien)."""
from __future__ import annotations

import importlib.util
import re
from pathlib import Path

import pytest
import yaml

_ROOT = Path(__file__).resolve().parent.parent
_WF = _ROOT / ".github" / "workflows"
_WORKFLOWS = sorted(_WF.glob("*.yml"))


def _load(path: Path) -> dict:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data


def _steps(wf: dict):
    for job in wf["jobs"].values():
        yield from job.get("steps", [])


class TestWorkflows:
    def test_workflows_found(self):
        assert {p.name for p in _WORKFLOWS} >= {"validate.yml", "release.yml", "codeql.yml"}

    @pytest.mark.parametrize("path", _WORKFLOWS, ids=lambda p: p.name)
    def test_every_action_is_pinned_to_a_commit_sha_with_version_comment(self, path):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            m = re.match(r"\s*(?:- )?uses:\s*(\S+)(.*)$", line)
            if not m or m.group(1).startswith("./"):
                continue
            ref = m.group(1).rsplit("@", 1)
            assert len(ref) == 2 and re.fullmatch(r"[0-9a-f]{40}", ref[1]), (
                f"{path.name}:{number} nicht auf eine Commit-SHA gepinnt: {m.group(1)}"
            )
            assert m.group(2).strip().startswith("# "), (
                f"{path.name}:{number} Versionskommentar fehlt"
            )

    @pytest.mark.parametrize("path", _WORKFLOWS, ids=lambda p: p.name)
    def test_top_level_permissions_are_read_only(self, path):
        assert _load(path)["permissions"] == {"contents": "read"}

    def test_only_release_and_codeql_jobs_raise_permissions(self):
        raised = {}
        for path in _WORKFLOWS:
            for name, job in _load(path)["jobs"].items():
                if "permissions" in job:
                    raised[f"{path.name}:{name}"] = job["permissions"]
        assert set(raised) == {
            "release.yml:package-and-release",
            "codeql.yml:analyze",
        }
        assert raised["release.yml:package-and-release"] == {
            "contents": "write", "id-token": "write", "attestations": "write",
        }
        assert raised["codeql.yml:analyze"] == {
            "security-events": "write", "contents": "read",
        }

    @pytest.mark.parametrize("path", _WORKFLOWS, ids=lambda p: p.name)
    def test_checkouts_do_not_persist_credentials(self, path):
        found = 0
        for step in _steps(_load(path)):
            if str(step.get("uses", "")).startswith("actions/checkout@"):
                found += 1
                assert step.get("with", {}).get("persist-credentials") is False
        assert found >= 1

    def test_codeql_scans_workflows_too(self):
        init = next(
            s for s in _steps(_load(_WF / "codeql.yml"))
            if str(s.get("uses", "")).startswith("github/codeql-action/init@")
        )
        assert "actions" in [x.strip() for x in init["with"]["languages"].split(",")]

    def test_private_data_job_exists(self):
        assert "private-data" in _load(_WF / "validate.yml")["jobs"]


class TestRelease:
    def _wf(self):
        return _load(_WF / "release.yml")

    def test_tag_reaches_the_shell_only_through_env_and_is_validated_first(self):
        steps = self._wf()["jobs"]["package-and-release"]["steps"]
        derive = next(s for s in steps if s.get("id") == "version")
        assert "inputs.tag" in derive["env"]["TAG"]
        assert "inputs." not in derive["run"] and "github.event" not in derive["run"]
        assert "^v[0-9]+" in derive["run"] and "exit 1" in derive["run"]
        # Kein früherer Schritt darf das Tag oder dessen Ausgaben verwenden.
        idx = steps.index(derive)
        for earlier in steps[:idx]:
            blob = str(earlier.get("run", "")) + str(earlier.get("with", ""))
            assert "inputs.tag" not in blob and "steps.version" not in blob

    def test_no_script_interpolates_workflow_inputs_directly(self):
        for step in _steps(self._wf()):
            run = str(step.get("run", ""))
            assert "${{ inputs." not in run and "${{ github.event." not in run
            assert "${{ github.ref" not in run

    def test_no_pip_cache_in_release_job(self):
        for step in _steps(self._wf()):
            if str(step.get("uses", "")).startswith("actions/setup-python@"):
                assert "cache" not in step.get("with", {})

    def test_provenance_is_attested_before_the_release_is_created(self):
        steps = self._wf()["jobs"]["package-and-release"]["steps"]
        uses = [str(s.get("uses", "")).split("@")[0] for s in steps]
        assert uses.index("actions/attest-build-provenance") < uses.index(
            "softprops/action-gh-release"
        )
        attest = steps[uses.index("actions/attest-build-provenance")]
        assert "ha-profiair.zip" in attest["with"]["subject-path"]

    def test_release_is_cut_from_the_checked_out_commit(self):
        gh = next(
            s for s in _steps(self._wf())
            if str(s.get("uses", "")).startswith("softprops/action-gh-release@")
        )
        assert gh["with"]["target_commitish"] == "${{ github.sha }}"

    def test_release_refuses_a_commit_that_is_not_on_main(self):
        steps = self._wf()["jobs"]["package-and-release"]["steps"]
        checkout = next(s for s in steps if str(s.get("uses", "")).startswith("actions/checkout@"))
        assert checkout["with"]["fetch-depth"] == 0
        derive = next(s for s in steps if s.get("id") == "version")
        guard = next(s for s in steps if "is not on main" in str(s.get("run", "")))
        assert "merge-base --is-ancestor" in guard["run"]
        assert "origin/main" in guard["run"]
        # Das Tag kommt nur ueber env, nie direkt ins Skript.
        assert guard["env"]["TAG"] == "${{ steps.version.outputs.tag }}"
        assert "${{" not in guard["run"]
        # Direkt nach der Tag-Pruefung, vor Manifest-Check, Tests und Packaging.
        assert steps.index(guard) == steps.index(derive) + 1

    def test_all_codeql_action_steps_use_the_same_version(self):
        text = (_WF / "codeql.yml").read_text(encoding="utf-8")
        refs = set(re.findall(r"github/codeql-action/[a-z-]+@([0-9a-f]{40}) # (v[\d.]+)", text))
        assert len(refs) == 1, refs

    def test_dependabot_bumps_codeql_action_steps_together(self):
        cfg = yaml.safe_load((_ROOT / ".github" / "dependabot.yml").read_text(encoding="utf-8"))
        gha = next(u for u in cfg["updates"] if u["package-ecosystem"] == "github-actions")
        assert "github/codeql-action/*" in gha["groups"]["codeql-action"]["patterns"]


class TestRepositoryFiles:
    def test_dependabot_waits_a_week_for_new_releases(self):
        cfg = yaml.safe_load((_ROOT / ".github" / "dependabot.yml").read_text(encoding="utf-8"))
        assert len(cfg["updates"]) >= 2
        for entry in cfg["updates"]:
            assert entry["cooldown"]["default-days"] == 7

    def test_homeassistant_and_aiohttp_are_bumped_together(self):
        cfg = yaml.safe_load((_ROOT / ".github" / "dependabot.yml").read_text(encoding="utf-8"))
        pip = next(e for e in cfg["updates"] if e["package-ecosystem"] == "pip")
        assert "ignore" not in pip
        patterns = pip["groups"]["home-assistant"]["patterns"]
        assert set(patterns) == {"homeassistant", "aiohttp"}

    def test_security_policy_points_to_private_reporting(self):
        text = (_ROOT / "SECURITY.md").read_text(encoding="utf-8")
        assert "security/advisories/new" in text
        assert "no cloud" in text.lower()
        assert "unencrypted" in text

    def test_issue_chooser_has_no_blank_issues_and_links_private_report(self):
        cfg = yaml.safe_load(
            (_ROOT / ".github" / "ISSUE_TEMPLATE" / "config.yml").read_text(encoding="utf-8")
        )
        assert cfg["blank_issues_enabled"] is False
        assert any("security/advisories/new" in c["url"] for c in cfg["contact_links"])

    def test_gitignore_keeps_secrets_out(self):
        lines = (_ROOT / ".gitignore").read_text(encoding="utf-8").split()
        for pattern in (".env*", "*.pem", "*.key", "__pycache__/"):
            assert pattern in lines


def _private_data():
    spec = importlib.util.spec_from_file_location(
        "check_private_data", _ROOT / "scripts" / "check_private_data.py"
    )
    mod = importlib.util.module_from_spec(spec)
    import sys

    sys.modules["check_private_data"] = mod  # dataclass braucht das Modul
    spec.loader.exec_module(mod)
    return mod


def _ip(*parts):
    """Adresse aus Teilen: der Check darf an dieser Testdatei nicht selbst anschlagen."""
    return ".".join(parts)


class TestPrivateDataCheck:
    def _cats(self, text):
        return _private_data().categories(text)

    def test_private_addresses_are_found(self):
        assert self._cats(f"host = '{_ip('192', '168', '1', '20')}'") == ["private IPv4 address"]
        assert self._cats(f"host = '{_ip('10', '0', '0', '5')}'") == ["private IPv4 address"]

    def test_documentation_ranges_and_public_addresses_pass(self):
        assert self._cats("host = '192.0.2.10' ; dns 8.8.8.8") == []

    def test_mac_addresses(self):
        assert self._cats("mac = '" + ":".join(("3c", "61", "05", "12", "34", "56")) + "'") == ["MAC address"]
        assert self._cats("mac = 'aa:bb:cc:dd:ee:ff'") == []

    def test_emails_and_tokens(self):
        assert self._cats("me = 'person" + "@" + "gmail.com'") == ["e-mail address"]
        assert self._cats("me = 'person@example.com'") == []
        assert self._cats("t = 'ghp_" + "a" * 30 + "'") == ["GitHub token"]

    def test_only_added_lines_are_looked_at(self):
        mod = _private_data()
        diff = (
            "--- a/x.py\n+++ b/x.py\n@@ -1,2 +1,2 @@\n"
            f"-old = '{_ip('192', '168', '1', '1')}'\n+new = '192.0.2.1'\n ctx = '{_ip('192', '168', '1', '2')}'\n"
        )
        assert mod.find(mod.added_lines(diff)) == []

    def test_findings_never_contain_the_value(self):
        mod = _private_data()
        finding = mod.Finding("a.py", 1, "private IPv4 address")
        assert "192" not in repr(finding)
