# src/model.py
"""
Discrete-Event Simulation (DES) Core Engine for Mercedes Fish Port.
Engineered using SimPy with:
1. 4-Tier Constrained Maritime Network (Anchorage, Channel, Bancas, Wharf Berths)
2. Diurnal Non-Homogeneous Poisson Process (NHPP) via Thinning Algorithm
3. Parallel Lightering (Gang Allocation) with Physical Wharf Berth Contention
4. Common Random Numbers (CRN) using Lehmer LCG (M31 = 2^31 - 1)
"""

import math
import simpy
from typing import Optional, Dict, Any

from src.entities import MediumBoat
from src.resources import MercedesPort
from src.stats import StatsCollector
from src.prng import CRNStreamManager, VariateSampler


def compute_tidal_depth(hour_of_day: float, dredged_channel: bool = False) -> float:
    """
    Semi-diurnal estuarine water depth H(t) in meters (Eq. 3 / 3D Digital Twin).
    Undredged baseline: +0.60m (low tide) to +2.10m (high tide), 12h period, peak at 06:00 & 18:00.
    Dredged channel (-3.5m MLLW): +2.75m to +4.25m, eliminating low-tide draft lock.
    """
    t = hour_of_day % 24.0
    mean_depth = 3.50 if dredged_channel else 1.35
    return mean_depth + 0.75 * math.cos((t - 6.0) * (math.pi / 6.0))


def next_tidal_clearance_delay(arrival_t: float, draft_m: float, u_min: float = 0.30,
                               dredged_channel: bool = False) -> Optional[float]:
    """
    Evaluates tidal-draft eligibility Phi_i(t) = 1{H(t) >= draft_i + u_min} (Paper Eq. 4).
    Returns:
      0.0   if channel is immediately navigable on arrival,
      dt>0  hours until tide rises to meet required depth within the 6h half-cycle,
      None  if vessel draft + u_min exceeds even peak high tide (+2.10m undredged).
    """
    req_depth = draft_m + u_min
    if compute_tidal_depth(arrival_t, dredged_channel) >= req_depth:
        return 0.0
    max_possible_depth = (3.50 if dredged_channel else 1.35) + 0.75
    if req_depth > max_possible_depth:
        return None
    step = 0.05
    elapsed = step
    while elapsed <= 12.0:
        if compute_tidal_depth(arrival_t + elapsed, dredged_channel) >= req_depth:
            return elapsed
        elapsed += step
    return None


def calculate_baseline_daily_mean_intensity(base_rate: float = 0.15,
                                            peak_multiplier: float = 1.8) -> float:
    """Computes exact 24h mean intensity of the uncoordinated NHPP curve."""
    step = 0.1
    total = 0.0
    t = 0.0
    sigma1, sigma2 = 1.5, 1.2
    while t < 24.0 - 1e-9:
        p1 = peak_multiplier * math.exp(-((t - 6.0) ** 2) / (2 * (sigma1 ** 2)))
        p2 = (peak_multiplier * 0.6) * math.exp(-((t - 16.5) ** 2) / (2 * (sigma2 ** 2)))
        total += (base_rate + p1 + p2) * step
        t += step
    return total / 24.0


def calculate_nhpp_intensity(hour_of_day: float, base_rate: float = 0.15,
                             peak_multiplier: float = 1.8,
                             staggered_scheduling: bool = False) -> float:
    """
    Diurnal arrival intensity function lambda(t) for Mercedes Fish Port.
    Reflects the early morning wholesale 'Bulungan' rush and afternoon returns.
    When staggered_scheduling=True, flattens concentrated peak surges and shifts arrivals
    toward navigable tidal windows while conserving exact expected daily vessel volume.
    """
    t = hour_of_day % 24.0

    if staggered_scheduling:
        mean_lam = calculate_baseline_daily_mean_intensity(base_rate=base_rate, peak_multiplier=peak_multiplier)
        # Zero-mean cosine over 12h semi-diurnal cycle guarantees exact conservation of expected daily volume
        tide_weight = 1.0 + 0.42 * math.cos((t - 6.0) * (math.pi / 6.0))
        return max(0.05, mean_lam * tide_weight)
    else:
        sigma1, sigma2 = 1.5, 1.2
        mu2 = 16.5
        amp1 = peak_multiplier
        amp2 = peak_multiplier * 0.6

    # Peak 1: Dawn Bulungan Market (06:00 AM, aligned with morning high tide)
    peak1 = amp1 * math.exp(-((t - 6.0) ** 2) / (2 * (sigma1 ** 2)))

    # Peak 2: Afternoon Return
    peak2 = amp2 * math.exp(-((t - mu2) ** 2) / (2 * (sigma2 ** 2)))

    return base_rate + peak1 + peak2


