"""Evaluate the three fixed configurations on the six scenarios."""

import csv
import json
from pathlib import Path

from src.diagnosis import diagnose

ROOT = Path(__file__).resolve().parents[1]
CONFIGURATIONS = ["baseline", "logic", "temporal"]


def evaluate(scenarios_path=ROOT / "data" / "scenarios.json"):
    scenarios = json.loads(Path(scenarios_path).read_text(encoding="utf-8"))
    details = []
    for scenario in scenarios:
        for configuration in CONFIGURATIONS:
            result = diagnose(scenario, configuration)
            ranking = [row["cause"] for row in result["ranking"]]
            details.append({
                "scenario_id": scenario["id"],
                "configuration": configuration,
                "true_cause": scenario["true_cause"],
                "predicted_top1": ranking[0],
                "top1_correct": int(ranking[0] == scenario["true_cause"]),
                "top3_correct": int(scenario["true_cause"] in ranking[:3]),
            })
    summary = []
    for configuration in CONFIGURATIONS:
        rows = [row for row in details if row["configuration"] == configuration]
        summary.append({
            "configuration": configuration,
            "top1_accuracy": sum(row["top1_correct"] for row in rows) / len(rows),
            "top3_accuracy": sum(row["top3_correct"] for row in rows) / len(rows),
        })
    return summary, details


def write_results():
    summary, details = evaluate()
    output = ROOT / "results"
    output.mkdir(exist_ok=True)
    for name, rows in (("summary.csv", summary), ("scenario_results.csv", details)):
        with (output / name).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
    return summary


if __name__ == "__main__":
    for row in write_results():
        print(row)
