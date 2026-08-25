import json
from pathlib import Path

import pandas as pd
import streamlit as st

from src.diagnosis import diagnose
from src.plc_logic import derive_conditions

ROOT = Path(__file__).resolve().parent
SCENARIOS = json.loads((ROOT / "data" / "scenarios.json").read_text(encoding="utf-8"))

st.set_page_config(page_title="FaultTrace", layout="centered")
st.title("FaultTrace")
st.caption("Explainable Root-Cause Diagnosis for PLC-Controlled Industrial Machinery")
st.write("**Research question:** Can PLC dependency logic, current machine signals, and a short recent event sequence improve explainable root-cause ranking compared with using only an HMI alarm?")

selected = st.selectbox("Synthetic scenario", SCENARIOS, format_func=lambda item: f"{item['id']} — {item['hmi_message']}")
st.subheader(selected["hmi_message"])

st.markdown("**Observed machine signals**")
signal_rows = [
    {"signal": key, "state": "TRUE" if value else "FALSE"}
    for key, value in selected["signals"].items()
]
st.dataframe(pd.DataFrame(signal_rows), hide_index=True, width="stretch")
false_signals = [name for name, value in selected["signals"].items() if not value]
if false_signals:
    st.warning("Observed FALSE: " + ", ".join(f"{name} = FALSE" for name in false_signals))

derived = derive_conditions(selected["signals"])
with st.expander("Derived PLC conditions"):
    derived_rows = [
        {"condition": key, "state": "TRUE" if value else "FALSE"}
        for key, value in derived.items()
    ]
    st.dataframe(pd.DataFrame(derived_rows), hide_index=True, width="stretch")
    false_derived = [name for name, value in derived.items() if not value]
    if false_derived:
        st.warning("Blocked/false: " + ", ".join(f"{name} = FALSE" for name in false_derived))

st.markdown("**Recent events**")
for number, event in enumerate(selected["events"], 1):
    st.write(f"{number}. `{event}`")

tabs = st.tabs(["HMI only", "Logic-aware", "Logic + temporal"])
for tab, configuration in zip(tabs, ["baseline", "logic", "temporal"]):
    with tab:
        result = diagnose(selected, configuration)
        ranking = pd.DataFrame([{"rank": index, "root-cause hypothesis": row["cause"], "score": row["score"]} for index, row in enumerate(result["ranking"], 1)])
        st.dataframe(ranking, hide_index=True, width="stretch")
        if result["blocking_conditions"]:
            st.markdown("**Blocking condition(s):** " + ", ".join(f"`{item} = FALSE`" for item in result["blocking_conditions"]))
        st.markdown(f"**Why:** {result['explanation']}")
        if configuration == "temporal":
            leader = result["ranking"][0]
            supported = leader["temporal_pattern"] is not None
            st.markdown(f"**Temporal evidence:** {'Supported' if supported else 'Not supported'}")
            if supported:
                st.code(" → ".join(leader["temporal_pattern"]), language=None)
            st.caption("Temporal evidence supports the ranking only; it does not prove a physical root cause.")
            contributions = [
                {
                    "evidence": label,
                    "compatibility": leader["evidence"][key],
                    "weight": result["weights"][key],
                    "contribution": round(leader["evidence"][key] * result["weights"][key], 3),
                }
                for key, label in [
                    ("alarm", "HMI compatibility"),
                    ("dependency", "PLC dependency"),
                    ("signal", "Signal compatibility"),
                    ("temporal", "Temporal compatibility"),
                ]
            ]
            st.dataframe(pd.DataFrame(contributions), hide_index=True, width="stretch")
        st.markdown(f"**Suggested next check:** {result['next_check']}")

with st.expander("Evaluation reference (reveals ground truth)"):
    st.write(f"**Known synthetic root cause:** {selected['true_cause']}")
    st.write(f"**Scenario-specific check:** {selected['next_check']}")
    st.caption("The label is synthetic ground truth for evaluation; a score is not proof of a physical failure.")
