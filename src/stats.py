# src/stats.py
"""
Comprehensive Statistical & Output Analysis Engine for Mercedes Fish Port Simulation.
Implements:
1. Time-weighted queue length and resource utilization integrals
2. Verification of Little's Law: L_q = lambda * W_q
3. Student's t-distribution 95% Confidence Intervals & Half-Widths
4. Direct aggregation for the 14 CNSC Research Proposal KPIs
"""

import math
from typing import Any, Dict, List, Optional
from src.entities import MediumBoat


class StatsCollector:
    """
    Collects fine-grained event, delay-attribution, hourly diurnal, and
    time-series telemetry throughout a simulation run.
    """
    def __init__(self, sim_time: float = 168.0, num_berths: int = 3,
                 num_small_boats: int = 10, channel_capacity: int = 3,
                 warmup_time: float = 0.0):
        self.sim_time = sim_time
        self.warmup_time = warmup_time
        self.num_berths = num_berths
        self.num_small_boats = num_small_boats
        self.channel_capacity = channel_capacity
        
        # Vessel outcome metrics
        self.active_boats: Dict[int, MediumBoat] = {}
        self.completed_boats: List[MediumBoat] = []
        self.censored_boats: List[MediumBoat] = []
        self.wait_times: List[float] = []
        self.tidal_wait_times: List[float] = []
        self.resource_wait_times: List[float] = []
        self.service_times: List[float] = []
        self.total_times: List[float] = []
        self.channel_wait_times: List[float] = []
        self.spoilage_losses: List[float] = []
        self.ice_losses: List[float] = []
        self.fuel_idle_costs: List[float] = []
        
        self.boats_arrived = 0
        self.boats_completed = 0
        self.direct_dock_count = 0
        self.lightering_count = 0
        self.total_banyeras_landed = 0
        
        # Diurnal hourly binning (24h clock) to support Eq. (1) empirical arrival intensity
        self.hourly_arrival_counts: List[int] = [0] * 24
        self.hourly_direct_counts: List[int] = [0] * 24
        self.hourly_lightering_counts: List[int] = [0] * 24
        
        # State trajectory log
        self.state_trajectory: List[Dict[str, float]] = []
        
        # Time-weighted tracking variables
        self.last_queue_update = warmup_time
        self.current_queue_len = 0
        self.cumulative_queue_time = 0.0  # Integral of Q(t) dt
        
        self.last_berth_update = warmup_time
        self.current_berths_busy = 0
        self.cumulative_berth_busy_time = 0.0  # Integral of B(t) dt
        
        self.last_banca_update = warmup_time
        self.current_bancas_busy = 0
        self.cumulative_banca_busy_time = 0.0  # Integral of S(t) dt
        
        self.last_channel_update = warmup_time
        self.current_channel_busy = 0
        self.cumulative_channel_busy_time = 0.0  # Integral of C(t) dt

    def reset_after_warmup(self, now: float):
        """Reset transient warm-up counters at t = warmup_time while keeping live occupancy."""
        self.boats_arrived = 0
        self.boats_completed = 0
        self.direct_dock_count = 0
        self.lightering_count = 0
        self.total_banyeras_landed = 0
        self.completed_boats.clear()
        self.censored_boats.clear()
        self.wait_times.clear()
        self.tidal_wait_times.clear()
        self.resource_wait_times.clear()
        self.service_times.clear()
        self.total_times.clear()
        self.channel_wait_times.clear()
        self.spoilage_losses.clear()
        self.ice_losses.clear()
        self.fuel_idle_costs.clear()
        self.hourly_arrival_counts = [0] * 24
        self.hourly_direct_counts = [0] * 24
        self.hourly_lightering_counts = [0] * 24
        self.state_trajectory.clear()

        self.last_queue_update = now
        self.cumulative_queue_time = 0.0
        self.last_berth_update = now
        self.cumulative_berth_busy_time = 0.0
        self.last_banca_update = now
        self.cumulative_banca_busy_time = 0.0
        self.last_channel_update = now
        self.cumulative_channel_busy_time = 0.0

    def record_boat_arrival(self, boat: Optional[MediumBoat] = None, now: Optional[float] = None):
        """Invoked when a medium boat reaches the outer roadstead."""
        self.boats_arrived += 1
        if boat is not None:
            self.active_boats[boat.id] = boat
            hour_bin = int((now if now is not None else boat.arrival_time) % 24.0)
            self.hourly_arrival_counts[hour_bin] += 1
            if boat.direct_dock:
                self.hourly_direct_counts[hour_bin] += 1
            else:
                self.hourly_lightering_counts[hour_bin] += 1

    def update_anchorage_queue(self, now: float, delta: int):
        """Update time-weighted anchorage queue length integral."""
        if now >= self.warmup_time:
            effective_start = max(self.last_queue_update, self.warmup_time)
            dt = max(0.0, now - effective_start)
            self.cumulative_queue_time += self.current_queue_len * dt
            self.last_queue_update = now
        self.current_queue_len = max(0, self.current_queue_len + delta)

    def update_berth_occupancy(self, now: float, busy_count: int):
        """Update time-weighted berth utilization integral."""
        if now >= self.warmup_time:
            effective_start = max(self.last_berth_update, self.warmup_time)
            dt = max(0.0, now - effective_start)
            self.cumulative_berth_busy_time += self.current_berths_busy * dt
            self.last_berth_update = now
        self.current_berths_busy = busy_count

    def update_banca_occupancy(self, now: float, busy_count: int):
        """Update time-weighted small boat utilization integral."""
        if now >= self.warmup_time:
            effective_start = max(self.last_banca_update, self.warmup_time)
            dt = max(0.0, now - effective_start)
            self.cumulative_banca_busy_time += self.current_bancas_busy * dt
            self.last_banca_update = now
        self.current_bancas_busy = busy_count

    def update_channel_occupancy(self, now: float, busy_count: int):
        """Update time-weighted river channel utilization integral."""
        if now >= self.warmup_time:
            effective_start = max(self.last_channel_update, self.warmup_time)
            dt = max(0.0, now - effective_start)
            self.cumulative_channel_busy_time += self.current_channel_busy * dt
            self.last_channel_update = now
        self.current_channel_busy = busy_count

    def record_trajectory_sample(self, now: float, tide_depth_m: float):
        """Record hourly/periodic system state snapshot."""
        if now >= self.warmup_time:
            self.state_trajectory.append({
                "time_h": round(now - self.warmup_time, 3),
                "hour_of_day": round(now % 24.0, 2),
                "queue_len": self.current_queue_len,
                "berths_busy": self.current_berths_busy,
                "bancas_busy": self.current_bancas_busy,
                "channel_busy": self.current_channel_busy,
                "tide_depth_m": round(tide_depth_m, 3),
            })

    def record_boat_completion(self, boat: MediumBoat):
        """Invoked upon vessel departure from the port boundary."""
        self.active_boats.pop(boat.id, None)
        self.boats_completed += 1
        self.total_banyeras_landed += boat.cargo
        self.completed_boats.append(boat)
        self.wait_times.append(boat.wait_time_anchorage)
        self.tidal_wait_times.append(boat.tidal_wait_time)
        self.resource_wait_times.append(boat.resource_wait_time)
        self.service_times.append(boat.service_time)
        self.total_times.append(boat.total_port_time)
        self.channel_wait_times.append(boat.channel_wait_time)
        self.spoilage_losses.append(boat.spoilage_loss_php)
        self.ice_losses.append(boat.ice_loss_php)
        self.fuel_idle_costs.append(boat.fuel_idle_loss_php)
        
        if boat.direct_dock:
            self.direct_dock_count += 1
        else:
            self.lightering_count += 1

    def finalize(self, end_time: float):
        """Ensure time-integrals run until end of simulation window & snapshot censored vessels."""
        self.update_anchorage_queue(end_time, 0)
        self.update_berth_occupancy(end_time, self.current_berths_busy)
        self.update_banca_occupancy(end_time, self.current_bancas_busy)
        self.update_channel_occupancy(end_time, self.current_channel_busy)
        self.censored_boats = list(self.active_boats.values())

    @staticmethod
    def _percentile(sorted_vals: List[float], pct: float) -> float:
        if not sorted_vals:
            return 0.0
        idx = (pct / 100.0) * (len(sorted_vals) - 1)
        lo = int(math.floor(idx))
        hi = min(len(sorted_vals) - 1, lo + 1)
        frac = idx - lo
        return sorted_vals[lo] + frac * (sorted_vals[hi] - sorted_vals[lo])

    def export_event_log(self, end_time: Optional[float] = None) -> List[Dict[str, Any]]:
        """Return vessel-level event log records including censored end-of-run craft."""
        rows = [b.to_event_record(completed=True) for b in self.completed_boats]
        cur_t = end_time if end_time is not None else (self.warmup_time + self.sim_time)
        for b in self.censored_boats:
            rows.append(b.to_event_record(completed=False, now=cur_t))
        rows.sort(key=lambda r: r["arrival_a_h"])
        return rows

    def compute_hourly_profile(self) -> List[Dict[str, Any]]:
        """Compute Eq. (1) empirical hourly arrival intensity lambda_hat_h."""
        days = max(self.sim_time / 24.0, 1.0 / 24.0)
        return [
            {
                "hour_of_day": h,
                "label": f"{h:02d}:00–{(h + 1) % 24:02d}:00",
                "total_arrivals": self.hourly_arrival_counts[h],
                "direct_arrivals": self.hourly_direct_counts[h],
                "lightering_arrivals": self.hourly_lightering_counts[h],
                "empirical_lambda_per_hr": round(self.hourly_arrival_counts[h] / days, 4),
            }
            for h in range(24)
        ]

    def compute_summary_kpis(self) -> Dict[str, float]:
        """Compute point estimates, tail percentiles, delay attribution, and Little's Law check."""
        t_span = max(self.sim_time, 1.0)
        n_comp = len(self.wait_times)
        
        avg_wait = sum(self.wait_times) / n_comp if n_comp else 0.0
        max_wait = max(self.wait_times) if n_comp else 0.0
        sorted_waits = sorted(self.wait_times)
        median_wait = self._percentile(sorted_waits, 50.0)
        p90_wait = self._percentile(sorted_waits, 90.0)
        p95_wait = self._percentile(sorted_waits, 95.0)
        
        avg_tidal_wait = sum(self.tidal_wait_times) / n_comp if n_comp else 0.0
        avg_resource_wait = sum(self.resource_wait_times) / n_comp if n_comp else 0.0
        avg_channel_wait = sum(self.channel_wait_times) / n_comp if n_comp else 0.0
        avg_service = sum(self.service_times) / len(self.service_times) if self.service_times else 0.0
        avg_total = sum(self.total_times) / len(self.total_times) if self.total_times else 0.0
        
        # Time-weighted integrals
        l_q = self.cumulative_queue_time / t_span
        util_berth = self.cumulative_berth_busy_time / (self.num_berths * t_span)
        util_banca = self.cumulative_banca_busy_time / (self.num_small_boats * t_span)
        util_channel = self.cumulative_channel_busy_time / (self.channel_capacity * t_span)
        
        # Effective arrival/departure rate X = N_dep / T and Little's Law check (L_q = lambda * W_q)
        throughput_hr = self.boats_completed / t_span
        littles_law_expected_lq = throughput_hr * avg_wait
        littles_law_error_pct = (abs(l_q - littles_law_expected_lq) / max(l_q, 1e-4)) * 100.0 if l_q > 0.05 else 0.0

        total_spoilage = sum(self.spoilage_losses)
        total_ice = sum(self.ice_losses)
        total_fuel_idle = sum(self.fuel_idle_costs)

        return {
            "boats_arrived": self.boats_arrived,
            "boats_completed": self.boats_completed,
            "boats_in_system_end": len(self.censored_boats),
            "total_banyeras_landed": self.total_banyeras_landed,
            "throughput_per_hour": throughput_hr,
            "throughput_per_day": throughput_hr * 24.0,
            "direct_dock_count": self.direct_dock_count,
            "lightering_count": self.lightering_count,
            "avg_wait_time": avg_wait,
            "median_wait_time": median_wait,
            "p90_wait_time": p90_wait,
            "p95_wait_time": p95_wait,
            "max_wait_time": max_wait,
            "avg_tidal_wait_time": avg_tidal_wait,
            "avg_resource_wait_time": avg_resource_wait,
            "avg_channel_wait_time": avg_channel_wait,
            "avg_service_time": avg_service,
            "avg_total_time": avg_total,
            "time_avg_anchorage_queue": l_q,
            "berth_utilization": min(1.0, util_berth),
            "banca_utilization": min(1.0, util_banca),
            "channel_utilization": min(1.0, util_channel),
            "littles_law_error_pct": littles_law_error_pct,
            "total_spoilage_loss_php": total_spoilage,
            "total_ice_loss_php": total_ice,
            "total_fuel_idle_php": total_fuel_idle,
            "total_economic_penalty_php": total_spoilage + total_ice + total_fuel_idle,
        }

    def summary(self) -> str:
        """Formatted terminal summary string."""
        kpis = self.compute_summary_kpis()
        lines = [
            "=" * 60,
            "MERCEDES FISH PORT - SIMULATION OUTPUT ANALYSIS",
            "=" * 60,
            f"Simulation Duration:             {self.sim_time:.1f} hours ({self.sim_time/24:.1f} days)",
            f"Boats Arrived:                   {kpis['boats_arrived']}",
            f"Boats Completed:                 {kpis['boats_completed']}",
            f"Vessels In-System (Censored):    {kpis['boats_in_system_end']}",
            f"Throughput (X):                  {kpis['throughput_per_hour']:.3f} boats/hr ({kpis['throughput_per_day']:.1f}/day)",
            "-" * 60,
            f"Average Anchorage Wait (W_q):    {kpis['avg_wait_time']:.2f} hours",
            f"  -> Tidal Gate Wait:            {kpis['avg_tidal_wait_time']:.2f} hours",
            f"  -> Resource Queue Wait:        {kpis['avg_resource_wait_time']:.2f} hours",
            f"P90 / Max Anchorage Wait:        {kpis['p90_wait_time']:.2f}h / {kpis['max_wait_time']:.2f}h",
            f"Average Service Duration:        {kpis['avg_service_time']:.2f} hours",
            f"Average Total Turnaround:        {kpis['avg_total_time']:.2f} hours",
            f"Time-Avg Anchorage Queue (L_q):  {kpis['time_avg_anchorage_queue']:.2f} vessels",
            "-" * 60,
            f"Wharf Berth Utilization:         {kpis['berth_utilization']*100:.1f}%",
            f"Shuttle Banca Utilization:       {kpis['banca_utilization']*100:.1f}%",
            f"River Channel Density/Util:      {kpis['channel_utilization']*100:.1f}%",
            f"Little's Law Consistency Error:  {kpis['littles_law_error_pct']:.2f}%",
            "-" * 60,
            f"Aggregate Catch Spoilage Loss:   PHP {kpis['total_spoilage_loss_php']:,.2f}",
            f"Aggregate Crushed Ice Penalty:   PHP {kpis['total_ice_loss_php']:,.2f}",
            f"Aggregate Vessel Idle Fuel Burn: PHP {kpis['total_fuel_idle_php']:,.2f}",
            "=" * 60
        ]
        return "\n".join(lines)


