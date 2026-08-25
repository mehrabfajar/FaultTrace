"""Small, explicit PLC-style dependency model used by FaultTrace."""

RULES = {
    "safety_ready": ["safety_door_closed", "safety_reset_done", "e_stop_ok"],
    "machine_ready": ["safety_ready", "network_io_ok", "lubrication_ok", "hydraulic_pressure_ok"],
    "cycle_enable": ["machine_ready", "spindle_ready", "axis_x_ready", "axis_y_ready", "axis_z_ready"],
    "spindle_start_enable": ["cycle_enable", "tool_clamp_ok", "coolant_flow_ok"],
    "axis_motion_enable": ["machine_ready", "axis_x_ready", "axis_y_ready", "axis_z_ready"],
    "tool_change_enable": ["machine_ready", "axis_z_ready", "tool_clamp_ok", "hydraulic_pressure_ok"],
}


def derive_conditions(signals):
    """Evaluate the dependency rules in insertion order."""
    state = dict(signals)
    for output, inputs in RULES.items():
        state[output] = all(state.get(item, False) for item in inputs)
    return {name: state[name] for name in RULES}


def blocking_conditions(target, signals):
    """Return failed leaf conditions that block a requested output."""
    state = {**signals, **derive_conditions(signals)}

    def failed_leaves(name):
        if name not in RULES:
            return [name] if not state.get(name, False) else []
        failed = []
        for dependency in RULES[name]:
            if not state.get(dependency, False):
                failed.extend(failed_leaves(dependency))
        return failed

    return list(dict.fromkeys(failed_leaves(target)))