def direct_dock_process(env: simpy.Environment, boat: MediumBoat, port: MercedesPort,
                        unload_time_mean: float, channel_transit_time: float,
                        docking_sampler: VariateSampler, stats: StatsCollector,
                        use_tidal_gate: bool = False, u_min_clearance: float = 0.30,
                        dredged_channel: bool = False, tidal_wait_needed: float = 0.0,
                        quiet: bool = True):
    """
    Process for a medium vessel executing direct wharf berthing:
    1. Queues at outer anchorage until berth slot, tidal gate, and inbound channel clear
    2. Ends anchorage wait and transits inbound river mouth channel to berth
    3. Executes docking maneuver and direct cargo discharge
    4. Releases berth, transits outbound channel, and departs
    """
    stats.update_anchorage_queue(env.now, delta=+1)
    prio = -1 if (port.priority_queue and boat.cargo >= 130) else 0

    # Wait for rising tide clearance if Eq. (4) tidal gate blocks low-tide passage
    if use_tidal_gate and tidal_wait_needed > 0.0:
        boat.tidal_wait_time = tidal_wait_needed
        yield env.timeout(tidal_wait_needed)

    # Reserve wharf berth before committing into narrow river channel
    berth_ctx = port.berths.request(priority=prio) if port.priority_queue else port.berths.request()
    with berth_ctx as berth_req:
        yield berth_req

        # Acquire inbound channel transit slot
        chan_req_start = env.now
        with port.channel.request() as chan_req:
            yield chan_req
            boat.channel_wait_time += (env.now - chan_req_start)

            # Anchorage waiting ends the moment vessel clears channel entry with berth assigned
            boat.anchorage_exit = env.now
            boat.wait_time_anchorage = boat.anchorage_exit - boat.arrival_time
            boat.service_start = env.now
            stats.update_anchorage_queue(env.now, delta=-1)
            stats.update_channel_occupancy(env.now, port.channel.count)
            stats.update_berth_occupancy(env.now, port.berths.count)

            # Traverse inbound channel to wharf
            boat.channel_transit_time += channel_transit_time
            yield env.timeout(channel_transit_time)
            stats.update_channel_occupancy(env.now, max(0, port.channel.count - 1))

        # Docking maneuver & direct unloading operation at berth
        # Coordinated scheduling pre-assigns berth slips, tightening docking maneuver variance
        if port.priority_queue:
            maneuver_time = docking_sampler.triangular(0.10, 0.20, 0.32)
        else:
            maneuver_time = docking_sampler.triangular(0.20, 0.35, 0.60)
        boat.docking_maneuver_time = maneuver_time
        yield env.timeout(maneuver_time)
        
        unload_duration = docking_sampler.exponential(1.0 / max(0.1, unload_time_mean))
        yield from port.unload_direct_at_berth(boat, unload_duration, quiet=quiet)
        boat.remaining_cargo = 0
        stats.update_berth_occupancy(env.now, max(0, port.berths.count - 1))

    # Outbound Channel Transit
    out_chan_start = env.now
    with port.channel.request() as chan_req:
        yield chan_req
        boat.channel_wait_time += (env.now - out_chan_start)
        stats.update_channel_occupancy(env.now, port.channel.count)
        boat.channel_transit_time += channel_transit_time
        yield env.timeout(channel_transit_time)
        stats.update_channel_occupancy(env.now, max(0, port.channel.count - 1))

    boat.service_end = env.now

    # Finalize vessel metrics
    boat.finalize_metrics(departure_now=env.now)
    stats.record_boat_completion(boat)
    
    if not quiet:
        print(f"[{env.now:.1f}] {boat.name} Direct Unload Complete. Wait: {boat.wait_time_anchorage:.2f}h, Total: {boat.total_port_time:.2f}h")


