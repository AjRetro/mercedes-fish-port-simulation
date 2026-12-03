# src/visualize.py
"""
Publication-Quality Visualization Suite for Mercedes Fish Port Simulation.
Produces 300-DPI thesis-ready figures with 95% Confidence Interval error bars,
diurnal arrival-vs-tide profiles, delay attribution, sensitivity tipping curves,
channel utilization, and PRNG spectral lattice plots.
"""

import os
from typing import List, Dict, Any
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

os.makedirs("outputs/figures", exist_ok=True)

# Modern Design Tokens for Charts
CHART_BG = "#111827"        # Dark slate surface
TEXT_MAIN = "#F8FAFC"       # Crisp white
TEXT_MUTED = "#94A3B8"      # Slate 400
SPINE_COLOR = "#334155"     # Slate 700
GRID_COLOR = "#1E293B"      # Slate 800
COLOR_PRIMARY = "#3B82F6"   # Electric Blue
COLOR_DANGER = "#EF4444"    # Coral Red
COLOR_SUCCESS = "#10B981"   # Emerald
COLOR_WARNING = "#F59E0B"   # Amber


def apply_dark_theme(fig, ax):
    """Applies modern dark-mode styling to matplotlib figure and axis."""
    fig.patch.set_facecolor(CHART_BG)
    ax.set_facecolor(CHART_BG)
    ax.tick_params(colors=TEXT_MUTED, labelsize=9)
    for spine in ax.spines.values():
        spine.set_color(SPINE_COLOR)
    ax.grid(True, linestyle="--", alpha=0.5, color=GRID_COLOR)


def plot_scenario_comparison(results: List[Dict[str, Any]], output_file: str = "outputs/figures/scenario_comparison.png"):
    """
    Renders comparative bar charts with 95% Student's t Confidence Interval error bars.
    """
    names = [r["name"] for r in results]
    avg_waits = [r["avg_wait"] for r in results]
    ci_waits = [r.get("ci_wait_half_width", 0.0) for r in results]
    avg_totals = [r["avg_total"] for r in results]
    ci_totals = [r.get("ci_total_half_width", 0.0) for r in results]
    
    short_names = [(n[:18] + "...") if len(n) > 18 else n for n in names]
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6), facecolor=CHART_BG)
    colors = [COLOR_DANGER if i == 0 else COLOR_PRIMARY for i in range(len(names))]
    
    # 1. Anchorage Wait Time
    apply_dark_theme(fig, ax1)
    bars1 = ax1.bar(short_names, avg_waits, yerr=ci_waits, capsize=4, color=colors, edgecolor=SPINE_COLOR, alpha=0.9, linewidth=0.8)
    ax1.set_ylabel("Anchorage Waiting Time (hours)", fontsize=11, fontweight="600", color=TEXT_MAIN)
    ax1.set_title("Anchorage Waiting Time by Scenario\n(95% Student's t Confidence Intervals)", fontsize=12, fontweight="bold", color=TEXT_MAIN)
    ax1.tick_params(axis="x", rotation=25, labelsize=9, colors=TEXT_MUTED)
    for bar, val, err in zip(bars1, avg_waits, ci_waits):
        ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + err + 0.08,
                 f"{val:.2f}h", ha="center", va="bottom", fontsize=9, fontweight="bold", color=TEXT_MAIN)
    
    # 2. Total Turnaround Time
    apply_dark_theme(fig, ax2)
    bars2 = ax2.bar(short_names, avg_totals, yerr=ci_totals, capsize=4, color=colors, edgecolor=SPINE_COLOR, alpha=0.9, linewidth=0.8)
    ax2.set_ylabel("Total Port Turnaround Time (hours)", fontsize=11, fontweight="600", color=TEXT_MAIN)
    ax2.set_title("Total Port Turnaround Time by Scenario\n(Arrival to Departure)", fontsize=12, fontweight="bold", color=TEXT_MAIN)
    ax2.tick_params(axis="x", rotation=25, labelsize=9, colors=TEXT_MUTED)
    for bar, val, err in zip(bars2, avg_totals, ci_totals):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + err + 0.12,
                 f"{val:.2f}h", ha="center", va="bottom", fontsize=9, fontweight="bold", color=TEXT_MAIN)
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches="tight", facecolor=CHART_BG)
    plt.close()
    print(f"Saved: {output_file}")


