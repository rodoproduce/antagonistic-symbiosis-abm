# Antagonistic Symbiosis and Distributed Rationalization

**Rodrigo Alejandro Belsito** · [ORCID](https://orcid.org/0009-0000-4904-896X) · Independent Researcher, Mar del Plata, Argentina

[Corrected working paper](paper/main.pdf) · [LaTeX source](paper/main.tex) · [Zenodo archive for all versions](https://doi.org/10.5281/zenodo.25668613)

This repository contains the Python model and data for *Antagonistic Symbiosis and Distributed Rationalization: An Agent-Based Model of Emergent Tribal Cohesion in Digital Networks*. The four experiments contain 1,135 simulated runs. They use no human participant data.

## Correction in v1.0.1

Use the corrected working paper for interpretation. The [original release](https://doi.org/10.5281/zenodo.25668614) remains available. The model, simulation outputs and figures are unchanged. The corrections concern the description of the experiments and the analysis of their results.

- **Parameters and timing.** The experiments use γ = 0.12 and λ = 0.55 when rationalization is active. The update for rationalization uses the newly computed threat. The global sampling description now includes how self-draws are handled.
- **Matched comparisons.** Each experiment reuses seed indices across conditions. The paper reports paired differences and counts. The original unpaired statistics in `results/summary_stats.json` are preserved for traceability. Use `check_results.py` for the corrected comparisons.
- **Interpretation.** The grid does not locate a precise critical threshold. The exposure change takes effect at update 250, so the legacy `pol_pre` column already includes that update. The study measures persistence through step 500. A permanent equilibrium and the effects of real platform policies remain open questions.

## What the model shows

| Regime | Antagonistic coupling | Rationalization | Mean opinion variance at step 300 |
| --- | --- | --- | ---: |
| M0 | Off | Off | 0.000318 |
| M1 | On | Off | 0.267543 |
| M2 | Off | On | 0.000334 |
| M3 | On | On | 0.494536 |

**Convergence.** At step 100, mean variance was 0.000323 in M0 and 0.079970 in M2. Both ended with every agent within the moderate range. Rationalization alone delayed convergence under these conditions.

**Interaction.** Adding rationalization to the antagonistic regime increased mean final polarization by 84.8%, calculated before rounding. The paired interaction (M3 − M1) − (M2 − M0) was positive for polarization and for within-group cohesion in all 40 seed blocks.

**Persistence.** From step 250 to step 500, M3 retained 95.77% of its reference polarization on average and M1 retained 93.32%. The mean difference was 2.45 percentage points. M3 started higher and its mean absolute decline was slightly larger. The experiment lacks a comparison arm with continued non-local exposure.

## Reproduce the comparisons

Run the following command from the repository root with Python 3.9 or later. It uses only the standard library, reads the archived CSV files and checks the results against the working paper.

```bash
python check_results.py
```

To run the five model tests, install the dependencies first.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

To regenerate the simulation outputs and plots, use a separate checkout. These two commands write files under `results/` and `paper/figures/`.

```bash
python -m src.experiments
python -m src.plots
```

## Research context and use of AI

The conceptual framework comes from Rodrigo Alejandro Belsito's book [*Tribalismo Digital*](https://rodrigobelsito.wordpress.com/tribalismo-digital/) (2026). Google Gemini assisted with code and simulations. OpenAI Codex assisted with drafting and editing, translation of excerpts from Spanish, figure layout, comparison of matched runs, and technical checks. The author has yet to verify the extent of AI-generated wording in the original working paper.

## License

- Code is covered by the [MIT License](LICENSE).
- Simulation data (CSV and JSON), figures and working paper text are covered by [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