def parallel_lightering_worker(env: simpy.Environment, mother_boat: MediumBoat, port: MercedesPort,
                               banca_id: int, small_boat_capacity: int, load_time: float,
                               travel_time: float, unload_time: float,
                               stats: StatsCollector, priority: int = 0, quiet: bool = True):
    """
    Sub-process for an individual shuttle banca servicing a mother vessel.
    Runs concurrently with other bancas until the mother vessel's fish cargo is depleted.
    """
    while mother_boat.remaining_cargo > 0:
        # Determine cargo parcel for this trip
        cargo_this_trip = min(small_boat_capacity, mother_boat.remaining_cargo)
        mother_boat.remaining_cargo -= cargo_this_trip
        
        # Execute 4-step lightering cycle (Load -> Channel In -> Berth Unload -> Channel Out)
        yield from port.execute_shuttle_trip(
            mother_boat=mother_boat,
            banca_id=banca_id,
            load_time=load_time,
            travel_time=travel_time,
            unload_time=unload_time,
            cargo_units=cargo_this_trip,
            quiet=quiet,
            stats=stats,
            priority=priority
        )
        mother_boat.banca_trips_completed += 1


def lightering_process(env: simpy.Environment, mother_boat: MediumBoat, port: MercedesPort,
                       small_boat_capacity: int, load_time: float, travel_time: float,
                       unload_time: float, max_parallel_bancas: int,
                       stats: StatsCollector, quiet: bool = True):
    """
    Lightering operation for a mother commercial vessel at outer anchorage:
    1. Arrives in anchorage, enters queue.
    2. Requests a gang of up to k parallel small bancas from the pool.
    3. First banca arrival marks the end of anchorage waiting delay.
    4. Bancas operate in parallel, transferring fish crates to the wharf apron.
    5. Releases bancas and departs anchorage.
    """
    stats.update_anchorage_queue(env.now, delta=+1)
    mother_boat.banca_trips_needed = math.ceil(mother_boat.cargo / small_boat_capacity)
    prio = -1 if (port.priority_queue and mother_boat.cargo >= 130) else 0
    
    # Request first shuttle banca (measures true congestion wait experienced)
    first_banca_req = port.small_boats.request(priority=prio) if port.priority_queue else port.small_boats.request()
    yield first_banca_req
    
    # Record anchorage wait exit
    mother_boat.anchorage_exit = env.now
    mother_boat.wait_time_anchorage = mother_boat.anchorage_exit - mother_boat.arrival_time
    mother_boat.service_start = env.now
    stats.update_anchorage_queue(env.now, delta=-1)
    stats.update_banca_occupancy(env.now, port.small_boats.count)
    
    # Determine how many additional bancas can be assigned in parallel
    assigned_requests = [first_banca_req]
    workers = []
    
    # Try grabbing up to (max_parallel_bancas - 1) additional bancas if available
    for _ in range(max_parallel_bancas - 1):
        if port.small_boats.count < port.num_small_boats and mother_boat.remaining_cargo > small_boat_capacity:
            req = port.small_boats.request(priority=prio) if port.priority_queue else port.small_boats.request()
            assigned_requests.append(req)
        else:
            break
            
    mother_boat.parallel_bancas_assigned = len(assigned_requests)
    stats.update_banca_occupancy(env.now, port.small_boats.count)
    
    # Launch parallel lightering worker processes
    for idx, _ in enumerate(assigned_requests):
        w = env.process(parallel_lightering_worker(
            env=env,
            mother_boat=mother_boat,
            port=port,
            banca_id=idx + 1,
            small_boat_capacity=small_boat_capacity,
            load_time=load_time,
            travel_time=travel_time,
            unload_time=unload_time,
            stats=stats,
            priority=prio,
            quiet=quiet
        ))
        workers.append(w)
        
    # Wait until all cargo is cleared by parallel workers
    yield simpy.AllOf(env, workers)
    
    # Release all reserved small boats
    for req in assigned_requests:
        port.small_boats.release(req)
    stats.update_banca_occupancy(env.now, port.small_boats.count)
    
    mother_boat.service_end = env.now
    mother_boat.finalize_metrics(departure_now=env.now)
    stats.record_boat_completion(mother_boat)
    
    if not quiet:
        print(f"[{env.now:.1f}] {mother_boat.name} Lightering Depleted. Trips: {mother_boat.banca_trips_completed}, Total: {mother_boat.total_port_time:.2f}h")


