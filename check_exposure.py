"""Recompute the exploratory exposure contrasts from the archived CSVs.

Run python check_exposure.py with Python 3.9+ and the standard library.
Early: local sampling throughout vs continuous exposure, measured at step 251.
Late: local sampling from update 250 vs continuous exposure, measured at 500.
Each contrast spans 251 updates. The two contrasts reuse the same seeds.
"""
import csv
from math import isclose
from pathlib import Path
from statistics import mean, stdev


RESULTS = Path(__file__).resolve().parent / "results"
SEEDS = range(3000, 3040)
REGIMES = {"M1_Symbiosis_Only": "M1", "M3_Full_With_Rationalization": "M3"}

# Published continuous mean, local mean, signed difference, percent, lower count.
EXPECTED = {
    ("M1", 251): (0.277848, 0.180861, -0.096986, -34.91, 39),
    ("M1", 500): (0.275787, 0.259324, -0.016462, -5.97, 38),
    ("M3", 251): (0.502658, 0.458306, -0.044352, -8.82, 38),
    ("M3", 500): (0.503575, 0.481457, -0.022118, -4.39, 38),
}


def indexed(stem, key, indices):
    rows = {}
    with (RESULTS / (stem + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            k = key(row)
            if k in rows:
                raise ValueError(f"Duplicate key in {stem}: {k}")
            rows[k] = row
    if set(rows) != {(tag, i) for tag in REGIMES.values() for i in indices}:
        raise ValueError(f"Unexpected or missing rows in {stem}")
    return rows


def check(label, actual, expected):
    if not isclose(float(actual), expected, rel_tol=0, abs_tol=1e-10):
        raise ValueError(f"{label}: got {actual}, expected {expected}")


def polarization(row, field):
    x = float(row[field])
    if not 0 <= x <= 1:
        raise ValueError(f"Invalid polarization in {field}: {x}")
    return x


def report(tag, step, continuous, local):
    # Use the unrounded means for both the difference and the denominator.
    on, off = mean(continuous), mean(local)
    differences = [b - a for a, b in zip(continuous, local)]
    delta = mean(differences)
    pct = 100 * delta / on
    lower = sum(x < 0 for x in differences)
    summary = round(on, 6), round(off, 6), round(delta, 6), round(pct, 2), lower
    if summary != EXPECTED[tag, step]:
        raise ValueError(f"Unexpected summary for {tag} at {step}: {summary}")
    print(f"{tag:>5} {step:>5} {on:>11.6f} {off:>10.6f} {delta:>+11.6f} "
          f"{pct:>+8.2f}% {lower:>4}/40")
    return differences


def main():
    control = indexed("exposure_control", lambda r: (r["regime"], int(r["seed"])), SEEDS)
    archive = indexed("exp3_hysteresis_endpoints",
                      lambda r: (REGIMES[r["regime"]], 3000 + int(r["replicate"])), SEEDS)
    trace = indexed("exp3_hysteresis_trajectories",
                    lambda r: (REGIMES[r["regime"]], int(r["step"])), range(0, 501, 5))

    print("Lower = number of seeds with less polarization under local sampling.")
    print("Model  Step  Continuous      Local  Local - On    Change   Lower")
    for tag in REGIMES.values():
        rows = [control[tag, seed] for seed in SEEDS]
        # The archived pol_pre value already includes update 250.
        for step, field in ((250, "pol_pre"), (500, "pol_end")):
            values = [polarization(archive[tag, seed], field) for seed in SEEDS]
            tr = trace[tag, step]
            check(f"{tag} mean at {step}", tr["polarization_mean"], mean(values))
            check(f"{tag} SD at {step}", tr["polarization_sd"], stdev(values))

        def column(field):
            return [polarization(row, field) for row in rows]

        early = report(tag, 251, column("pol_251_on"), column("pol_251_never"))
        late = report(tag, 500, column("pol_500_on"), column("pol_500_off"))
        for seed, row, a, b in zip(SEEDS, rows, early, late):
            key = f"{tag} seed {seed}"
            check(key + " end", row["pol_500_off"], float(archive[tag, seed]["pol_end"]))
            check(key + " early", row["early_difference"], a)
            check(key + " late", row["difference_off_minus_on"], b)
            check(key + " late minus early", row["late_minus_early"], b - a)

        smaller = sum(abs(b) < abs(a) for a, b in zip(early, late))
        baseline, never, count = {"M1": (0.278118, 0.176819, 38),
                                  "M3": (0.502885, 0.467128, 34)}[tag]
        check(tag + " step 249", round(mean(column("pol_249")), 6), baseline)
        check(tag + " always local at step 500", round(mean(column("pol_500_never")), 6), never)
        check(tag + " smaller absolute late gap", smaller, count)
        print(f"     Smaller absolute gap late: {smaller}/40")


if __name__ == "__main__":
    main()