def plot_wait_distribution(all_waits: List[float], output_file: str = "outputs/figures/wait_distribution.png"):
    """
    Renders histogram and empirical density of vessel waiting times in anchorage.
    """
    if not all_waits:
        return
        
    fig, ax = plt.subplots(figsize=(10, 6), facecolor=CHART_BG)
    apply_dark_theme(fig, ax)
    ax.hist(all_waits, bins=30, color=COLOR_PRIMARY, edgecolor=SPINE_COLOR, alpha=0.85, density=False)
    ax.set_xlabel("Anchorage Waiting Time (hours)", fontsize=11, fontweight="600", color=TEXT_MAIN)
    ax.set_ylabel("Vessel Count (Frequency)", fontsize=11, fontweight="600", color=TEXT_MAIN)
    ax.set_title("Distribution of Anchorage Waiting Times (Baseline Operations)", fontsize=13, fontweight="bold", color=TEXT_MAIN)
    
    mean_wait = sum(all_waits) / len(all_waits)
    ax.axvline(mean_wait, color=COLOR_DANGER, linestyle="--", linewidth=2.0,
               label=f"Sample Mean = {mean_wait:.2f} hours")
    ax.legend(fontsize=10, facecolor=CHART_BG, edgecolor=SPINE_COLOR, labelcolor=TEXT_MAIN)
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches="tight", facecolor=CHART_BG)
    plt.close()
    print(f"Saved: {output_file}")


def plot_channel_density_and_utilization(results: List[Dict[str, Any]], output_file: str = "outputs/figures/channel_traffic_density.png"):
    """
    Visualizes River Channel Traffic Density & Wharf Utilization across scenarios.
    """
    names = [r["name"] for r in results]
    chan_utils = [r.get("channel_utilization", 0.0) * 100 for r in results]
    berth_utils = [r.get("berth_utilization", 0.0) * 100 for r in results]
    banca_utils = [r.get("banca_utilization", 0.0) * 100 for r in results]
    
    x = range(len(names))
    width = 0.25
    
    fig, ax = plt.subplots(figsize=(13, 6), facecolor=CHART_BG)
    apply_dark_theme(fig, ax)
    ax.bar([i - width for i in x], chan_utils, width=width, label="River Channel Traffic Utilization", color=COLOR_WARNING, edgecolor=SPINE_COLOR)
    ax.bar(x, berth_utils, width=width, label="Wharf Berth Utilization", color=COLOR_SUCCESS, edgecolor=SPINE_COLOR)
    ax.bar([i + width for i in x], banca_utils, width=width, label="Shuttle Banca Pool Utilization", color=COLOR_PRIMARY, edgecolor=SPINE_COLOR)
    
    ax.set_xticks(list(x))
    ax.set_xticklabels([(n[:18] + "...") if len(n) > 18 else n for n in names], rotation=25, fontsize=9, color=TEXT_MUTED)
    ax.set_ylabel("Resource Saturation / Utilization (%)", fontsize=11, fontweight="600", color=TEXT_MAIN)
    ax.set_title("Comparative Maritime Asset Utilization & Channel Density", fontsize=13, fontweight="bold", color=TEXT_MAIN)
    ax.set_ylim(0, 105)
    ax.legend(fontsize=10, facecolor=CHART_BG, edgecolor=SPINE_COLOR, labelcolor=TEXT_MAIN)
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches="tight", facecolor=CHART_BG)
    plt.close()
    print(f"Saved: {output_file}")


