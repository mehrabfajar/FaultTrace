"""Transparent deterministic hypothesis ranking."""

import json
from pathlib import Path

from src.plc_logic import blocking_conditions

ROOT = Path(__file__).resolve().parents[1]

WEIGHTS = {
    "baseline": {"alarm": 1.0},
    "logic": {"alarm": 0.40, "dependency": 0.35, "signal": 0.25},
    "temporal": {"alarm": 0.35, "dependency": 0.30, "signal": 0.25, "temporal": 0.10},
}


def load_knowledge(path=ROOT / "data" / "fault_knowledge.json"):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _compatibility(value, candidates):
    return float(value in candidates)


def _ordered_subsequence(pattern, events):
    position = 0
    for event in events:
        if position < len(pattern) and event == pattern[position]:
            position += 1
    return float(position == len(pattern))


def _matching_pattern(patterns, events):
    """Return the first supported progression, without inferring physical certainty."""
    return next((pattern for pattern in patterns if _ordered_subsequence(pattern, events)), None)


def diagnose(scenario, configuration, knowledge=None):
    if configuration not in WEIGHTS:
        raise ValueError(f"Unknown configuration: {configuration}")
    knowledge = knowledge or load_knowledge()
    # HMI-only deliberately does not evaluate PLC logic or inspect machine signals.
    blocked = (
        []
        if configuration == "baseline"
        else blocking_conditions(scenario["target_output"], scenario["signals"])
    )
    weights = WEIGHTS[configuration]
    rows = []

    for cause, item in knowledge.items():
        evidence = {"alarm": _compatibility(scenario["alarm_code"], item["alarm_codes"])}
        if configuration != "baseline":
            evidence["dependency"] = float(bool(set(blocked) & set(item["blocking_signals"])))
            relevant = item["blocking_signals"]
            evidence["signal"] = (
                sum(not scenario["signals"].get(signal, True) for signal in relevant) / len(relevant)
            )
        temporal_pattern = None
        if configuration == "temporal":
            temporal_pattern = _matching_pattern(item["event_patterns"], scenario["events"])
            evidence["temporal"] = float(temporal_pattern is not None)
        score = sum(weights[key] * evidence[key] for key in weights)
        rows.append({
            "cause": cause,
            "score": round(score, 3),
            "evidence": evidence,
            "temporal_pattern": temporal_pattern,
        })

    rows.sort(key=lambda row: (-row["score"], row["cause"]))
    leader = knowledge[rows[0]["cause"]]
    if configuration == "baseline":
        top_score = rows[0]["score"]
        top_candidates = [row for row in rows if row["score"] == top_score]
        explanation = (
            "Ranking uses only compatibility with the operator-facing HMI symptom. "
            "It does not inspect signals, PLC dependencies, recent events, or evaluation labels."
        )
        shown_blocked = []
        if len(top_candidates) > 1:
            next_check = (
                "Additional machine-state evidence is needed to distinguish the equally "
                "HMI-compatible hypotheses. Review active status and subsystem diagnostics."
            )
        else:
            next_check = leader["next_check"]
    else:
        shown_blocked = blocked
        failed = ", ".join(f"{name} = FALSE" for name in blocked) or "none"
        temporal_note = " Recent event order is used only as supporting evidence." if configuration == "temporal" else ""
        explanation = (
            f"The requested {scenario['target_output']} output is blocked by: {failed}. "
            f"The ranking combines alarm, dependency, and current-signal compatibility.{temporal_note}"
        )
        next_check = leader["next_check"]
    return {
        "ranking": rows,
        "blocking_conditions": shown_blocked,
        "explanation": explanation,
        "next_check": next_check,
        "weights": weights,
    }
