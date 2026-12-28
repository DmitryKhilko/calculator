"""Чтение таблиц Examples — первичные данные прямо из Gherkin, без BDD-рантайма."""

from pathlib import Path
from gherkin.parser import Parser

FEATURES = Path(__file__).resolve().parents[1] / "docs/requirements/features/calc"


# trace-unit: code:tests.spec_data.scenario_examples | implements: NFR-006 ADR-004
def scenario_examples(filename: str, ac_id: str) -> list[dict[str, str]]:
    document = Parser().parse((FEATURES / filename).read_text(encoding="utf-8"))
    for child in document["feature"]["children"]:
        scenario = child.get("scenario")
        if scenario and any(x["name"] == "@" + ac_id for x in scenario["tags"]):
            rows = []
            for examples in scenario["examples"]:
                headers = [x["value"] for x in examples["tableHeader"]["cells"]]
                for row in examples["tableBody"]:
                    rows.append(dict(zip(headers, [x["value"] for x in row["cells"]], strict=True)))
            if not rows:
                raise AssertionError(f"Нет Examples для {ac_id}")
            return rows
    raise AssertionError(f"Не найден {ac_id} в {filename}")
