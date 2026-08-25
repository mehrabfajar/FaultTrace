# FaultTrace

## Explainable Root-Cause Diagnosis for PLC-Controlled Industrial Machinery

FaultTrace is a small synthetic research prototype that investigates whether PLC dependency logic, current machine signals, and limited recent-event evidence can improve explainable root-cause ranking compared with using only an operator-facing HMI alarm.

> Research prototype only · Synthetic machine · No real PLC or machine connection · Diagnostic hypotheses require human verification

## Problem

Industrial HMIs often indicate an alarm or blocked machine condition, but the immediate message does not always reveal the deeper component-level cause. FaultTrace explores the step from:

**HMI symptom → blocked PLC condition → plausible subsystem/root-cause hypotheses → next diagnostic check**

## Research Question

> Can PLC dependency logic, current machine signals, and a short recent event sequence improve explainable root-cause ranking compared with using only an HMI alarm?

## What FaultTrace Compares

### HMI only

Uses only the operator-facing HMI alarm/message.

### Logic-aware

Uses the HMI alarm, current machine signals, and PLC dependency rules. It identifies the blocking PLC condition and ranks root-cause hypotheses.

### Logic + temporal

Uses everything from Logic-aware plus a short recent event sequence. Recent event order is supporting evidence only and does not prove a physical root cause.

| Configuration | HMI | Signals | PLC dependencies | Recent events |
|---|:---:|:---:|:---:|:---:|
| HMI only | ✓ | — | — | — |
| Logic-aware | ✓ | ✓ | ✓ | — |
| Logic + temporal | ✓ | ✓ | ✓ | ✓ |

![Logic-aware diagnosis for the synthetic S04 spindle-start inhibition scenario.](docs/screenshots/logic-aware-example.png)

*Logic-aware diagnosis for the synthetic S04 spindle-start inhibition scenario.*

## Synthetic Machine

The fictional machine is inspired only by common CNC and machining-center subsystems: a safety system, spindle/drive, X/Y/Z axes, tool clamp, coolant, lubrication, hydraulic pressure, and remote I/O/network.

It is not based on a specific manufacturer. The project contains no confidential data, no real PAMA or BLM machine data, and no real PLC code.

## How It Works

**HMI symptom + PLC dependencies + current signals + optional recent events → evidence scoring → ranked root-cause hypotheses → blocking condition → explanation → suggested next diagnostic check**

## Transparent Scoring

| Configuration | Evidence component | Fixed weight |
|---|---|---:|
| HMI only | Alarm compatibility | 1.00 |
| Logic-aware | Alarm compatibility | 0.40 |
|  | PLC dependency match | 0.35 |
|  | Signal compatibility | 0.25 |
| Logic + temporal | Alarm compatibility | 0.35 |
|  | PLC dependency match | 0.30 |
|  | Signal compatibility | 0.25 |
|  | Temporal-event compatibility | 0.10 |

These weights are fixed research choices, not learned parameters.

## Example

In **S04 — Spindle start inhibited**, `coolant_flow_ok = FALSE` while the other relevant conditions remain satisfied. Logic-aware identifies `coolant_flow_ok` as the blocking condition, making the coolant/lubrication subsystem the strongest diagnostic direction. In temporal mode, a coolant-flow decrease followed by a warning provides additional supporting evidence. This ranking does not prove the physical root cause; a human must verify it.

## Evaluation

| Configuration | Top-1 | Top-3 |
|---|---:|---:|
| HMI only | 50.0% | 83.3% |
| Logic-aware | 100.0% | 100.0% |
| Logic + temporal | 100.0% | 100.0% |

Only six synthetic hand-authored scenarios were evaluated. The 100% result applies only to these six controlled scenarios: PLC dependency logic already resolved all six cases. Temporal evidence increased supporting evidence in applicable cases but did not improve ranking accuracy. These results do not establish industrial validity or generalization.

![Top-1 accuracy across six synthetic evaluation scenarios](docs/figures/evaluation-summary.svg)

## Main Finding

The prototype suggests that explicit PLC dependency information can be much more informative than an HMI alarm alone for these controlled cases. The temporal layer did not improve classification accuracy because the simple logic already resolved the faults, but it provided additional evidence about how the fault developed.

## Limitations

- Six synthetic scenarios
- Hand-authored PLC-style rules
- Fixed deterministic scoring
- No real PLC connection
- No physical-machine validation
- No uncertainty calibration
- No complex interacting faults

## Future Research

Future work could investigate real IEC 61131-3 PLC programs, larger dependency graphs, richer event logs, temporal reasoning, causal diagnosis, uncertainty estimation, automated diagnostic tests, operator validation, and industrial validation. None of these are implemented here.

## Run Locally

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Project Structure

```text
FaultTrace/
├── .gitignore
├── LICENSE
├── app.py
├── data/
│   ├── scenarios.json
│   └── fault_knowledge.json
├── docs/
│   ├── figures/
│   │   └── evaluation-summary.svg
│   └── screenshots/
│       ├── logic-aware-example.png
│       └── temporal-evidence-example.png
├── results/
│   ├── summary.csv
│   └── scenario_results.csv
├── src/
│   ├── diagnosis.py
│   ├── evaluation.py
│   └── plc_logic.py
├── README.md
└── requirements.txt
```

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