def plot_prng_lattice(points: List[tuple], output_file: str = "outputs/figures/prng_lattice.png"):
    """
    PRNG Spectral Test: Plots (U_i, U_{i+1}) 2D lattice structure
    demonstrating uniformity and independence of Lehmer LCG (M31 = 2^31 - 1, a = 16807).
    """
    fig, ax = plt.subplots(figsize=(8, 8), facecolor=CHART_BG)
    apply_dark_theme(fig, ax)
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    
    ax.scatter(xs, ys, s=4, color="#38BDF8", alpha=0.6)
    ax.set_xlabel("Uniform Variate U_i", fontsize=11, fontweight="600", color=TEXT_MAIN)
    ax.set_ylabel("Uniform Variate U_{i+1}", fontsize=11, fontweight="600", color=TEXT_MAIN)
    ax.set_title("PRNG Uniformity Verification: 2D Spectral Lattice\nLehmer MCG (a = 16807, m = 2^31 - 1)", fontsize=13, fontweight="bold", color=TEXT_MAIN)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches="tight", facecolor=CHART_BG)
    plt.close()
    print(f"Saved: {output_file}")


def plot_diurnal_tide_and_arrivals(hourly_profile: List[Dict[str, Any]], trajectory: List[Dict[str, Any]],
                                   output_file: str = "outputs/figures/diurnal_tide_arrivals.png"):
    """300-DPI dual-axis figure: Hourly empirical lambda(t), Queue Q(t), and Semi-diurnal Tide H(t)."""
    hours = [h["hour_of_day"] for h in hourly_profile]
    lambdas = [h["empirical_lambda_per_hr"] for h in hourly_profile]

    q_by_h = {h: [] for h in range(24)}
    tide_by_h = {h: [] for h in range(24)}
    for pt in trajectory:
        hb = int(pt["hour_of_day"]) % 24
        q_by_h[hb].append(pt["queue_len"])
        tide_by_h[hb].append(pt["tide_depth_m"])

    avg_q = [sum(q_by_h[h]) / len(q_by_h[h]) if q_by_h[h] else 0.0 for h in range(24)]
    avg_tide = [sum(tide_by_h[h]) / len(tide_by_h[h]) if tide_by_h[h] else 1.35 for h in range(24)]

    fig, ax1 = plt.subplots(figsize=(12, 5.5), facecolor=CHART_BG)
    apply_dark_theme(fig, ax1)
    ax1.bar(hours, lambdas, color="#38BDF8", alpha=0.55, edgecolor=SPINE_COLOR, label="Empirical Arrival Rate λ̂_h (craft/hr)")
    ax1.plot(hours, avg_q, color=COLOR_DANGER, marker="o", linewidth=2.2, label="Mean Anchorage Queue Q(t) (craft)")
    ax1.set_xlabel("Time of Day (Hours, 24h Cycle)", fontsize=11, fontweight="600", color=TEXT_MAIN)
    ax1.set_ylabel("Arrival Rate (craft/hr) & Queue Length", fontsize=11, fontweight="600", color=TEXT_MAIN)
    ax1.set_xticks(range(0, 24, 2))

    ax2 = ax1.twinx()
    ax2.plot(hours, avg_tide, color=COLOR_SUCCESS, linestyle="--", linewidth=2.2, label="Tidal Depth H(t) [m]")
    ax2.set_ylabel("Channel Water Depth (m MLLW)", fontsize=11, fontweight="600", color=COLOR_SUCCESS)
    ax2.tick_params(colors=COLOR_SUCCESS, labelsize=9)
    for spine in ax2.spines.values():
        spine.set_color(SPINE_COLOR)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper right", fontsize=9, facecolor=CHART_BG, edgecolor=SPINE_COLOR, labelcolor=TEXT_MAIN)
    ax1.set_title("24-Hour Diurnal Bulungan Arrival Surge vs. Tidal Bathymetry & Queue Formation", fontsize=13, fontweight="bold", color=TEXT_MAIN)

    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches="tight", facecolor=CHART_BG)
    plt.close()
    print(f"Saved: {output_file}")


