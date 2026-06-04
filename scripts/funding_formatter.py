#!/usr/bin/env python3
"""Format primary-market financing events into a clean Markdown table."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

FIELDS = ["date", "company", "round", "amount", "investors", "use_of_funds", "source"]


def load_events(path: Path) -> list[dict[str, str]]:
    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        if isinstance(data, dict):
            data = data.get("events", [])
        return [{field: str(item.get(field, "")) for field in FIELDS} for item in data]
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return [{field: str(row.get(field, "")) for field in FIELDS} for row in reader]


def to_markdown(events: list[dict[str, str]]) -> str:
    headers = ["日期", "公司", "轮次", "金额", "投资方", "资金用途", "来源"]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for event in events:
        row = [event.get(field, "").replace("\n", " ") for field in FIELDS]
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", help="CSV or JSON file with financing events")
    parser.add_argument("--output", help="Optional Markdown output file")
    args = parser.parse_args()

    markdown = to_markdown(load_events(Path(args.input)))
    if args.output:
        Path(args.output).write_text(markdown, encoding="utf-8")
    else:
        print(markdown)


if __name__ == "__main__":
    main()
