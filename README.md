# Antagonistic Symbiosis and Distributed Rationalization (ABM)

Reproducible Python agent-based model, Monte Carlo simulation dataset (1,135 runs), figures, and LaTeX preprint accompanying:

> **Rodrigo Alejandro Belsito** (2026). *Antagonistic Symbiosis and Distributed Rationalization: An Agent-Based Model of Emergent Tribal Cohesion in Digital Networks*. Preprint working paper.

## Key Findings
1. **Distributed rationalization alone is inert:** Under baseline conditions without out-group threat (M2), rationalization solidifies moderate consensus ($\mathrm{Var}(x) = 0.0003$, identical to baseline M0, $p = 0.118$).
2. **Super-additive synergy:** Coupling antagonistic symbiosis with distributed rationalization (M3) increases polarization by **+84.9%** over symbiosis alone (M1: $0.2675 \to 0.4945$, Cohen's $d = 20.09$, $p < 10^{-13}$) while tightening within-tribe cohesion ($0.9387 \to 0.9499$, $d = 2.74$).
3. **Post-intervention hysteresis:** Disabling algorithmic amplification ($\beta: 0.45 \to 0$) fails to restore consensus; rationalized tribes retain significantly more polarization ($95.77\%$ vs.\ $93.32\%$, $d = 0.77$, $p = 0.0024$) at nearly double the absolute polarization floor ($0.4815$ vs.\ $0.2593$).
4. **Topological robustness:** Results replicate across Watts–Strogatz ($N=200, 500$), Stochastic Block Model ($N=200$), and Erdős–Rényi ($N=200$) networks.

## Repository Structure
- `src/model.py` — Vectorized ABM engine and macro-level metrics.
- `src/experiments.py` — Full 1,135-run Monte Carlo experiment suite.
- `src/plots.py` — Publication-grade figure generator (PDF & 300-DPI PNG).
- `tests/test_model.py` — Unit tests (`unittest` / `pytest` compatible).
- `results/` — Exported CSV datasets and `summary_stats.json`.
- `paper/` — Complete LaTeX manuscript (`main.tex`), verified bibliography (`references.bib`), figures, and compiled `main.pdf`.

## Quick Reproduction
```bash
pip install -r requirements.txt
python3 -m unittest discover -s tests -v
python3 -m src.experiments
python3 -m src.plots
```

## Research context and use of AI
The conceptual framework comes from Rodrigo Alejandro Belsito's book [*Tribalismo Digital*](https://rodrigobelsito.wordpress.com/tribalismo-digital/) (2026). Google Gemini assisted with the code and simulations. OpenAI Codex assisted with English wording in the definitions and discussion, the book citation, figure layout, compilation, and testing. All results are outputs of a computational model. No human participant data were collected.

## License
- Code: MIT License (`LICENSE`).
- Simulation data (CSV and JSON), preprint text and figures: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
