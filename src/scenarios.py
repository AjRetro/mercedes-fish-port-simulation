# src/scenarios.py
"""
Scenario Execution Engine for Mercedes Fish Port Simulation.
Defines and simulates policy interventions using Common Random Numbers (CRN),
Student's t 95% Confidence Intervals, delay cause attribution, and sensitivity sweeps.
"""

from typing import Dict, List, Any, Optional
from src.model import run_simulation
from src.stats import compute_confidence_interval


def get_default_scenario_definitions(base_params: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Returns the 5 structured research intervention scenarios derived from base_params.
    """
    scenarios = []

    # 0. Baseline Operations (Current State)
    s0 = base_params.copy()
    s0["scenario_id"] = "s0"
    s0["name"] = "Baseline (As-Is)"
    s0["description"] = (
        f"{s0.get('num_berths', 3)} berths, {s0.get('num_small_boats', 10)} bancas, "
        f"uncoordinated bulungan arrivals, {'tidal-draft gate' if s0.get('use_tidal_gate') else '15% direct dock'}."
    )
    scenarios.append(s0)

    # 1. Operational Scheduling & Staggered Arrival Windows (Low-Cost / Zero-CAPEX)
    s1 = base_params.copy()
    s1["scenario_id"] = "s1"
    s1["name"] = "Operational Scheduling"
    s1["description"] = "Staggered bulungan arrival windows, buoy-marked channel (0.35h), priority dispatch."
    s1["travel_time"] = 0.35
    s1["channel_transit_time"] = 0.18
    s1["scheduling_priority"] = True
    s1["staggered_scheduling"] = True
    scenarios.append(s1)

    # 2. Dynamic Parallel Lightering (Fleet Sizing)
    s2 = base_params.copy()
    s2["scenario_id"] = "s2"
    s2["name"] = "Parallel Lightering"
    s2["description"] = "Fleet expanded to 16 bancas, parallel gang dispatch (up to 3 bancas/mother boat), capacity 25."
    s2["num_small_boats"] = max(16, int(base_params.get("num_small_boats", 10)) + 6)
    s2["max_parallel_bancas"] = 3
    s2["small_boat_capacity"] = 25
    scenarios.append(s2)

    # 3. Channel Dredging & Direct Deep Berthing (Infrastructure CAPEX)
    s3 = base_params.copy()
    s3["scenario_id"] = "s3"
    s3["name"] = "Channel Dredging"
    s3["description"] = "Dredged river mouth (-3.5m MLLW): removes >1.8m draft lock, channel cap 5, transit 0.25h."
    s3["direct_dock_probability"] = 0.65
    s3["travel_time"] = 0.25
    s3["channel_transit_time"] = 0.15
    s3["channel_capacity"] = 5
    s3["dredged_channel"] = True
    scenarios.append(s3)

    # 4. Integrated Master Modernization Strategy (Combined Interventions)
    s4 = base_params.copy()
    s4["scenario_id"] = "s4"
    s4["name"] = "Integrated Master Strategy"
    s4["description"] = "Dredged channel (-3.5m) + expanded wharf berths + expanded parallel bancas + staggered scheduling."
    s4["num_berths"] = max(5, int(base_params.get("num_berths", 3)) + 3)
    s4["num_small_boats"] = max(14, int(base_params.get("num_small_boats", 10)) + 4)
    s4["max_parallel_bancas"] = 3
    s4["small_boat_capacity"] = 25
    s4["direct_dock_probability"] = 0.70
    s4["unload_time_mean"] = base_params.get("unload_time_mean", 1.0) * 0.70
    s4["unload_time"] = base_params.get("unload_time", 0.4) * 0.70
    s4["travel_time"] = 0.25
    s4["channel_transit_time"] = 0.15
    s4["channel_capacity"] = 5
    s4["dredged_channel"] = True
    s4["scheduling_priority"] = True
    s4["staggered_scheduling"] = True
    scenarios.append(s4)

    return scenarios


def get_paper_benchmark_scenario_definitions(base_arrival_rate: float = 0.45) -> List[Dict[str, Any]]:
    """
    Exact 13-Berth / 8-Banca / >1.8m Tidal-Draft Gate architecture described in
    'Quantitative Modeling and Simulation of Boat Traffic Flow and Congestion at the Mercedes Fish Port',
    calibrated with 1.2 km estuarine shuttle transit times, plus Integrated Master Modernization.
    """
    base = {
        "num_berths": 13,
        "num_small_boats": 8,
        "arrival_rate": base_arrival_rate,
        "unload_time_mean": 1.0,
        "small_boat_capacity": 20,
        "load_time": 0.25,
        "travel_time": 0.25,
        "unload_time": 0.30,
        "direct_dock_probability": 0.25,
        "channel_capacity": 3,
        "channel_transit_time": 0.20,
        "max_parallel_bancas": 2,
        "use_tidal_gate": True,
        "u_min_clearance": 0.30,
        "dredged_channel": False,
        "staggered_scheduling": False,
        "scheduling_priority": False,
    }

    s0 = base.copy()
    s0["scenario_id"] = "p0"
    s0["name"] = "1. Baseline (13 Berths)"
    s0["description"] = "13 wharf berths, 8 shuttle bancas, semi-diurnal >1.8m draft tidal gate active."

    s1 = base.copy()
    s1["scenario_id"] = "p1"
    s1["name"] = "2. Wharf Upgrade (16 Berths + Winches)"
    s1["description"] = "Expands slips from 13 to 16 and installs offloading winches (-40% quay unload duration)."
    s1["num_berths"] = 16
    s1["unload_time_mean"] = 0.60
    s1["unload_time"] = 0.18

    s2 = base.copy()
    s2["scenario_id"] = "p2"
    s2["name"] = "3. Channel Dredging (3.5 m MLLW)"
    s2["description"] = "Deepens river bar to -3.5m, removing low-tide draft lock, transit 0.14h, channel cap 5."
    s2["dredged_channel"] = True
    s2["travel_time"] = 0.18
    s2["channel_transit_time"] = 0.14
    s2["channel_capacity"] = 5

    s3 = base.copy()
    s3["scenario_id"] = "p3"
    s3["name"] = "4. Staggered Bulungan Windows"
    s3["description"] = "Tide-aligned arrival windows + buoyed channel (0.20h) + priority pelagic berthing."
    s3["staggered_scheduling"] = True
    s3["scheduling_priority"] = True
    s3["travel_time"] = 0.20
    s3["channel_transit_time"] = 0.16

    s4 = base.copy()
    s4["scenario_id"] = "p4"
    s4["name"] = "5. Integrated Master Modernization"
    s4["description"] = "Dredged 3.5m channel + 16 winched berths + 12 bancas + staggered scheduling."
    s4["num_berths"] = 16
    s4["num_small_boats"] = 12
    s4["max_parallel_bancas"] = 3
    s4["unload_time_mean"] = 0.60
    s4["unload_time"] = 0.18
    s4["dredged_channel"] = True
    s4["travel_time"] = 0.18
    s4["channel_transit_time"] = 0.14
    s4["channel_capacity"] = 5
    s4["staggered_scheduling"] = True
    s4["scheduling_priority"] = True

    return [s0, s1, s2, s3, s4]


def run_scenario(scenario_name: str, params: Dict[str, Any], num_replications: int = 5,
                 sim_time: float = 168.0, base_seed: int = 20261000,
                 warmup_time: float = 24.0) -> Dict[str, Any]:
    """
    Executes multiple independent replications of a scenario using Common Random Numbers (CRN).
    Aggregates point estimates, standard deviations, 95% Student's t CIs, P90 tail latency,
    cause-specific delay attribution, censored vessels, and full replication logs.
    """
    rep_avg_waits = []
    rep_median_waits = []
    rep_p90_waits = []
    rep_max_waits = []
    rep_tidal_waits = []
    rep_resource_waits = []
    rep_channel_waits = []
    rep_avg_totals = []
    rep_avg_services = []
    rep_queue_lq = []
    rep_completed = []
    rep_censored = []
    rep_throughput_hr = []
    rep_banyeras = []
    rep_berth_util = []
    rep_banca_util = []
    rep_channel_util = []
    rep_little_err = []
    rep_spoilage = []
    rep_ice = []
    rep_fuel = []
    rep_total_loss = []
    all_raw_waits = []
    all_raw_services = []
    replication_records = []
    hourly_arr_accum = [0.0] * 24
    last_stats_obj = None

    for i in range(num_replications):
        seed = base_seed + (i * 104729)  # Prime stride for stream independence
        stats = run_simulation(
            sim_time=sim_time,
            num_berths=params.get("num_berths", 3),
            num_small_boats=params.get("num_small_boats", 10),
            arrival_rate=params.get("arrival_rate", 0.34),
            unload_time_mean=params.get("unload_time_mean", 1.0),
            small_boat_capacity=params.get("small_boat_capacity", 20),
            load_time=params.get("load_time", 0.3),
            travel_time=params.get("travel_time", 0.5),
            unload_time=params.get("unload_time", 0.4),
            direct_dock_probability=params.get("direct_dock_probability", 0.15),
            channel_capacity=params.get("channel_capacity", 3),
            max_parallel_bancas=params.get("max_parallel_bancas", 1),
            seed=seed,
            channel_transit_time=params.get("channel_transit_time", 0.25),
            use_tidal_gate=params.get("use_tidal_gate", False),
            u_min_clearance=params.get("u_min_clearance", 0.30),
            dredged_channel=params.get("dredged_channel", False),
            staggered_scheduling=params.get("staggered_scheduling", False),
            scheduling_priority=params.get("scheduling_priority", False),
            warmup_time=warmup_time,
            quiet=True
        )
        last_stats_obj = stats
        kpi = stats.compute_summary_kpis()

        rep_avg_waits.append(kpi["avg_wait_time"])
        rep_median_waits.append(kpi["median_wait_time"])
        rep_p90_waits.append(kpi["p90_wait_time"])
        rep_max_waits.append(kpi["max_wait_time"])
        rep_tidal_waits.append(kpi["avg_tidal_wait_time"])
        rep_resource_waits.append(kpi["avg_resource_wait_time"])
        rep_channel_waits.append(kpi["avg_channel_wait_time"])
        rep_avg_totals.append(kpi["avg_total_time"])
        rep_avg_services.append(kpi["avg_service_time"])
        rep_queue_lq.append(kpi["time_avg_anchorage_queue"])
        rep_completed.append(kpi["boats_completed"])
        rep_censored.append(kpi["boats_in_system_end"])
        rep_throughput_hr.append(kpi["throughput_per_hour"])
        rep_banyeras.append(kpi["total_banyeras_landed"])
        rep_berth_util.append(kpi["berth_utilization"])
        rep_banca_util.append(kpi["banca_utilization"])
        rep_channel_util.append(kpi["channel_utilization"])
        rep_little_err.append(kpi["littles_law_error_pct"])
        rep_spoilage.append(kpi["total_spoilage_loss_php"])
        rep_ice.append(kpi["total_ice_loss_php"])
        rep_fuel.append(kpi["total_fuel_idle_php"])
        rep_total_loss.append(kpi["total_economic_penalty_php"])

        all_raw_waits.extend(stats.wait_times)
        all_raw_services.extend(stats.service_times)

        days = max(sim_time / 24.0, 1.0 / 24.0)
        for h in range(24):
            hourly_arr_accum[h] += stats.hourly_arrival_counts[h] / days

        replication_records.append({
            "scenario": scenario_name,
            "replication": i + 1,
            "seed": seed,
            "boats_arrived": kpi["boats_arrived"],
            "boats_completed": kpi["boats_completed"],
            "boats_censored_end": kpi["boats_in_system_end"],
            "throughput_per_hr": round(kpi["throughput_per_hour"], 4),
            "avg_wait_h": round(kpi["avg_wait_time"], 4),
            "p90_wait_h": round(kpi["p90_wait_time"], 4),
            "tidal_wait_h": round(kpi["avg_tidal_wait_time"], 4),
            "resource_wait_h": round(kpi["avg_resource_wait_time"], 4),
            "avg_service_h": round(kpi["avg_service_time"], 4),
            "avg_turnaround_h": round(kpi["avg_total_time"], 4),
            "queue_lq": round(kpi["time_avg_anchorage_queue"], 4),
            "berth_util_pct": round(kpi["berth_utilization"] * 100.0, 2),
            "banca_util_pct": round(kpi["banca_utilization"] * 100.0, 2),
            "channel_util_pct": round(kpi["channel_utilization"] * 100.0, 2),
            "littles_law_err_pct": round(kpi["littles_law_error_pct"], 2),
            "total_loss_php": round(kpi["total_economic_penalty_php"], 2),
        })

    n = max(1, num_replications)
    ci_wait = compute_confidence_interval(rep_avg_waits)
    ci_total = compute_confidence_interval(rep_avg_totals)
    ci_service = compute_confidence_interval(rep_avg_services)
    ci_loss = compute_confidence_interval(rep_total_loss)
    ci_lq = compute_confidence_interval(rep_queue_lq)

    hourly_profile_mean = [
        {"hour_of_day": h, "label": f"{h:02d}:00", "lambda_hat_per_hr": round(hourly_arr_accum[h] / n, 4)}
        for h in range(24)
    ]

    return {
        "name": scenario_name,
        "description": params.get("description", ""),
        "replications": num_replications,
        "warmup_time": warmup_time,
        "sim_time": sim_time,
        "avg_wait": ci_wait["mean"],
        "sd_wait": ci_wait["std"],
        "ci_wait_half_width": ci_wait["ci_half_width"],
        "ci_wait_lower": ci_wait["ci_lower"],
        "ci_wait_upper": ci_wait["ci_upper"],
        "avg_median_wait": sum(rep_median_waits) / n,
        "avg_p90_wait": sum(rep_p90_waits) / n,
        "avg_max_wait": sum(rep_max_waits) / n,
        "avg_tidal_wait": sum(rep_tidal_waits) / n,
        "avg_resource_wait": sum(rep_resource_waits) / n,
        "avg_channel_wait": sum(rep_channel_waits) / n,
        "avg_service": ci_service["mean"],
        "avg_total": ci_total["mean"],
        "sd_total": ci_total["std"],
        "ci_total_half_width": ci_total["ci_half_width"],
        "avg_queue_lq": ci_lq["mean"],
        "avg_completed": sum(rep_completed) / n,
        "avg_censored_end": sum(rep_censored) / n,
        "throughput_per_hour": sum(rep_throughput_hr) / n,
        "throughput_per_day": (sum(rep_throughput_hr) / n) * 24.0,
        "avg_banyeras_landed": sum(rep_banyeras) / n,
        "berth_utilization": sum(rep_berth_util) / n,
        "banca_utilization": sum(rep_banca_util) / n,
        "channel_utilization": sum(rep_channel_util) / n,
        "littles_law_error_pct": sum(rep_little_err) / n,
        "total_spoilage_loss_php": sum(rep_spoilage) / n,
        "total_ice_loss_php": sum(rep_ice) / n,
        "total_fuel_idle_php": sum(rep_fuel) / n,
        "total_economic_penalty_php": ci_loss["mean"],
        "sd_economic_penalty_php": ci_loss["std"],
        "raw_waits": all_raw_waits,
        "raw_services": all_raw_services,
        "replication_records": replication_records,
        "hourly_profile_mean": hourly_profile_mean,
        "sample_stats": last_stats_obj,
    }


def run_all_scenarios_for_ui(base_params: Optional[Dict[str, Any]] = None, num_replications: int = 5,
                             sim_time: float = 168.0, warmup_time: float = 24.0) -> List[Dict[str, Any]]:
    """
    Executes the 5-scenario evaluation suite for custom sidebar parameters.
    """
    if base_params is None:
        base_params = {
            "num_berths": 3,
            "num_small_boats": 10,
            "arrival_rate": 0.34,
            "unload_time_mean": 1.0,
            "small_boat_capacity": 20,
            "load_time": 0.3,
            "travel_time": 0.5,
            "unload_time": 0.4,
            "direct_dock_probability": 0.15,
            "channel_capacity": 3,
            "max_parallel_bancas": 1,
            "use_tidal_gate": False,
        }
        
    scenario_defs = get_default_scenario_definitions(base_params)
    return [
        run_scenario(
            scenario_name=s_def["name"],
            params=s_def,
            num_replications=num_replications,
            sim_time=sim_time,
            warmup_time=warmup_time,
        )
        for s_def in scenario_defs
    ]


def run_paper_benchmark_suite(num_replications: int = 30, sim_time: float = 168.0,
                                warmup_time: float = 24.0,
                                base_arrival_rate: float = 0.45) -> List[Dict[str, Any]]:
    """
    Executes the exact 13-Berth / 8-Banca / >1.8m Tidal Gate architecture suite
    matching the IEEE paper configurations across R CRN replications.
    """
    scenario_defs = get_paper_benchmark_scenario_definitions(base_arrival_rate=base_arrival_rate)
    return [
        run_scenario(
            scenario_name=s_def["name"],
            params=s_def,
            num_replications=num_replications,
            sim_time=sim_time,
            warmup_time=warmup_time,
        )
        for s_def in scenario_defs
    ]


def run_sensitivity_sweep(base_params: Dict[str, Any], param_name: str,
                          values: List[Any], num_replications: int = 10,
                          sim_time: float = 168.0, warmup_time: float = 24.0) -> List[Dict[str, Any]]:
    """
    Sweeps a single operational parameter across a grid using Common Random Numbers
    to identify the nonlinear congestion tipping point (rho >= 0.80 knee).
    """
    sweep_rows = []
    for val in values:
        p = base_params.copy()
        p[param_name] = val
        res = run_scenario(
            scenario_name=f"{param_name}={val}",
            params=p,
            num_replications=num_replications,
            sim_time=sim_time,
            warmup_time=warmup_time,
        )
        sweep_rows.append({
            "parameter": param_name,
            "value": val,
            "avg_wait_h": round(res["avg_wait"], 4),
            "ci_wait_half_width": round(res["ci_wait_half_width"], 4),
            "p90_wait_h": round(res["avg_p90_wait"], 4),
            "avg_turnaround_h": round(res["avg_total"], 4),
            "queue_lq": round(res["avg_queue_lq"], 4),
            "throughput_per_day": round(res["throughput_per_day"], 2),
            "berth_util_pct": round(res["berth_utilization"] * 100.0, 2),
            "banca_util_pct": round(res["banca_utilization"] * 100.0, 2),
            "total_loss_php": round(res["total_economic_penalty_php"], 2),
        })
    return sweep_rows


def print_comparison_table(results: List[Dict[str, Any]]):
    """Outputs high-precision academic comparison matrix to terminal."""
    print()
    print("=" * 124)
    print(f"{'SCENARIO PERFORMANCE COMPARISON (MEAN +/- 95% CI, P90 WAIT, THROUGHPUT X)':^124}")
    print("=" * 124)
    print(f"{'Scenario Name':<32} {'Wait Wq (h)':>16} {'P90 (h)':>9} {'Turn (h)':>10} {'X (bt/h)':>10} {'Lq':>8} {'Berth %':>9} {'Banca %':>9}")
    print("-" * 124)
    
    for r in results:
        wait_str = f"{r['avg_wait']:.2f} +/- {r['ci_wait_half_width']:.2f}"
        print(f"{r['name']:<32} "
              f"{wait_str:>16} "
              f"{r['avg_p90_wait']:>9.2f} "
              f"{r['avg_total']:>10.2f} "
              f"{r['throughput_per_hour']:>10.3f} "
              f"{r['avg_queue_lq']:>8.2f} "
              f"{r['berth_utilization']*100:>8.1f}% "
              f"{r['banca_utilization']*100:>8.1f}%")
              
    print("=" * 124)
    
    baseline = results[0]
    print()
    print(f"{'PERCENTAGE REDUCTION / IMPROVEMENT VS BASELINE':^124}")
    print("-" * 124)
    print(f"{'Scenario Name':<32} {'Wait Reduction':>22} {'Turnaround Reduction':>25} {'Throughput Gain':>22}")
    print("-" * 124)
    
    for r in results[1:]:
        wait_red = ((baseline["avg_wait"] - r["avg_wait"]) / max(baseline["avg_wait"], 1e-4)) * 100
        total_red = ((baseline["avg_total"] - r["avg_total"]) / max(baseline["avg_total"], 1e-4)) * 100
        thru_gain = ((r["throughput_per_hour"] - baseline["throughput_per_hour"]) / max(baseline["throughput_per_hour"], 1e-4)) * 100
        print(f"{r['name']:<32} "
              f"{wait_red:>21.1f}% "
              f"{total_red:>24.1f}% "
              f"{thru_gain:>21.1f}%")
    print("=" * 124)
