"""Консервативный контроль целостности и актуальности. Не заменяет эксперта."""

from __future__ import annotations

import argparse
from collections import defaultdict, deque
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
BASELINE_REL = Path("artifacts/traceability/baseline.json")
SCHEMA = "calculator-trace-0.1"
REQ = re.compile(r"^## ((?:BG|CON|BR|F|SF|UC|FR|NFR|DR|AR|EI|SR|UI|ADR)-[A-Z0-9-]+) — .+$", re.M)
MARK = re.compile(r"^[ \t]*(?:#|//|/\*) trace-unit: ([\w:.-]+) \| (.+?)(?: \*/)?$", re.M)
SCENARIO = re.compile(r"^[ \t]*# Traces: ([^\n]+)\n[ \t]*@(AC-[A-Z0-9-]+)\n[ \t]*Scenario(?: Outline)?: .+$", re.M)
FIXED = (
    ".python-version", ".gitignore", ".dockerignore", "AGENTS.md", "README.md",
    "pyproject.toml", "uv.lock", "Dockerfile", "zensical.toml",
)


# trace-unit: code:trace.digest | implements: NFR-006 ADR-004
def digest(text: str) -> str:
    """SHA-256 логического текста; CRLF -> LF, одна завершающая LF."""
    return hashlib.sha256((text.replace("\r\n", "\n").rstrip("\n") + "\n").encode("utf-8")).hexdigest()


# trace-unit: code:trace.paths | implements: NFR-006 ADR-004
def paths(root: Path) -> list[Path]:
    """Только исходники, без кэшей, сборок, зависимости и отчёта проверки."""
    files = [root / name for name in FIXED if (root / name).is_file()]
    for folder in ("docs", "src", "tests", "scripts", ".github/workflows", "frontend/src"):
        for p in (root / folder).rglob("*"):
            if (p.is_file() and "__pycache__" not in p.parts and
                p.suffix in {".md", ".feature", ".py", ".yml", ".yaml", ".js", ".jsx", ".css"} and
                p.relative_to(root).as_posix() != "docs/quality/verification-report.md"):
                files.append(p)
    for name in ("frontend/index.html", "frontend/package.json", "frontend/package-lock.json", "frontend/vite.config.js"):
        p = root / name
        if p.exists():
            files.append(p)
    return sorted(set(files))


# trace-unit: code:trace.valid_identifier | implements: NFR-006 ADR-004
def valid_identifier(identifier: str) -> bool:
    """Проверяет разрешённые уровни схемы ID из стандартов v0.1."""
    parts = identifier.split("-")
    kind = parts[0]
    if kind == "F":
        return len(parts) == 2 and re.fullmatch(r"[A-Z][A-Z0-9]*", parts[1]) is not None
    if kind == "SF":
        return len(parts) == 3 and all(re.fullmatch(r"[A-Z][A-Z0-9]*", p) for p in parts[1:])
    if len(parts) < 2 or re.fullmatch(r"[0-9]{3}", parts[-1]) is None:
        return False
    scope = parts[1:-1]
    if not all(re.fullmatch(r"[A-Z][A-Z0-9]*", p) for p in scope):
        return False
    if kind in {"ADR", "SR"}:
        return len(scope) == 0
    if kind in {"BG", "CON", "BR", "EI"}:
        return len(scope) <= 1
    if kind == "UC":
        return len(scope) == 1
    if kind in {"DR", "AR", "NFR"}:
        return len(scope) <= 2
    if kind in {"FR", "UI", "AC"}:
        return len(scope) in {1, 2} and not (scope[0] == "G" and len(scope) != 2)
    return False


