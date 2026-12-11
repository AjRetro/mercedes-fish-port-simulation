# tests/test_simulation.py
"""
Unit and System Test Suite for Mercedes Fish Port Simulation.
Tests:
1. Dr. Nicart PRNG Primitive Root & Period Properties
2. Deterministic D/D/1 Queueing Verification
3. 4-Tier Constrained Maritime Resource Seizure (Berth contention)
4. Post-Harvest Economic Loss Calculations
5. NHPP Arrival Process Execution
"""

import unittest
import math
import simpy

from src.prng import LehmerLCG, CRNStreamManager, VariateSampler
from src.entities import MediumBoat, ShuttleBanca
from src.resources import MercedesPort
from src.stats import StatsCollector, compute_confidence_interval
from src.validation import run_deterministic_verification, validate_against_field_observations
from src.cost_benefit import calculate_vessel_economic_loss, estimate_scenario_incremental_cost
from src.model import run_simulation, calculate_nhpp_intensity, compute_tidal_depth, next_tidal_clearance_delay
from src.scenarios import run_paper_benchmark_suite, get_paper_benchmark_scenario_definitions
from src.port_3d_engine import generate_3d_digital_twin_html


class TestPRNGEngine(unittest.TestCase):
    def test_primitive_root_m31(self):
        """Verify that a = 16807 is a primitive root of M31."""
        res = LehmerLCG.verify_primitive_root(16807, LehmerLCG.MERSENNE_PRIME_31)
        self.assertTrue(res["is_primitive_root"])
        self.assertEqual(res["max_period_length"], 2147483646)

    def test_hull_dobell_checker(self):
        """Verify Hull-Dobell theorem implementation."""
        # Standard full-period LCG: X_{n+1} = (5*X_n + 1) mod 8
        # primes dividing 8 is 2: 5 mod 2 = 1 (mod 2). 4 divides 8: 5 mod 4 = 1. gcd(1, 8) = 1.
        res = LehmerLCG.check_hull_dobell(a=5, c=1, m=8)
        self.assertTrue(res["full_period"])

    def test_crn_stream_independence(self):
        """Ensure CRN streams produce different sequences."""
        crn = CRNStreamManager(base_seed=12345)
        u_arr = crn.get_stream("arrivals").uniform(0, 1)
        u_cargo = crn.get_stream("cargo").uniform(0, 1)
        self.assertNotEqual(u_arr, u_cargo)


class TestQueueingVerification(unittest.TestCase):
    def test_deterministic_dd1(self):
        """Verify that the D/D/1 deterministic queue test matches theoretical wait time."""
        v = run_deterministic_verification()
        self.assertTrue(v["passed"])
        self.assertEqual(v["theoretical_avg_wait"], 2.0)
        self.assertEqual(v["simulated_avg_wait"], 2.0)

    def test_confidence_interval(self):
        """Test Student's t confidence interval function."""
        data = [10.0, 12.0, 11.0, 9.0, 10.5]
        ci = compute_confidence_interval(data)
        self.assertAlmostEqual(ci["mean"], 10.5, places=2)
        self.assertGreater(ci["ci_half_width"], 0.0)
        self.assertTrue(ci["ci_lower"] <= ci["mean"] <= ci["ci_upper"])


class TestMaritimeEconomics(unittest.TestCase):
    def test_spoilage_loss_decay(self):
        """Verify that spoilage loss increases with wait time."""
        loss_1h = calculate_vessel_economic_loss(cargo_units=100, delay_hours=1.0)
        loss_5h = calculate_vessel_economic_loss(cargo_units=100, delay_hours=5.0)
        self.assertGreater(loss_5h["spoilage_loss"], loss_1h["spoilage_loss"])
        self.assertGreater(loss_5h["total_vessel_loss"], loss_1h["total_vessel_loss"])


