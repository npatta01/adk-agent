import json
import random
from pathlib import Path


class AnimalFactsService:
    def __init__(self, fixture: Path | None = None):
        fixture = fixture or Path(__file__).with_name("animal_facts.jsonl")
        facts: list[dict[str, str]] = []

        for line_number, line in enumerate(fixture.read_text().splitlines(), start=1):
            if not line.strip():
                continue

            try:
                record = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(f"invalid JSON on line {line_number}") from error

            if not isinstance(record, dict) or set(record) != {"animal", "fact"}:
                raise ValueError(
                    f"line {line_number} must contain exactly 'animal' and 'fact'"
                )
            if any(not isinstance(value, str) or not value.strip() for value in record.values()):
                raise ValueError(f"line {line_number} fields must be non-blank strings")

            facts.append(record)

        if not facts:
            raise ValueError("animal facts dataset is empty")

        self._facts = facts

    def random_fact(self) -> dict[str, str]:
        return dict(random.choice(self._facts))
