"""Illustrative E-group plots using A's synthetic scenarios.

The controllers and lens here are demonstration models, not team modules.
Truth is used only after control to calculate and plot evaluation results.
"""

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from config.settings import SCENARIO_NAMES
from sim.generator import generate, make_config
from sim.geometry import demand_from_angles
from sim.scenarios import get_scenario


# Illustrative values chosen for this prototype. Units are D and seconds.
LEVELS = np.array([0.5, 1.0 / 0.7, 1.0 / 0.35])
BOUNDARIES = (LEVELS[:-1] + LEVELS[1:]) / 2
HYSTERESIS_D = 0.125
FILTER_TAU_S = 0.2
LENS_TAU_S = 0.025
CLEAR_TOLERANCE_D = 0.25
COLORS = ("#64748b", "#d97706", "#087f8c")
LABELS = ("A: fixed", "B: immediate", "C: filtered + hysteresis")


def simulate_controls(measured):
    """Return illustrative commands, lens responses and states from measured only."""
    t = np.asarray(measured["t_ms"]) / 1000
    valid = (np.asarray(measured["valid_L"]) == 1) & (np.asarray(measured["valid_R"]) == 1)
    q = np.full(t.shape, np.nan)
    q[valid] = demand_from_angles(measured["theta_L_deg"][valid], measured["theta_R_deg"][valid])
    valid &= np.isfinite(q) & (q > 0)
    n = len(t)
    states = np.zeros((3, n), dtype=int)
    states[:, 0] = 1
    filtered = LEVELS[1]
    for i in range(1, n):
        dt = t[i] - t[i - 1]
        states[:, i] = states[:, i - 1]
        if not valid[i]:
            continue
        states[1, i] = int(np.argmin(abs(LEVELS - q[i])))
        filtered += (1 - np.exp(-dt / FILTER_TAU_S)) * (q[i] - filtered)
        state = states[2, i]
        while state < 2 and filtered > BOUNDARIES[state] + HYSTERESIS_D:
            state += 1
        while state > 0 and filtered < BOUNDARIES[state - 1] - HYSTERESIS_D:
            state -= 1
        states[2, i] = state
    commands = LEVELS[states]
    lens = commands.copy()
    for i in range(1, n):
        alpha = 1 - np.exp(-(t[i] - t[i - 1]) / LENS_TAU_S)
        lens[:, i] = lens[:, i - 1] + alpha * (commands[:, i] - lens[:, i - 1])
    return commands, lens, states, valid


def evaluate(truth, lens, states):
    """Calculate illustrative metrics after the controllers have run."""
    target = truth["demand_true_D"]
    t = truth["t_ms"] / 1000
    section = truth["section_id"]
    error = abs(target[None, :] - lens)
    switches = (np.diff(states, axis=1) != 0) & (np.diff(section)[None, :] == 0)
    latencies = [[] for _ in LABELS]
    for start in np.flatnonzero(np.diff(section) != 0) + 1:
        end = np.searchsorted(section, section[start], side="right")
        for k in range(3):
            hits = np.flatnonzero(error[k, start:end] <= CLEAR_TOLERANCE_D)
            if hits.size:
                latencies[k].append((t[start + hits[0]] - t[start]) * 1000)
    return [
        {
            "residual_mae_D": float(error[k].mean()),
            "latency_median_ms": float(np.median(latencies[k])) if latencies[k] else float("nan"),
            "unreached_events": int(np.count_nonzero(np.diff(section))) - len(latencies[k]),
            "unnecessary_switches": int(switches[k].sum()),
            "clear_fraction": float((error[k] <= CLEAR_TOLERANCE_D).mean()),
        }
        for k in range(3)
    ]


def plot_timeline(name, truth, commands, lens, states, destination):
    t = truth["t_ms"] / 1000
    fig, axes = plt.subplots(3, 1, figsize=(12, 8), sharex=True, layout="constrained")
    for k, ax in enumerate(axes):
        ax.plot(t, truth["demand_true_D"], color="black", linewidth=1.4, label="Target (evaluation)")
        ax.step(t, commands[k], where="post", color=COLORS[k], linestyle="--", label="Command")
        ax.plot(t, lens[k], color=COLORS[k], linewidth=1.5, label="Lens")
        ax.set_ylabel("Diopters (D)")
        ax.set_title(LABELS[k], loc="left")
        ax.grid(alpha=0.25)
        ax.legend(loc="upper right", fontsize=8)
    axes[-1].set_xlabel("Time (s)")
    fig.suptitle(f"SIMULATION / illustrative prototype — {name}")
    fig.savefig(destination, dpi=140)
    plt.close(fig)


def run_prototype(output_dir, seed=0):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    cfg = make_config(seed=seed)
    for name in SCENARIO_NAMES:
        measured, truth = generate(get_scenario(name), cfg)
        commands, lens, states, _ = simulate_controls(measured)
        for label, result in zip(LABELS, evaluate(truth, lens, states)):
            rows.append({"scenario": name, "strategy": label, **result})
        if name in ("near_far", "threshold_jitter"):
            plot_timeline(name, truth, commands, lens, states, output_dir / f"{name}.png")

    with (output_dir / "summary.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5), layout="constrained")
    for ax, key, title in zip(axes, ("residual_mae_D", "latency_median_ms", "unnecessary_switches"),
                              ("Mean absolute defocus (D)", "Median latency (ms)", "Unnecessary switches")):
        x = np.arange(len(SCENARIO_NAMES))
        for k, label in enumerate(LABELS):
            values = [row[key] for row in rows if row["strategy"] == label]
            ax.bar(x + (k - 1) * 0.25, values, width=0.25, color=COLORS[k], label=label)
        ax.set_xticks(x, ("Near/far", "Scan", "Blink", "Jitter"), rotation=20)
        ax.set_title(title)
        ax.grid(axis="y", alpha=0.25)
    axes[0].legend(fontsize=8)
    fig.suptitle("SIMULATION / illustrative prototype — missing latency = no arrival")
    fig.savefig(output_dir / "comparison.png", dpi=140)
    plt.close(fig)
    (output_dir / "index.html").write_text(
        '<!doctype html><meta charset="utf-8"><title>E Group prototype</title>'
        '<style>body{font:16px system-ui;max-width:1200px;margin:32px auto;padding:0 18px;color:#183044}'
        'img{width:100%;border:1px solid #ddd}section{margin:32px 0}</style>'
        '<h1>E Group · Simulation prototype</h1><p>Illustrative parameters and controllers. '
        'These plots are for discussion. <a href="summary.csv">Download summary CSV</a>.</p>'
        '<section><h2>Strategy comparison</h2><img src="comparison.png"></section>'
        '<section><h2>Near / far</h2><img src="near_far.png"></section>'
        '<section><h2>Threshold jitter</h2><img src="threshold_jitter.png"></section>',
        encoding="utf-8",
    )
    return output_dir


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Render illustrative E-group results")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--output-dir", default="data/results/prototype")
    args = parser.parse_args()
    print(f"Open {run_prototype(args.output_dir, args.seed) / 'index.html'}")
