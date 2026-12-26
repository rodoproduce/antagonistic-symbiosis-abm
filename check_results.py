"""Recompute the descriptive comparisons in working paper v1.0.1.

Run with Python 3.9+ from any directory. Reads the CSV files without changing
them. Within an experiment, replicate j identifies the shared simulation seed.
"""
import csv
from pathlib import Path
from statistics import mean


RESULTS = Path(__file__).resolve().parent / "results"


def rows(stem):
    with (RESULTS / (stem + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def regime(row):
    return row["regime"].split("_")[0]


def groups(stem, key, expected_groups, repeats):
    cells = {}
    for row in rows(stem):
        k, j = key(row), int(row["replicate"])
        cell = cells.setdefault(k, {})
        if j in cell:
            raise ValueError(f"Repeated replicate in {stem}, cell {k}, replicate {j}")
        cell[j] = row
    if set(cells) != set(expected_groups):
        raise ValueError(f"Unexpected group labels in {stem}")
    if any(set(c) != set(range(repeats)) for c in cells.values()):
        raise ValueError(f"Incomplete replicate block in {stem}")
    return cells


def values(cell, metric):
    return [float(cell[j][metric]) for j in sorted(cell)]


def subtract(a, b):
    if len(a) != len(b):
        raise ValueError("Unequal replicate counts")
    return [x - y for x, y in zip(a, b)]


def check(label, actual, target, precision):
    shown = round(actual, precision)
    if shown != target:
        raise ValueError(f"{label} differs from the working paper: {actual} vs {target}")
    print(f"{label}: {shown:.{precision}f}")


def main():
    ab = groups("exp1_ablation_final", regime, ["M0", "M1", "M2", "M3"], 40)
    grid = groups("exp2_phase_sweep", lambda r: (float(r["alpha"]), float(r["beta"])),
                  [(i / 4, j / 10) for i in range(7) for j in range(7)], 15)
    shock = groups("exp3_hysteresis_endpoints", regime, ["M1", "M3"], 40)
    networks = groups("exp4_robustness", lambda r: (r["condition"], regime(r)),
                      [(s, m) for s in ("WS_N200", "WS_N500", "SBM_N200", "ER_N200")
                       for m in ("M0", "M3")], 20)
    check("Run count", sum(len(c) for g in (ab, grid, shock, networks)
                           for c in g.values()), 1135, 0)
    trajectories = rows("exp1_ablation_trajectories")
    for m, target in [("M0", 0.000323), ("M2", 0.079970)]:
        t100, = [float(r["polarization_mean"]) for r in trajectories
                 if regime(r) == m and int(r["step"]) == 100]
        check(f"{m} polarization at step 100", t100, target, 6)
    pol = {m: values(cell, "polarization") for m, cell in ab.items()}
    for m, target in [("M0", 0.000318), ("M1", 0.267543),
                      ("M2", 0.000334), ("M3", 0.494536)]:
        check(f"{m} polarization at step 300", mean(pol[m]), target, 6)
    check("Pairs with M2 > M0", sum(x > 0 for x in subtract(pol["M2"], pol["M0"])), 36, 0)
    check("Percent change in mean polarization from M1 to M3",
          100 * (mean(pol["M3"]) / mean(pol["M1"]) - 1), 84.8, 1)
    for metric, target in [("polarization", 0.22698), ("tribe_cohesion", 0.01210)]:
        v = {m: values(cell, metric) for m, cell in ab.items()}
        interaction = subtract(subtract(v["M3"], v["M1"]), subtract(v["M2"], v["M0"]))
        check(f"Mean paired interaction in {metric}", mean(interaction), target, 5)
        check(f"Positive interactions in {metric}", sum(x > 0 for x in interaction), 40, 0)
    zero = [mean(values(cell, "polarization")) for (a, b), cell in grid.items() if a == 0]
    check("Minimum cell mean at alpha=0", min(zero), 0.000314, 6)
    check("Maximum cell mean at alpha=0", max(zero), 0.001257, 6)
    retention = {}
    for m, target in [("M1", 93.32), ("M3", 95.77)]:
        # The original column pol_pre is measured after update 250 (beta=0).
        start = values(shock[m], "pol_pre")
        end = values(shock[m], "pol_end")
        retention[m] = [100 * b / a for a, b in zip(start, end)]
        check(f"{m} mean retention (%)", mean(retention[m]), target, 2)
    diff = subtract(retention["M3"], retention["M1"])
    check("Mean retention difference (percentage points)", mean(diff), 2.45, 2)
    check("Pairs with higher retention in M3", sum(x > 0 for x in diff), 33, 0)


if __name__ == "__main__":
    main()