def trajectory_monitor_process(env: simpy.Environment, stats: StatsCollector,
                               warmup_time: float, dredged_channel: bool):
    """Handles warm-up stats reset and records hourly state trajectory samples."""
    if warmup_time > 0:
        yield env.timeout(warmup_time)
        stats.reset_after_warmup(env.now)
    while True:
        tide_m = compute_tidal_depth(env.now, dredged_channel=dredged_channel)
        stats.record_trajectory_sample(env.now, tide_m)
        yield env.timeout(1.0)


def boat_arrival_nhpp_generator(env: simpy.Environment, port: MercedesPort, crn: CRNStreamManager,
                                base_arrival_rate: float, unload_time_mean: float,
                                small_boat_capacity: int, load_time: float, travel_time: float,
                                unload_time: float, direct_dock_probability: float,
                                max_parallel_bancas: int, stats: StatsCollector,
                                channel_transit_time: float = 0.25,
                                use_tidal_gate: bool = False,
                                u_min_clearance: float = 0.30,
                                dredged_channel: bool = False,
                                staggered_scheduling: bool = False,
                                paper_tide_mode: bool = False,
                                quiet: bool = True):
    """
    Generates fishing vessel arrivals via Diurnal Non-Homogeneous Poisson Process (NHPP)
    using the Lewis-Shedler Thinning Algorithm (paced Erlang-2 slots when staggered).
    """
    arrival_stream = crn.get_stream("arrivals")
    cargo_stream = crn.get_stream("cargo")
    docking_stream = crn.get_stream("docking")
    
    # Upper bound intensity lambda_max across 24h
    base_rate = max(0.05, base_arrival_rate)
    peak_multiplier = 1.8 * (base_arrival_rate / 0.34)
    mean_lam = calculate_baseline_daily_mean_intensity(base_rate=base_rate, peak_multiplier=peak_multiplier)
    lambda_max = max(base_rate + (peak_multiplier * 1.6), mean_lam * 1.45) + 0.05
    
    boat_id_counter = 0
    vessel_classes = ["Basnig", "Purse Seiner", "Ring-Netter"]
    
    while True:
        # Step 1: Candidate interval from Poisson(lambda_max) or paced Erlang-2 slot schedule
        if staggered_scheduling:
            delta_t = arrival_stream.exponential(lambda_max * 2.0) + arrival_stream.exponential(lambda_max * 2.0)
        else:
            delta_t = arrival_stream.exponential(lambda_max)
        yield env.timeout(delta_t)
        t = env.now
        
        # Step 2: Evaluate instantaneous diurnal intensity lambda(t)
        current_lambda = calculate_nhpp_intensity(
            t, base_rate=base_rate, peak_multiplier=peak_multiplier,
            staggered_scheduling=staggered_scheduling
        )
        acceptance_prob = min(1.0, current_lambda / lambda_max)
        
        # Step 3: Acceptance-Rejection Thinning test
        if arrival_stream.uniform(0.0, 1.0) <= acceptance_prob:
            boat_id_counter += 1
            cargo_units = cargo_stream.randint(50, 200)
            v_class = vessel_classes[(boat_id_counter - 1) % 3]
            draft_m = round(docking_stream.uniform(1.30, 2.15 if paper_tide_mode else 2.30), 2)
            tide_depth_now = compute_tidal_depth(t, dredged_channel=dredged_channel)

            if use_tidal_gate:
                if paper_tide_mode:
                    # Paper Table I rule: heavy >2.05m craft lighter offshore; >1.8m craft await rising tide (<1.50m lock)
                    if draft_m > 2.05 and not dredged_channel:
                        tidal_delay = None
                    elif draft_m > 1.80 and tide_depth_now < 1.50 and not dredged_channel:
                        el = 0.05
                        while el <= 12.0 and compute_tidal_depth(t + el, dredged_channel=dredged_channel) < 1.50:
                            el += 0.05
                        tidal_delay = el
                    else:
                        tidal_delay = 0.0
                else:
                    if draft_m > 2.15:
                        tidal_delay = None
                    else:
                        tidal_delay = next_tidal_clearance_delay(
                            t, draft_m=draft_m, u_min=u_min_clearance, dredged_channel=dredged_channel
                        )
                eligible_now = (tidal_delay == 0.0)
                is_direct = (tidal_delay is not None)
                tidal_wait_needed = tidal_delay if (tidal_delay is not None) else 0.0
            else:
                eligible_now = (tide_depth_now >= draft_m + u_min_clearance) or dredged_channel
                is_direct = (docking_stream.uniform(0.0, 1.0) < direct_dock_probability)
                tidal_wait_needed = 0.0
            
            vessel = MediumBoat(
                id=boat_id_counter,
                name=f"Vessel_{boat_id_counter}",
                arrival_time=env.now,
                cargo=cargo_units,
                boat_type="medium",
                direct_dock=is_direct,
                vessel_class=v_class,
                draft_m=draft_m,
                tidal_gate_eligible_at_arrival=eligible_now,
                tide_depth_at_arrival_m=tide_depth_now,
            )
            stats.record_boat_arrival(boat=vessel, now=env.now)
            
            if is_direct:
                env.process(direct_dock_process(
                    env=env,
                    boat=vessel,
                    port=port,
                    unload_time_mean=unload_time_mean,
                    channel_transit_time=channel_transit_time,
                    docking_sampler=docking_stream,
                    stats=stats,
                    use_tidal_gate=use_tidal_gate,
                    u_min_clearance=u_min_clearance,
                    dredged_channel=dredged_channel,
                    tidal_wait_needed=tidal_wait_needed,
                    quiet=quiet
                ))
            else:
                env.process(lightering_process(
                    env=env,
                    mother_boat=vessel,
                    port=port,
                    small_boat_capacity=small_boat_capacity,
                    load_time=load_time,
                    travel_time=travel_time,
                    unload_time=unload_time,
                    max_parallel_bancas=max_parallel_bancas,
                    stats=stats,
                    quiet=quiet
                ))


