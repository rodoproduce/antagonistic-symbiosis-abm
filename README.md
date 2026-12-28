# Antagonistic Symbiosis and Distributed Rationalization

**Rodrigo Alejandro Belsito** · [ORCID](https://orcid.org/0009-0000-4904-896X) · Independent Researcher, Mar del Plata, Argentina

## Simbiosis antagónica y racionalización distribuida · v1.2.0

**[Leer el artículo en castellano](paper/Belsito_Simbiosis_y_racionalizacion_ES.pdf)** · [Fuentes LaTeX, datos y gráficos reproducibles](paper/Fuentes_y_datos_ES.zip)

*Un modelo basado en agentes para redes digitales.* Esta edición conserva el modelo y los datos de la [versión 1.1.0](https://doi.org/10.5281/zenodo.25671328). En el experimento 1, al combinar la racionalización con el antagonismo, la distancia entre las opiniones medias de ambos grupos aumenta un 35,8 % y la varianza de las opiniones aumenta un 84,8 % respecto del antagonismo solo. Los vínculos de la red permanecen fijos. La simulación no mide el deterioro de una amistad.

La página 8 identifica las fuentes y el uso de Gemini y Codex. Para compilar el artículo, descomprimí el ZIP en una carpeta aparte y ejecutá `tectonic main.tex` desde la carpeta `paper` del ZIP. El archivo `LEEME.md` incluye los pasos para regenerar las tablas y las figuras con los CSV del estudio.

## English working paper and model

[English working paper v1.1.0](paper/main.pdf) · [LaTeX source](paper/main.tex) · [Zenodo archive for all versions](https://doi.org/10.5281/zenodo.25668613)

This repository contains the Python model and data for *Antagonistic Symbiosis and Distributed Rationalization: An Agent-Based Model of Emergent Tribal Cohesion in Digital Networks*. The four original experiments contain 1,135 simulated runs. An exploratory extension adds 160 control trajectories. All data are simulated.

## Exploratory extension in v1.1.0

After inspecting experiment 3, we added two controls to explore whether the timing of non-local exposure matters. This comparison was **exploratory and unregistered**. The original model rules, 1,135 simulation runs and four original experiments remain unchanged. The paper and figures now use *within-group opinion similarity* for the index C, stored in the original data as `tribe_cohesion` or `cohesion_mean`.

[Table 3 and methods](paper/main.pdf) · [Paired data](results/exposure_control.csv) · [Simulation script](exposure_control.py) · [Summary checks](check_exposure.py)

### Three exposure schedules

Each of the 40 seeds (3000–3039) in each regime gives three trajectories for 200 agents over 500 updates. M1 has antagonistic coupling alone. M3 adds distributed rationalization. With non-local sampling active, each draw has a 45% chance of sampling from the entire population, favoring extreme opinions. Otherwise it selects a network neighbor.

1. **Continuous** keeps non-local sampling active throughout.
2. **Always local** samples only neighbors from update 1.
3. **Withdrawal** shares the continuous history through update 249. Beginning at update 250 it samples only neighbors. This recovers the archived experiment 3 condition.

The two new controls contribute 160 additional trajectories. The 80 withdrawal trajectories are replays of existing runs. These three schedules share initial conditions within each seed and regime. The random number generator uses fewer draws for local sampling, so the noise realizations can differ after the schedules diverge.

### Mean polarization by comparison

Each comparison spans 251 updates. At step 251 the local column describes always-local sampling. At step 500 it describes withdrawal from update 250. The reference column is continuous exposure at the indicated step.

| Regime | Step | Continuous | Local | Local − continuous | Relative difference | Lower under local |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| M1 | 251 | 0.277848 | 0.180861 | −0.096986 | −34.91% | 39/40 |
| M1 | 500 | 0.275787 | 0.259324 | −0.016462 | −5.97% | 38/40 |
| M3 | 251 | 0.502658 | 0.458306 | −0.044352 | −8.82% | 38/40 |
| M3 | 500 | 0.503575 | 0.481457 | −0.022118 | −4.39% | 38/40 |

Polarization is the variance of opinions. The relative difference is 100 × (local mean − continuous mean) / continuous mean, calculated before rounding. The late absolute gap is smaller than the early absolute gap for 38/40 M1 seeds and 34/40 M3 seeds. The contrasts share seeds and use different starting states and observation times. They cannot establish when a group forms, whether it becomes independent of a platform, or whether a real policy would have this effect.

### Data dictionary

Each row in `results/exposure_control.csv` is one regime and seed. In the field names, `on` denotes continuous exposure, `off` denotes late withdrawal and `never` denotes always-local sampling.

| Field | Meaning |
| --- | --- |
| `regime`, `seed` | Model condition and seed. In experiment 3, replicate = seed − 3000. |
| `pol_249` | Polarization before withdrawal, shared by continuous and withdrawal runs |
| `pol_251_on`, `pol_251_never` | Continuous and always-local polarization at step 251 |
| `pol_500_on`, `pol_500_off`, `pol_500_never` | Endpoints for all three schedules at step 500 |
| `early_difference` | Always local minus continuous at step 251 |
| `difference_off_minus_on` | Withdrawal minus continuous at step 500 |
| `late_minus_early` | Signed late difference minus signed early difference |

The absolute-gap count compares the magnitudes of the two differences. The signed field in the last row is a separate quantity.

## Reproduction

Run these read-only checks from the repository root with Python 3.9 or later and the standard library.

```bash
python check_results.py
python check_exposure.py
```

To repeat the simulations, use the project dependencies. The exploratory replay was tested on Python 3.12.16 with NumPy 2.3.5.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python exposure_control.py
```

The default replay checks all 80 rows to absolute tolerance 1e-10 and leaves the files untouched. To regenerate files, use a separate checkout. The first two commands below replace the original outputs and figures. The last command writes the exploratory CSV.

```bash
python -m src.experiments
python -m src.plots
python exposure_control.py --write
```

Compile the paper from `paper/` with `tectonic main.tex`. The figure PDFs and bibliography are included.


## What the model shows

| Regime | Antagonistic coupling | Rationalization | Mean opinion variance at step 300 |
| --- | --- | --- | ---: |
| M0 | Off | Off | 0.000318 |
| M1 | On | Off | 0.267543 |
| M2 | Off | On | 0.000334 |
| M3 | On | On | 0.494536 |

**Convergence.** At step 100, mean variance was 0.000323 in M0 and 0.079970 in M2. Both ended with every agent within the moderate range. Rationalization alone delayed convergence under these conditions.

**Interaction.** Adding rationalization to the antagonistic regime increased mean final polarization by 84.8%, calculated before rounding. The paired interaction (M3 − M1) − (M2 − M0) was positive for polarization and for within-group opinion similarity in all 40 seed blocks.

**Persistence.** From step 250 to step 500, M3 retained 95.77% of its reference polarization on average and M1 retained 93.32%. The mean difference was 2.45 percentage points. M3 started higher and its mean absolute decline was slightly larger. The v1.1.0 extension compares these runs with continuous exposure.

## Correction in v1.0.1

See the [v1.0.1 archive](https://doi.org/10.5281/zenodo.25669270) for the original corrections. The [original release](https://doi.org/10.5281/zenodo.25668614) remains available. The model, simulation outputs and figures in v1.0.1 were unchanged. The corrections concern the description of the experiments and the analysis of their results.

- **Parameters and timing.** The experiments use γ = 0.12 and λ = 0.55 when rationalization is active. The update for rationalization uses the newly computed threat. The global sampling description now includes how self-draws are handled.
- **Matched comparisons.** Each experiment reuses seed indices across conditions. The paper reports paired differences and counts. The original unpaired statistics in `results/summary_stats.json` are preserved for traceability. Use `check_results.py` for the corrected comparisons.
- **Interpretation.** The grid does not locate a precise critical threshold. The exposure change takes effect at update 250, so the legacy `pol_pre` column already includes that update. The study measures persistence through step 500. A permanent equilibrium and the effects of real platform policies remain open questions.

## Research context and use of AI

The conceptual framework comes from Rodrigo Alejandro Belsito's book [*Tribalismo Digital*](https://rodrigobelsito.wordpress.com/tribalismo-digital/) (2026). Google Gemini assisted with code and simulations. OpenAI Codex assisted with drafting and editing, translation from Spanish, figure layout, paired comparisons, code for the exploratory analysis, its execution and technical checks. The Spanish edition uses the author’s reflections and cited passages from his book. Codex assisted with selection, organization, copy-editing, technical presentation and documentation. Page 8 of the Spanish manuscript specifies these contributions. The exact extent of AI-generated wording in the earlier English draft is uncertain.

## License

- Code is covered by the [MIT License](LICENSE).
- Simulation data (CSV and JSON), figures and working paper text are covered by [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