def compute_confidence_interval(data: List[float], confidence: float = 0.95) -> Dict[str, float]:
    """
    Calculate mean, standard deviation, and Student's t 95% Confidence Interval.
    Uses exact t-distribution critical values for small sample sizes n (2 to 30).
    """
    n = len(data)
    if n == 0:
        return {"mean": 0.0, "std": 0.0, "ci_half_width": 0.0, "ci_lower": 0.0, "ci_upper": 0.0, "n": 0}
    
    mean = sum(data) / n
    if n == 1:
        return {"mean": mean, "std": 0.0, "ci_half_width": 0.0, "ci_lower": mean, "ci_upper": mean, "n": 1}

    variance = sum((x - mean) ** 2 for x in data) / (n - 1)
    std = math.sqrt(variance)
    
    # Student's t critical values for two-sided alpha=0.05
    # Degrees of freedom df = n - 1
    t_table = {
        1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571,
        6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
        11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131,
        16: 2.120, 17: 2.110, 18: 2.101, 19: 2.093, 20: 2.086,
        21: 2.080, 22: 2.074, 23: 2.069, 24: 2.064, 25: 2.060,
        26: 2.056, 27: 2.052, 28: 2.048, 29: 2.045, 30: 2.042,
        40: 2.021, 60: 2.000, 120: 1.980
    }
    df = n - 1
    if df in t_table:
        t_val = t_table[df]
    elif df <= 30:
        t_val = 2.042
    elif df < 60:
        t_val = 2.021
    elif df < 120:
        t_val = 2.000
    else:
        t_val = 1.960
    
    half_width = t_val * (std / math.sqrt(n))
    return {
        "mean": mean,
        "std": std,
        "ci_half_width": half_width,
        "ci_lower": max(0.0, mean - half_width),
        "ci_upper": mean + half_width,
        "n": n
    }
