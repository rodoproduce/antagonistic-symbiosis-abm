"""Exploratory extension of experiment 3 (v1.1.0).

Run from the repository root with Python and NumPy. By default this compares
the new results with the archived CSV. Use --write to regenerate that CSV.
The original experiment 3 files are always read-only.
"""
import argparse
import copy
import csv
from dataclasses import replace
from math import isclose
from pathlib import Path

import numpy as np

from src.model import ModelParams, TribalSymbiosisABM, compute_metrics

RESULTS = Path(__file__).resolve().parent / "results"
OUTPUT = RESULTS / "exposure_control.csv"


def polarization(model):
    return float(compute_metrics(model.x, model.r, model.tau)["polarization"])


def check_value(value, expected, key):
    if not isclose(value, float(expected), rel_tol=0, abs_tol=1e-10):
        raise ValueError(f"{key}: expected {expected}, got {value}")


def simulate(record):
    """Replay the original withdrawal branch and add two controls."""
    tag = record["regime"][:2]
    full = tag == "M3"
    seed = 3000 + int(record["replicate"])
    params = ModelParams(
        n_agents=200, n_steps=500, beta=0.45, shock_step=250,
        post_shock_beta=0.0, noise_std=0.012, seed=seed, alpha=0.85,
        gamma=0.12 if full else 0.0, lam=0.55 if full else 0.0,
        r_init=0.10 if full else 0.0,
    )
    off = TribalSymbiosisABM(params)
    # Same initial graph, opinions and random state. Exposure changes how
    # many random draws are used, so later noise need not be identical.
    never = copy.deepcopy(off)
    never.params = replace(params, beta=0.0)
    for step in range(1, 250):
        off.step(step)
    before = polarization(off)
    on = copy.deepcopy(off)
    on.params = replace(params, post_shock_beta=0.45)
    for step in range(250, 501):
        off.step(step)
        on.step(step)
        if step == 250:
            # The legacy column pol_pre already includes the first local update.
            check_value(polarization(off), record["pol_pre"], (tag, seed, step))
        if step == 251:
            early_on = polarization(on)
    for step in range(1, 501):
        never.step(step)
        if step == 251:
            early_off = polarization(never)
    p_off, p_on = polarization(off), polarization(on)
    check_value(p_off, record["pol_end"], (tag, seed, 500))
    return dict(
        regime=tag, seed=seed, pol_249=before, pol_500_off=p_off,
        pol_500_on=p_on, difference_off_minus_on=p_off-p_on,
        pol_500_never=polarization(never), pol_251_on=early_on,
        pol_251_never=early_off, early_difference=early_off-early_on,
        late_minus_early=(p_off-p_on)-(early_off-early_on),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Replace results/exposure_control.csv")
    args = parser.parse_args()
    with (RESULTS / "exp3_hysteresis_endpoints.csv").open(encoding="utf-8") as f:
        source = list(csv.DictReader(f))
    keys = {(r["regime"][:2], int(r["replicate"])) for r in source}
    if len(source) != 80 or keys != {(m, j) for m in ("M1", "M3") for j in range(40)}:
        raise ValueError("Expected 40 distinct experiment 3 replicates for each of M1 and M3")
    rows = []
    for record in sorted(source, key=lambda r: (r["regime"], int(r["replicate"]))):
        rows.append(simulate(record))
        if len(rows) % 20 == 0:
            print(f"Replayed {len(rows)} of 80 seed-regime combinations.", flush=True)
    if args.write:
        with OUTPUT.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        print(f"Wrote {len(rows)} rows to {OUTPUT.name}")
    else:
        with OUTPUT.open(encoding="utf-8") as f:
            archived = list(csv.DictReader(f))
        index = {(r["regime"], int(r["seed"])): r for r in archived}
        if len(archived) != len(index) or len(index) != len(rows):
            raise ValueError("Missing, duplicate or extra rows in the control archive")
        for row in rows:
            key = (row["regime"], row["seed"])
            stored = index[key]
            for field, value in row.items():
                if field not in ("regime", "seed"):
                    check_value(value, stored[field], key + (field,))
        print(f"All 80 rows match the archive (absolute tolerance 1e-10, NumPy {np.__version__}).")


if __name__ == "__main__":
    main()
