"""Agent-Based Model of Antagonistic Symbiosis and Distributed Rationalization.

Implements a discrete-time, continuous-opinion agent-based model on social networks
to study how perceived out-group threat (antagonistic symbiosis) and in-group
argument reinforcement (distributed rationalization) jointly generate emergent
tribal cohesion, affective polarization, and post-intervention hysteresis.

Author: Rodrigo Alejandro Belsito (Independent Researcher, Mar del Plata, Argentina)
License: MIT
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Dict, List, Literal, Optional

import numpy as np

TopologyType = Literal["watts_strogatz", "sbm", "erdos_renyi"]


@dataclass
class ModelParams:
    """Parameters governing the Tribal Symbiosis ABM."""

    n_agents: int = 200
    n_steps: int = 300
    topology: TopologyType = "watts_strogatz"
    mean_degree: int = 8
    rewire_prob: float = 0.15  # Watts-Strogatz rewiring probability
    sbm_p_out_ratio: float = 0.15  # Out-group edge ratio for SBM

    # Opinion dynamics & bounded confidence
    eps_0: float = 0.45  # Baseline bounded-confidence threshold
    mu: float = 0.20  # Base in-group assimilation rate
    mu_rep: float = 0.032  # Base out-group reactive repulsion rate
    theta_out: float = 0.60  # Distance threshold for out-group antagonism
    kappa: float = 0.012  # Pragmatic moderation drift (damped by rationalization)
    noise_std: float = 0.010  # Idiosyncratic dissent / opinion noise

    # Antagonistic symbiosis parameters
    alpha: float = 0.85  # Antagonistic symbiosis coupling (threat -> cohesion & repulsion)
    beta: float = 0.35  # Algorithmic non-local extremity-biased exposure probability
    delta_tau: float = 0.10  # Threat decay rate per step
    eta_tau: float = 0.45  # Threat accumulation rate upon hostile encounter

    # Distributed rationalization parameters
    gamma: float = 0.10  # Rationalization accumulation rate during in-group validation
    delta_r: float = 0.012  # Rationalization decay rate per step
    lam: float = 0.70  # Rationalization shielding strength (narrows eps & resists moderation)
    r_init: float = 0.10  # Initial rationalization level

    # Optional intervention (algorithmic de-escalation shock)
    shock_step: Optional[int] = None
    post_shock_beta: float = 0.0

    seed: int = 42

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


@dataclass
class SimulationResult:
    """Outputs and time-series trajectories of a single simulation run."""

    params: ModelParams
    final_opinions: np.ndarray
    final_rationalization: np.ndarray
    final_threat: np.ndarray
    history: Dict[str, np.ndarray]
    final_metrics: Dict[str, float]


def build_network(
    n_agents: int,
    topology: TopologyType,
    mean_degree: int,
    rewire_prob: float,
    sbm_p_out_ratio: float,
    rng: np.random.Generator,
) -> List[np.ndarray]:
    """Build an undirected simple graph as a list of neighbor index arrays."""
    if n_agents < 4:
        raise ValueError("n_agents must be at least 4.")
    k = max(2, min(mean_degree, n_agents - 1))
    if k % 2 == 1:
        k += 1

    adj: List[set] = [set() for _ in range(n_agents)]

    if topology == "watts_strogatz":
        half_k = k // 2
        for i in range(n_agents):
            for offset in range(1, half_k + 1):
                j = (i + offset) % n_agents
                adj[i].add(j)
                adj[j].add(i)
        for i in range(n_agents):
            for offset in range(1, half_k + 1):
                if rng.random() < rewire_prob:
                    old_j = (i + offset) % n_agents
                    if old_j in adj[i] and len(adj[i]) > 1 and len(adj[old_j]) > 1:
                        candidates = [
                            c for c in range(n_agents) if c != i and c not in adj[i]
                        ]
                        if candidates:
                            new_j = int(rng.choice(candidates))
                            adj[i].remove(old_j)
                            adj[old_j].remove(i)
                            adj[i].add(new_j)
                            adj[new_j].add(i)

    elif topology == "sbm":
        half = n_agents // 2
        p_in = min(0.95, k / max(1, (half - 1) + sbm_p_out_ratio * (n_agents - half)))
        p_out = min(0.95, p_in * sbm_p_out_ratio)
        for i in range(n_agents):
            comm_i = 0 if i < half else 1
            for j in range(i + 1, n_agents):
                comm_j = 0 if j < half else 1
                p = p_in if comm_i == comm_j else p_out
                if rng.random() < p:
                    adj[i].add(j)
                    adj[j].add(i)

    elif topology == "erdos_renyi":
        p = min(0.95, k / max(1, n_agents - 1))
        for i in range(n_agents):
            for j in range(i + 1, n_agents):
                if rng.random() < p:
                    adj[i].add(j)
                    adj[j].add(i)
    else:
        raise ValueError(f"Unknown topology: {topology}")

    for i in range(n_agents):
        if not adj[i]:
            j = int(rng.integers(0, n_agents - 1))
            if j >= i:
                j += 1
            adj[i].add(j)
            adj[j].add(i)

    return [np.fromiter(sorted(nbrs), dtype=np.int32) for nbrs in adj]


def compute_metrics(
    opinions: np.ndarray,
    rationalization: np.ndarray,
    threat: np.ndarray,
) -> Dict[str, float]:
    """Compute macro-level polarization, cohesion, and rationalization metrics."""
    x = np.asarray(opinions, dtype=np.float64)
    var_x = float(np.var(x))
    std_x = float(np.sqrt(var_x))

    if std_x < 1e-9:
        bimodality = 0.0
    else:
        z = (x - np.mean(x)) / std_x
        skew = float(np.mean(z**3))
        kurt_raw = float(np.mean(z**4))
        bimodality = float((skew**2 + 1.0) / max(kurt_raw, 1e-9))

    neg = x[x < 0.0]
    pos = x[x >= 0.0]
    if neg.size > 0 and pos.size > 0:
        within_std = 0.5 * (float(np.std(neg)) + float(np.std(pos)))
        inter_gap = float(np.mean(pos) - np.mean(neg))
    else:
        within_std = std_x
        inter_gap = 0.0

    tribe_cohesion = float(np.clip(1.0 - within_std / 0.5, 0.0, 1.0))

    return {
        "polarization": var_x,
        "bimodality": bimodality,
        "tribe_cohesion": tribe_cohesion,
        "inter_tribe_gap": inter_gap,
        "extremity": float(np.mean(np.abs(x))),
        "mean_rationalization": float(np.mean(rationalization)),
        "mean_threat": float(np.mean(threat)),
        "moderate_share": float(np.mean(np.abs(x) < 0.25)),
    }


class TribalSymbiosisABM:
    """Vectorized Agent-Based Model of Antagonistic Symbiosis."""

    def __init__(self, params: ModelParams):
        self.params = params
        self.rng = np.random.default_rng(params.seed)
        self.adj = build_network(
            n_agents=params.n_agents,
            topology=params.topology,
            mean_degree=params.mean_degree,
            rewire_prob=params.rewire_prob,
            sbm_p_out_ratio=params.sbm_p_out_ratio,
            rng=self.rng,
        )
        self._degrees = np.array([len(nbrs) for nbrs in self.adj], dtype=np.int32)
        max_deg = int(np.max(self._degrees))
        self._nbr_matrix = np.zeros((params.n_agents, max_deg), dtype=np.int32)
        for i, nbrs in enumerate(self.adj):
            self._nbr_matrix[i, : len(nbrs)] = nbrs

        self.x = self.rng.uniform(-1.0, 1.0, size=params.n_agents)
        if params.topology == "sbm":
            half = params.n_agents // 2
            self.x[:half] = np.clip(self.x[:half] - 0.15, -1.0, 1.0)
            self.x[half:] = np.clip(self.x[half:] + 0.15, -1.0, 1.0)

        self.r = np.full(params.n_agents, params.r_init, dtype=np.float64)
        self.tau = np.zeros(params.n_agents, dtype=np.float64)

    def _sample_partners(self, current_beta: float) -> np.ndarray:
        n = self.params.n_agents
        slot = (self.rng.random(n) * self._degrees).astype(np.int32)
        local_j = self._nbr_matrix[np.arange(n), slot]

        if current_beta <= 0.0:
            return local_j

        weights = np.abs(self.x) + 0.05
        probs = weights / np.sum(weights)
        nonlocal_j = self.rng.choice(n, size=n, replace=True, p=probs).astype(np.int32)

        self_mask = nonlocal_j == np.arange(n)
        if np.any(self_mask):
            nonlocal_j[self_mask] = (nonlocal_j[self_mask] + 1) % n

        use_nonlocal = self.rng.random(n) < current_beta
        return np.where(use_nonlocal, nonlocal_j, local_j)

    def step(self, t: int) -> None:
        p = self.params
        current_beta = (
            p.post_shock_beta
            if (p.shock_step is not None and t >= p.shock_step)
            else p.beta
        )

        partners = self._sample_partners(current_beta)
        x_j = self.x[partners]
        diff = x_j - self.x
        dist = np.abs(diff)

        # Effective confidence threshold narrowed by distributed rationalization
        eps_eff = p.eps_0 * (1.0 - p.lam * self.r)

        in_group = dist <= eps_eff
        out_group = dist > p.theta_out

        # 1. Opinion update
        dx = np.zeros_like(self.x)

        # In-group assimilation amplified by antagonistic symbiosis (alpha * tau)
        if np.any(in_group):
            eff_mu = np.minimum(0.5, p.mu * (1.0 + p.alpha * self.tau[in_group]))
            dx[in_group] = eff_mu * diff[in_group]

        # Out-group reactive repulsion scaled by alpha with smooth boundary damping
        if p.alpha > 0.0 and np.any(out_group):
            direction = np.sign(diff[out_group])
            boundary_damp = 1.0 - np.abs(self.x[out_group])
            dx[out_group] = -p.mu_rep * p.alpha * direction * boundary_damp

        # Pragmatic moderation drift toward center, shielded by distributed rationalization
        moderation_drift = -p.kappa * (1.0 - p.lam * self.r) * self.x

        # Idiosyncratic dissent / noise
        noise = self.rng.normal(0.0, p.noise_std, size=p.n_agents)
        self.x = np.clip(self.x + dx + moderation_drift + noise, -1.0, 1.0)

        # 2. Perceived out-group threat update (tau)
        tau_next = (1.0 - p.delta_tau) * self.tau
        if np.any(out_group):
            tau_next[out_group] = np.minimum(
                1.0, tau_next[out_group] + p.eta_tau * (dist[out_group] / 2.0)
            )
        self.tau = tau_next

        # 3. Distributed rationalization update (r)
        if p.gamma > 0.0:
            r_next = (1.0 - p.delta_r) * self.r
            if np.any(in_group):
                threat_boost = 0.4 + 0.6 * self.tau[in_group]
                r_next[in_group] = np.minimum(
                    1.0, r_next[in_group] + p.gamma * threat_boost
                )
            self.r = r_next
        else:
            self.r = np.maximum(0.0, (1.0 - p.delta_r) * self.r)

    def run(self, record_every: int = 1) -> SimulationResult:
        p = self.params
        steps_to_record = list(range(0, p.n_steps + 1, record_every))
        n_rec = len(steps_to_record)
        metric_names = [
            "polarization",
            "bimodality",
            "tribe_cohesion",
            "inter_tribe_gap",
            "extremity",
            "mean_rationalization",
            "mean_threat",
            "moderate_share",
        ]
        history: Dict[str, np.ndarray] = {
            "step": np.array(steps_to_record, dtype=np.int32)
        }
        for name in metric_names:
            history[name] = np.zeros(n_rec, dtype=np.float64)

        rec_idx = 0
        m0 = compute_metrics(self.x, self.r, self.tau)
        for name in metric_names:
            history[name][rec_idx] = m0[name]
        rec_idx += 1

        for t in range(1, p.n_steps + 1):
            self.step(t)
            if t % record_every == 0:
                mt = compute_metrics(self.x, self.r, self.tau)
                for name in metric_names:
                    history[name][rec_idx] = mt[name]
                rec_idx += 1

        final_metrics = compute_metrics(self.x, self.r, self.tau)
        return SimulationResult(
            params=p,
            final_opinions=self.x.copy(),
            final_rationalization=self.r.copy(),
            final_threat=self.tau.copy(),
            history=history,
            final_metrics=final_metrics,
        )
