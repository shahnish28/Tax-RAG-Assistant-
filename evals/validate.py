"""
python -m evals.validate

Validates every pair in the golden eval set against the GoldenPair schema.
Exits with code 0 on success, 1 on failure.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from pydantic import ValidationError
from evals.schema import GoldenPair

EVAL_PATH = Path(__file__).parent / "golden_eval_set.json"


def main() -> int:
    with EVAL_PATH.open(encoding="utf-8") as fh:
        raw: list[dict] = json.load(fh)

    errors: list[str] = []
    ids_seen: set[str] = set()

    for i, item in enumerate(raw):
        pair_id = item.get("id", f"item[{i}]")

        # Duplicate ID check
        if pair_id in ids_seen:
            errors.append(f"{pair_id}: duplicate ID")
        ids_seen.add(pair_id)

        # Schema validation
        try:
            GoldenPair.model_validate(item)
        except ValidationError as exc:
            for err in exc.errors():
                field = ".".join(str(loc) for loc in err["loc"])
                errors.append(f"{pair_id}.{field}: {err['msg']}")

    if errors:
        print(f"\n❌  {len(errors)} validation error(s) in {EVAL_PATH.name}:\n")
        for err in errors:
            print(f"   {err}")
        print()
        return 1

    categories: dict[str, int] = {}
    for item in raw:
        cat = item.get("category", "unknown")
        categories[cat] = categories.get(cat, 0) + 1

    print(f"\n✅  {len(raw)} golden pairs validated successfully\n")
    print("   Category breakdown:")
    for cat, count in sorted(categories.items()):
        print(f"     {cat:35s}: {count}")
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