# trace-unit: code:trace.collect | implements: NFR-006 ADR-004
def collect(root: Path) -> dict:
    """Извлекает логические блоки, проверяет идентичность и разрешимость связей."""
    nodes: dict[str, dict] = {}

    def register(identifier: str, path: str, block: str, kind: str, links: list[tuple[str, str]]):
        if kind in {"requirement", "acceptance"} and not valid_identifier(identifier):
            raise ValueError(f"Нарушение схемы ID: {identifier}")
        if identifier in nodes:
            raise ValueError(f"Дублирующийся ID: {identifier}")
        nodes[identifier] = {
            "kind": kind, "path": path, "sha256": digest(block),
            "relations": sorted([{"type": typ, "target": ref} for typ, ref in set(links)],
                                key=lambda x: (x["type"], x["target"])),
        }

    for path in paths(root):
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8")
        fileid = "file:" + rel
        register(fileid, rel, text, "file", [])
        if rel.startswith(("docs/requirements/", "docs/architecture/")) and path.suffix == ".md":
            items = list(REQ.finditer(text))
            for i, item in enumerate(items):
                block = text[item.start():items[i + 1].start()] if i+1 < len(items) else text[item.start():]
                line = re.search(r"^\*\*Связи:\*\* (.+)$", block, re.M)
                if line is None:
                    raise ValueError(f"Отсутствует поле Связи: {item[1]}")
                raw = line[1]
                links = [] if raw.startswith("нет") else [("traces", token.strip()) for token in raw.split(",")]
                register(item[1], rel, block, "requirement", links)
        if path.suffix == ".feature":
            from gherkin.parser import Parser
            parsed = Parser().parse(text)
            items = list(SCENARIO.finditer(text))
            scenario_ids = [t["name"][1:] for c in parsed["feature"]["children"]
                            if "scenario" in c for t in c["scenario"]["tags"] if t["name"].startswith("@AC-")]
            if sorted(scenario_ids) != sorted(m[2] for m in items):
                raise ValueError(f"Неполная трассировка Gherkin: {rel}")
            for i, item in enumerate(items):
                block = text[item.start():items[i+1].start()] if i+1<len(items) else text[item.start():]
                links = [("traces", token) for token in item[1].split()] + [("context", fileid)]
                register(item[2], rel, block, "acceptance", links)
        marks = list(MARK.finditer(text)) if path.suffix in {".py", ".js", ".jsx", ".css"} else []
        for i, mark in enumerate(marks):
            identifier = mark[1]
            if not identifier.startswith(("code:", "test:")):
                raise ValueError(f"Недопустимый ID кода/теста: {identifier}")
            block = text[mark.start():marks[i+1].start()] if i+1<len(marks) else text[mark.start():]
            links = [("context", fileid)]
            for group in mark[2].split(" | "):
                typ, sep, rest = group.partition(": ")
                if not sep or typ not in {"implements", "verifies", "acceptance"}:
                    raise ValueError(f"Неизвестная связь {identifier}: {group}")
                links.extend((typ, target) for target in rest.split())
            register(identifier, rel, block, identifier.split(":")[0], links)

    errors = []
    by_relation = defaultdict(set)
    for identifier, node in nodes.items():
        for edge in node["relations"]:
            target = edge["target"]
            if target not in nodes:
                errors.append(f"{identifier} -> {target}: объект отсутствует")
                continue
            by_relation[(edge["type"], target)].add(identifier)
            if edge["type"] == "acceptance" and nodes[target]["kind"] != "acceptance":
                errors.append(f"{identifier} -> {target}: ожидается AC")
    for identifier, node in nodes.items():
        if node["kind"] == "acceptance" and not by_relation[("acceptance", identifier)]:
            errors.append(f"{identifier}: нет теста")
        if identifier.startswith("FR-"):
            if not by_relation[("implements", identifier)]:
                errors.append(f"{identifier}: нет реализации")
            if not by_relation[("verifies", identifier)]:
                errors.append(f"{identifier}: нет проверки")
    if errors:
        raise ValueError("\n".join(errors))
    for node in nodes.values():
        node["source_hashes"] = {e["target"]: nodes[e["target"]]["sha256"] for e in node["relations"]}
    return {"schema": SCHEMA, "status": "Ready-candidate", "normalization": "LF; one final LF", "nodes": dict(sorted(nodes.items()))}


# trace-unit: code:trace.compare | implements: NFR-006 ADR-004
def compare(old: dict, current: dict) -> tuple[list[str], list[str]]:
    """Отличия + консервативное прямое/обратное влияние, включая общие контракты."""
    before, now = old["nodes"], current["nodes"]
    changed = {i for i in before.keys() | now.keys() if before.get(i) != now.get(i)}
    reverse = defaultdict(set)
    for values in (before, now):
        for identifier, node in values.items():
            for edge in node["relations"]:
                reverse[edge["target"]].add(identifier)
    # Если изменился код/тест, кандидаты включают и их контракты, не только производные узлы.
    seeds = set(changed)
    for identifier in tuple(changed):
        if identifier.startswith(("code:", "test:")):
            for store in (before, now):
                for edge in store.get(identifier, {}).get("relations", []):
                    if edge["type"] != "context":
                        seeds.add(edge["target"])
    affected, queue = set(seeds), deque(seeds)
    while queue:
        for dependent in reverse[queue.popleft()] - affected:
            affected.add(dependent)
            queue.append(dependent)
    return sorted(changed), sorted(affected - changed)


# trace-unit: code:trace.main | implements: NFR-006 ADR-004
def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["check", "impact", "record-candidate"])
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    try:
        current = collect(args.root)
        path = args.root / BASELINE_REL
        if args.command == "record-candidate":
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(current, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            tmp.replace(path)
            print(f"Записан кандидат ({len(current['nodes'])} объектов), не утверждение.")
            return 0
        previous = json.loads(path.read_text(encoding="utf-8"))
        if previous["schema"] != current["schema"]:
            raise ValueError("Версия схемы baseline различается.")
        changed, affected = compare(previous, current)
        if changed or affected:
            print("Изменённые/устаревшие сведения:")
            for identifier in changed:
                print("  CHANGED", identifier)
            for identifier in affected:
                print("  REVIEW", identifier)
            print("Оцените влияние, проверьте связанные объекты; не пересчитывайте снимок вслепую.")
            return 1
        print(f"PASS: {len(current['nodes'])} объектов; ссылки разрешены; хэши совпадают с кандидатом.")
        return 0
    except (OSError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
