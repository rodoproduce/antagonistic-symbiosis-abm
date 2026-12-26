"""Unit tests for the Antagonistic Symbiosis and Distributed Rationalization ABM."""

import unittest

import numpy as np

from src.model import ModelParams, TribalSymbiosisABM, build_network, compute_metrics


class TestTribalSymbiosisABM(unittest.TestCase):
    def test_reproducibility_with_fixed_seed(self) -> None:
        p1 = ModelParams(n_agents=60, n_steps=50, seed=123)
        p2 = ModelParams(n_agents=60, n_steps=50, seed=123)
        r1 = TribalSymbiosisABM(p1).run()
        r2 = TribalSymbiosisABM(p2).run()
        np.testing.assert_allclose(r1.final_opinions, r2.final_opinions)
        np.testing.assert_allclose(r1.final_rationalization, r2.final_rationalization)

    def test_state_bounds_respected(self) -> None:
        params = ModelParams(n_agents=100, n_steps=120, alpha=1.2, beta=0.5, gamma=0.2, seed=7)
        res = TribalSymbiosisABM(params).run()
        self.assertTrue(np.all(res.final_opinions >= -1.0))
        self.assertTrue(np.all(res.final_opinions <= 1.0))
        self.assertTrue(np.all(res.final_rationalization >= 0.0))
        self.assertTrue(np.all(res.final_rationalization <= 1.0))
        self.assertTrue(np.all(res.final_threat >= 0.0))
        self.assertTrue(np.all(res.final_threat <= 1.0))

    def test_topologies_have_no_isolated_nodes(self) -> None:
        rng = np.random.default_rng(99)
        for topo in ("watts_strogatz", "sbm", "erdos_renyi"):
            adj = build_network(50, topo, mean_degree=6, rewire_prob=0.2, sbm_p_out_ratio=0.1, rng=rng)
            self.assertEqual(len(adj), 50)
            for nbrs in adj:
                self.assertGreaterEqual(len(nbrs), 1)

    def test_full_model_increases_polarization_over_baseline(self) -> None:
        base_pols = []
        full_pols = []
        for s in range(5):
            r_base = TribalSymbiosisABM(
                ModelParams(n_agents=120, n_steps=200, alpha=0.0, gamma=0.0, lam=0.0, r_init=0.0, seed=s)
            ).run()
            r_full = TribalSymbiosisABM(
                ModelParams(n_agents=120, n_steps=200, alpha=0.9, gamma=0.12, lam=0.55, r_init=0.1, seed=s)
            ).run()
            base_pols.append(r_base.final_metrics["polarization"])
            full_pols.append(r_full.final_metrics["polarization"])
        self.assertGreater(np.mean(full_pols), np.mean(base_pols))

    def test_metrics_edge_cases(self) -> None:
        # Perfectly consensus vector
        x = np.zeros(50)
        r = np.zeros(50)
        tau = np.zeros(50)
        m = compute_metrics(x, r, tau)
        self.assertAlmostEqual(m["polarization"], 0.0)
        self.assertAlmostEqual(m["moderate_share"], 1.0)


if __name__ == "__main__":
    unittest.main()