def plot_delay_attribution_breakdown(results: List[Dict[str, Any]],
                                     output_file: str = "outputs/figures/delay_attribution_breakdown.png"):
    """300-DPI stacked bar figure decomposing delay into Tidal Gate vs Resource Queue vs Channel Contention."""
    names = [(r["name"][:18] + "...") if len(r["name"]) > 18 else r["name"] for r in results]
    tidal = [r.get("avg_tidal_wait", 0.0) for r in results]
    res_w = [r.get("avg_resource_wait", 0.0) for r in results]
    chan = [r.get("avg_channel_wait", 0.0) for r in results]

    fig, ax = plt.subplots(figsize=(12, 5.5), facecolor=CHART_BG)
    apply_dark_theme(fig, ax)
    x = list(range(len(names)))
    ax.bar(x, tidal, label="Tidal Gate Wait (Draft > Depth)", color=COLOR_WARNING, edgecolor=SPINE_COLOR)
    ax.bar(x, res_w, bottom=tidal, label="Banca / Berth Resource Queue Wait", color=COLOR_DANGER, edgecolor=SPINE_COLOR)
    bottom2 = [t + rw for t, rw in zip(tidal, res_w)]
    ax.bar(x, chan, bottom=bottom2, label="Channel Transit Contention (Incl. Shuttles)", color="#A78BFA", edgecolor=SPINE_COLOR)

    ax.set_xticks(x)
    ax.set_xticklabels(names, rotation=20, fontsize=9, color=TEXT_MUTED)
    ax.set_ylabel("Mean Delay Hours per Vessel (h)", fontsize=11, fontweight="600", color=TEXT_MAIN)
    ax.set_title("Operational Delay Attribution by Physical Cause Across Scenarios", fontsize=13, fontweight="bold", color=TEXT_MAIN)
    ax.legend(fontsize=9, facecolor=CHART_BG, edgecolor=SPINE_COLOR, labelcolor=TEXT_MAIN)

    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches="tight", facecolor=CHART_BG)
    plt.close()
    print(f"Saved: {output_file}")


def plot_sensitivity_tipping_point(sweep_rows: List[Dict[str, Any]],
                                   output_file: str = "outputs/figures/sensitivity_tipping_point.png"):
    """300-DPI sensitivity figure illustrating arrival demand tipping point (Wq, P90, Banca Sat %)."""
    xs = [r["value"] for r in sweep_rows]
    mean_w = [r["avg_wait_h"] for r in sweep_rows]
    p90_w = [r["p90_wait_h"] for r in sweep_rows]
    banca_u = [r["banca_util_pct"] for r in sweep_rows]

    fig, ax1 = plt.subplots(figsize=(11, 5.5), facecolor=CHART_BG)
    apply_dark_theme(fig, ax1)
    ax1.plot(xs, mean_w, color="#38BDF8", marker="o", linewidth=2.4, label="Mean Wait Wq (hrs)")
    ax1.plot(xs, p90_w, color=COLOR_DANGER, marker="s", linestyle=":", linewidth=2.0, label="P90 Tail Wait (hrs)")
    ax1.set_xlabel("Base Vessel Arrival Rate λ₀ (craft/hr)", fontsize=11, fontweight="600", color=TEXT_MAIN)
    ax1.set_ylabel("Anchorage Waiting Time (hours)", fontsize=11, fontweight="600", color=TEXT_MAIN)

    ax2 = ax1.twinx()
    ax2.plot(xs, banca_u, color=COLOR_WARNING, linestyle="--", linewidth=2.0, label="Shuttle Banca Utilization (%)")
    ax2.axhline(80.0, color=COLOR_WARNING, linestyle="-.", linewidth=1.0, alpha=0.6)
    ax2.set_ylabel("Banca Fleet Utilization (%)", fontsize=11, fontweight="600", color=COLOR_WARNING)
    ax2.set_ylim(0, 105)
    ax2.tick_params(colors=COLOR_WARNING, labelsize=9)
    for spine in ax2.spines.values():
        spine.set_color(SPINE_COLOR)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", fontsize=9, facecolor=CHART_BG, edgecolor=SPINE_COLOR, labelcolor=TEXT_MAIN)
    ax1.set_title("Port Congestion Tipping-Point Sensitivity Analysis (Arrival Demand λ₀)", fontsize=13, fontweight="bold", color=TEXT_MAIN)

    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches="tight", facecolor=CHART_BG)
    plt.close()
    print(f"Saved: {output_file}")