class TestModelSimulation(unittest.TestCase):
    def test_nhpp_intensity(self):
        """Verify diurnal peaks at dawn bulungan rush."""
        dawn_intensity = calculate_nhpp_intensity(6.0)
        midday_intensity = calculate_nhpp_intensity(12.0)
        self.assertGreater(dawn_intensity, midday_intensity)

    def test_short_simulation_execution(self):
        """Verify simulation runs without exceptions."""
        stats = run_simulation(sim_time=24.0, num_berths=2, num_small_boats=6, quiet=True)
        kpi = stats.compute_summary_kpis()
        self.assertGreater(kpi["boats_arrived"], 0)
        self.assertGreaterEqual(kpi["boats_completed"], 0)

    def test_tidal_gate_warmup_and_event_log(self):
        """Verify Eq. (4) tidal depth gate, warm-up truncation, event logs, and MAE validation."""
        self.assertAlmostEqual(compute_tidal_depth(6.0, dredged_channel=False), 2.10, places=2)
        self.assertAlmostEqual(compute_tidal_depth(12.0, dredged_channel=False), 0.60, places=2)
        self.assertIsNone(next_tidal_clearance_delay(12.0, draft_m=1.95, u_min=0.30, dredged_channel=False))
        self.assertEqual(next_tidal_clearance_delay(12.0, draft_m=1.95, u_min=0.30, dredged_channel=True), 0.0)

        stats = run_simulation(
            sim_time=48.0, warmup_time=12.0, num_berths=13, num_small_boats=8,
            use_tidal_gate=True, arrival_rate=0.45, quiet=True
        )
        kpi = stats.compute_summary_kpis()
        log_rows = stats.export_event_log(end_time=60.0)
        self.assertEqual(len(log_rows), kpi["boats_completed"] + kpi["boats_in_system_end"])
        self.assertEqual(len(stats.compute_hourly_profile()), 24)
        self.assertIn("mae_overall", validate_against_field_observations({
            "avg_wait": kpi["avg_wait_time"], "avg_service": kpi["avg_service_time"],
            "raw_waits": stats.wait_times, "raw_services": stats.service_times,
        }))


class Test3DDigitalTwinEngine(unittest.TestCase):
    def test_generate_3d_digital_twin_html(self):
        """Verify 3D digital twin HTML generation and required DOM/KPI elements."""
        html = generate_3d_digital_twin_html()
        self.assertIsInstance(html, str)
        self.assertGreater(len(html), 50000)
        # Check required HUD elements
        self.assertIn("kpi-queue-count", html)
        self.assertIn("kpi-berth-occ", html)
        self.assertIn("kpi-at-sea-count", html)
        self.assertIn("kpi-bancas-active", html)
        self.assertIn("kpi-crates-count", html)
        self.assertIn("kpi-boats-landed", html)
        self.assertIn("tt-vessel-timer", html)
        # Check key simulation algorithms & calibrated counters
        self.assertIn("rollCatchLoad", html)
        self.assertIn("updateVesselKinematics", html)
        self.assertIn("applyBoundaryClamps", html)
        self.assertIn("AT_SEA_FISHING", html)
        self.assertIn("BANCA_LANDING_SPOTS", html)
        self.assertIn("computeTide", html)
        self.assertIn("stepLivingPort", html)
        self.assertIn("let totalCratesLanded = 0;", html)
        self.assertNotIn("let totalCratesLanded = 1420;", html)
        self.assertIn('data-preset="staggered"', html)

    def test_paper_scenario_alignment_and_exports(self):
        """Verify scenarios follow Staggered-first hierarchy and zero baseline cost."""
        defs = get_paper_benchmark_scenario_definitions()
        names = [d["name"] for d in defs]
        self.assertIn("Staggered Scheduling", names[1])
        self.assertIn("Wharf Expansion", names[2])
        self.assertFalse(any("Dredging" in n for n in names))
        cost, _, capex = estimate_scenario_incremental_cost(defs[0], defs[0])
        self.assertEqual(cost, 0.0)
        self.assertEqual(capex, 0.0)



if __name__ == "__main__":
    unittest.main()

