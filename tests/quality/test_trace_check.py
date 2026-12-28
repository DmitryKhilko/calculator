"""Проверка механизма обнаружения изменений без модификации рабочих файлов."""

import copy
from pathlib import Path
import shutil

import pytest

from scripts.trace_check import collect, compare, digest, paths, valid_identifier, ROOT


# trace-unit: test:quality.test_extraction | verifies: NFR-006 ADR-004
def test_extraction():
    snapshot = collect(ROOT)
    nodes = snapshot["nodes"]
    for identifier in ("FR-CALC-ADD-001", "AC-CALC-ADD-001", "code:domain.add", "test:api.test_add"):
        assert identifier in nodes
        assert len(nodes[identifier]["sha256"]) == 64


# trace-unit: test:quality.test_impact | verifies: NFR-006 ADR-004
def test_impact():
    old = collect(ROOT)
    new = copy.deepcopy(old)
    new["nodes"]["FR-CALC-ADD-001"]["sha256"] = digest("Изменённый контракт")
    modified, affected = compare(old, new)
    assert "FR-CALC-ADD-001" in modified
    assert "AC-CALC-ADD-001" in affected
    assert "code:domain.add" in affected
    assert "test:api.test_add" in affected


# trace-unit: test:quality.test_reverse_impact | verifies: NFR-006 ADR-004
def test_reverse_impact():
    old = collect(ROOT)
    new = copy.deepcopy(old)
    new["nodes"]["code:domain.add"]["sha256"] = digest("Изменённая реализация")
    modified, affected = compare(old, new)
    assert "code:domain.add" in modified
    assert "FR-CALC-ADD-001" in affected
    assert "test:api.test_add" in affected


# trace-unit: test:quality.test_id_schema | verifies: NFR-006 ADR-004
@pytest.mark.parametrize(("identifier", "expected"), [
    ("BR-028", True), ("BR-COUNTRY-001", True), ("FR-COUNTRY-CREATE-001", True),
    ("F-CALC", True), ("SF-CALC-SUB", True), ("SF-G-PAG", True),
    ("FR-G-PAG-001", True), ("AC-CALC-001", True),
    ("BR-CALC-ADD-001", False), ("SR-CALC-001", False),
    ("FR-001", False), ("AC-G-001", False), ("BG-1", False), ("F-CALC-001", False),
])
def test_id_schema(identifier, expected):
    assert valid_identifier(identifier) == expected


# trace-unit: test:quality.test_real_file_change | verifies: NFR-006 ADR-004
def test_real_file_change(tmp_path):
    for source in paths(ROOT):
        target = tmp_path / source.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    old = collect(tmp_path)
    requirement = tmp_path / "docs/requirements/features/calc/system-requirements.md"
    text = requirement.read_text(encoding="utf-8")
    requirement.write_text(text.replace("вычислить точную сумму", "вычислить изменённую сумму"), encoding="utf-8")
    current = collect(tmp_path)
    changed, affected = compare(old, current)
    assert "FR-CALC-ADD-001" in changed
    assert "code:domain.add" in changed or "code:domain.add" in affected
    assert "test:api.test_add" in changed or "test:api.test_add" in affected
    requirement.write_text(requirement.read_text(encoding="utf-8").replace("SF-CALC-ADD, BR-001", "SF-CALC-UNKNOWN, BR-001"), encoding="utf-8")
    with pytest.raises(ValueError, match="SF-CALC-UNKNOWN"):
        collect(tmp_path)