def run_simulation(sim_time: float = 168.0, num_berths: int = 3, num_small_boats: int = 10,
                   arrival_rate: float = 0.34, unload_time_mean: float = 1.0,
                   small_boat_capacity: int = 20, load_time: float = 0.3,
                   travel_time: float = 0.5, unload_time: float = 0.4,
                   direct_dock_probability: float = 0.15, channel_capacity: int = 3,
                   max_parallel_bancas: int = 2, seed: int = 123456789,
                   channel_transit_time: float = 0.25,
                   use_tidal_gate: bool = False,
                   u_min_clearance: float = 0.30,
                   dredged_channel: bool = False,
                   staggered_scheduling: bool = False,
                   scheduling_priority: bool = False,
                   paper_tide_mode: bool = False,
                   warmup_time: float = 0.0,
                   quiet: bool = True) -> StatsCollector:
    """
    Executes a single replication of the full Mercedes Fish Port simulation model.
    Supports steady-state warm-up truncation, physical tidal-draft bathymetry gating,
    staggered diurnal arrival scheduling, and perishable priority dispatching.
    """
    env = simpy.Environment()
    crn = CRNStreamManager(base_seed=seed)
    port = MercedesPort(
        env=env,
        num_berths=num_berths,
        num_small_boats=num_small_boats,
        channel_capacity=channel_capacity,
        max_parallel_bancas_per_boat=max_parallel_bancas,
        priority_queue=scheduling_priority
    )
    stats = StatsCollector(
        sim_time=sim_time,
        num_berths=num_berths,
        num_small_boats=num_small_boats,
        channel_capacity=channel_capacity,
        warmup_time=warmup_time
    )
    
    env.process(trajectory_monitor_process(
        env=env, stats=stats, warmup_time=warmup_time, dredged_channel=dredged_channel
    ))
    env.process(boat_arrival_nhpp_generator(
        env=env,
        port=port,
        crn=crn,
        base_arrival_rate=arrival_rate,
        unload_time_mean=unload_time_mean,
        small_boat_capacity=small_boat_capacity,
        load_time=load_time,
        travel_time=travel_time,
        unload_time=unload_time,
        direct_dock_probability=direct_dock_probability,
        max_parallel_bancas=max_parallel_bancas,
        stats=stats,
        channel_transit_time=channel_transit_time,
        use_tidal_gate=use_tidal_gate,
        u_min_clearance=u_min_clearance,
        dredged_channel=dredged_channel,
        staggered_scheduling=staggered_scheduling,
        paper_tide_mode=paper_tide_mode,
        quiet=quiet
    ))
    
    total_until = warmup_time + sim_time
    env.run(until=total_until)
    stats.finalize(total_until)
    return stats
