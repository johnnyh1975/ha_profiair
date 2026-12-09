"""Guard-Tests fuer die Dokumentationsstruktur (README als Einstiegsseite).

- README ist kurz und verweist auf docs/; alle relativen Links und Anker
  aufloesbar, Bilder vorhanden
- Zusagen aus dem HACS-Review bleiben dokumentiert (kein echter Nur-Lesen-
  Modus bei touch, Geraeteuhr standardmaessig aus)
- Entity-IDs in den Docs entsprechen den real registrierten
  (kein Rueckfall auf `fan.profi_air_400_fan` u. a.)
"""
from __future__ import annotations

import re
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
_README = _ROOT / "README.md"
_DOCS = _ROOT / "docs"
_DOC_FILES = [_README, _DOCS / "USER_GUIDE.md", _DOCS / "REFERENCE.md", _DOCS / "COMPATIBILITY.md"]

_LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")
_IMG = re.compile(r"!\[[^\]]*\]\(([^)\s]+)\)")


def _slug(heading: str) -> str:
    s = heading.strip().lower()
    s = re.sub(r"[^\w\s-]", "", s, flags=re.UNICODE)
    return s.replace(" ", "-")


def _anchors(path: Path) -> set[str]:
    out = set()
    in_code = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("```"):
            in_code = not in_code
        if not in_code:
            m = re.match(r"#{1,6}\s+(.*)", line)
            if m:
                out.add(_slug(m.group(1)))
    return out


class TestReadmeIsLanding:
    def test_readme_is_short(self):
        n = len(_README.read_text(encoding="utf-8").splitlines())
        assert n <= 250, f"README has {n} lines; details belong in docs/"

    def test_docs_files_exist(self):
        for f in _DOC_FILES:
            assert f.is_file(), f

    def test_readme_links_every_doc(self):
        t = _README.read_text(encoding="utf-8")
        for name in ("USER_GUIDE.md", "REFERENCE.md", "COMPATIBILITY.md"):
            assert f"docs/{name}" in t

    def test_readme_has_no_stale_changelog_copy(self):
        t = _README.read_text(encoding="utf-8")
        assert "### v2.0.2" not in t and "## Changelog" not in t


class TestLinks:
    def test_relative_links_and_anchors_resolve(self):
        problems = []
        for f in _DOC_FILES + [_DOCS / "lite-rest.md", _DOCS / "flex-modbus.md"]:
            text = f.read_text(encoding="utf-8")
            text = re.sub(r"```.*?```", "", text, flags=re.S)
            for target in _LINK.findall(text):
                if target.startswith(("http://", "https://", "mailto:")):
                    continue
                path, _, anchor = target.partition("#")
                dest = (f.parent / path).resolve() if path else f
                if not dest.exists():
                    problems.append(f"{f.name}: {target} (missing file)")
                    continue
                if anchor and dest.suffix == ".md" and anchor not in _anchors(dest):
                    problems.append(f"{f.name}: {target} (missing anchor)")
        assert not problems, problems

    def test_images_exist(self):
        for f in _DOC_FILES:
            for target in _IMG.findall(f.read_text(encoding="utf-8")):
                if target.startswith("http"):
                    continue
                assert (f.parent / target).resolve().is_file(), (f.name, target)


class TestPromisesStayDocumented:
    def test_readme_states_write_behaviour(self):
        t = _README.read_text(encoding="utf-8")
        assert "no true read-only mode" in t
        assert "Set device clock from Home Assistant" in t
        assert "Off by default" in t

    def test_reference_documents_clock_option(self):
        t = (_DOCS / "REFERENCE.md").read_text(encoding="utf-8")
        assert "## Options and calibration" in t
        assert "### Set device clock from Home Assistant" in t

    def test_screenshots_are_labelled_as_simulated(self):
        t = _README.read_text(encoding="utf-8")
        assert "simulated" in t.lower()


class TestEntityIds:
    def test_no_stale_entity_ids(self):
        text = "\n".join(f.read_text(encoding="utf-8") for f in _DOC_FILES)
        for stale in (
            "profi_air_400_fan",
            "profi_air_250_fan",
            "kalibrierung_",
            "bypass_schwelle_",
            "party_timer_nachlauf",
            "filterfehler_bestaetigen",
            "baselines_zuruecksetzen",
        ):
            assert stale not in text, stale
