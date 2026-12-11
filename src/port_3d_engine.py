# src/port_3d_engine.py
"""
Interactive 3D Discrete-Event Simulation (DES) Digital Twin Engine
for Mercedes Fish Port (Pandawan Port), Mercedes, Camarines Norte.

High-Detail Living Port, TODA Tricycle & Smooth 60 FPS Edition:
- Authentic Pandawan Fish Market Pavilion (blue roof, maroon/cream two-tone columns,
  exposed timber trusses, hanging red weighing scales, insulated coolers, banyera basins)
- Waterfront Seafood Grilling Station & Kainan (charcoal ihawan, exhaust hood, rising smoke)
- Customer Parking Lot, Delivery Truck Loading Bay, Wheel Stops, Yellow A-Frame Barricade,
  Orange Tire-Base Rope Stanchions, and Port Entry / Exit Guard Gates with Access Road
- Zero changes to DES queueing math, 3-DOF non-holonomic kinematics, half-space collisions,
  tidal depth gating, or fleet behavior
"""


def generate_3d_digital_twin_html(policy_rows=None) -> str:
    """Generates the self-contained, 100% full-screen 3D WebGL Digital Twin HTML page.

    Optionally accepts pre-computed SimPy scenario rows to populate the Policy Matrix modal
    with live discrete-event replication estimates (Mean +/- 95% CI, Turnaround, Berth Util, Weekly Loss).
    """
    if policy_rows:
        row_html_parts = []
        tones = ["var(--hud-amber)", "var(--hud-emerald)", "var(--hud-accent)", "#A78BFA"]
        base_wait = float(policy_rows[0].get("avg_wait", 1.68)) if policy_rows else 1.68
        for idx, r in enumerate(policy_rows):
            tone = tones[idx % len(tones)]
            name_str = str(r.get("name", f"Scenario {idx+1}"))
            w_mean = float(r.get("avg_wait", 0.0))
            w_ci = float(r.get("ci_wait_half_width", 0.0))
            turn = float(r.get("avg_total", 0.0))
            b_util = float(r.get("berth_utilization", 0.0)) * 100.0
            thru = float(r.get("throughput_per_hour", 0.0))
            w_red = ((base_wait - w_mean) / max(base_wait, 1e-4)) * 100.0
            red_str = "Baseline" if idx == 0 else f"{w_red:+.1f}%"
            red_tone = "var(--hud-muted)" if idx == 0 else "var(--hud-emerald)"
            row_html_parts.append(
                f'<tr>'
                f'<td style="font-weight:600; color:{tone if idx > 0 else "var(--hud-text)"};">{name_str}</td>'
                f'<td class="num" style="color:{tone};">{w_mean:.2f} &plusmn; {w_ci:.2f}h</td>'
                f'<td class="num" style="color:{red_tone}; font-weight:600;">{red_str}</td>'
                f'<td class="num">{turn:.2f} hrs</td>'
                f'<td class="num">{b_util:.1f}%</td>'
                f'<td class="num">{thru:.2f}/hr</td>'
                f'</tr>'
            )
        policy_tbody_html = "\n".join(row_html_parts)
    else:
        policy_tbody_html = """
                        <tr>
                            <td style="font-weight:600; color:var(--hud-text);">1. Baseline (13 Berths)</td>
                            <td class="num" style="color:var(--hud-amber);">1.53 &plusmn; 0.09h</td>
                            <td class="num" style="color:var(--hud-muted);">Baseline</td>
                            <td class="num">3.80 hrs</td>
                            <td class="num">80.4%</td>
                            <td class="num">5.82/hr</td>
                        </tr>
                        <tr>
                            <td style="font-weight:600; color:var(--hud-emerald);">2. Staggered Scheduling (Recommended)</td>
                            <td class="num" style="color:var(--hud-emerald);">0.78 &plusmn; 0.05h</td>
                            <td class="num" style="color:var(--hud-emerald); font-weight:600;">+49.1%</td>
                            <td class="num">2.65 hrs</td>
                            <td class="num">73.5%</td>
                            <td class="num">5.84/hr</td>
                        </tr>
                        <tr>
                            <td style="font-weight:600; color:var(--hud-accent);">3. Wharf Expansion (16 Berths)</td>
                            <td class="num" style="color:var(--hud-accent);">0.80 &plusmn; 0.04h</td>
                            <td class="num" style="color:var(--hud-emerald); font-weight:600;">+48.1%</td>
                            <td class="num">2.89 hrs</td>
                            <td class="num">65.7%</td>
                            <td class="num">5.83/hr</td>
                        </tr>
                        <tr>
                            <td style="font-weight:600; color:#A78BFA;">4. Combined (Staggered + 16 Berths)</td>
                            <td class="num" style="color:#A78BFA;">0.53 &plusmn; 0.02h</td>
                            <td class="num" style="color:var(--hud-emerald); font-weight:600;">+65.5%</td>
                            <td class="num">2.34 hrs</td>
                            <td class="num">60.0%</td>
                            <td class="num">5.84/hr</td>
                        </tr>"""

    html_doc = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>Mercedes Fish Port — 3D DES Digital Twin</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600;700&display=swap" rel="stylesheet">
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>

<style>
    :root {
        --hud-bg: rgba(9, 15, 28, 0.80);
        --hud-bg-solid: #0B1220;
        --hud-surface: rgba(255, 255, 255, 0.05);
        --hud-surface-hover: rgba(56, 189, 248, 0.14);
        --hud-border: rgba(255, 255, 255, 0.11);
        --hud-divider: rgba(255, 255, 255, 0.10);
        --hud-text: #F8FAFC;
        --hud-text-soft: #CBD5E1;
        --hud-muted: #94A3B8;
        --hud-accent: #38BDF8;
        --hud-accent-strong: #0284C7;
        --hud-emerald: #34D399;
        --hud-amber: #FBBF24;
        --hud-rose: #F87171;
        --hud-shadow: 0 10px 30px rgba(0, 0, 0, 0.45);
        --overlay-bg: rgba(4, 9, 19, 0.72);
    }

    body.light-hud {
        --hud-bg: rgba(248, 250, 252, 0.86);
        --hud-bg-solid: #F8FAFC;
        --hud-surface: rgba(15, 23, 42, 0.05);
        --hud-surface-hover: rgba(2, 132, 199, 0.12);
        --hud-border: rgba(15, 23, 42, 0.13);
        --hud-divider: rgba(15, 23, 42, 0.12);
        --hud-text: #0F172A;
        --hud-text-soft: #334155;
        --hud-muted: #64748B;
        --hud-accent: #0284C7;
        --hud-accent-strong: #0369A1;
        --hud-emerald: #059669;
        --hud-amber: #D97706;
        --hud-rose: #DC2626;
        --hud-shadow: 0 10px 28px rgba(15, 23, 42, 0.16);
        --overlay-bg: rgba(15, 23, 42, 0.48);
    }

    * {
        box-sizing: border-box;
        margin: 0;
        padding: 0;
        user-select: none;
        -webkit-user-select: none;
    }

    html, body {
        width: 100vw;
        height: 100vh;
        overflow: hidden;
        background: #060C18;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: var(--hud-text);
    }

    #webgl-canvas {
        position: absolute;
        inset: 0;
        width: 100vw;
        height: 100vh;
        z-index: 1;
        display: block;
    }

    .hud-glass {
        background: var(--hud-bg);
        backdrop-filter: blur(18px) saturate(160%);
        -webkit-backdrop-filter: blur(18px) saturate(160%);
        border: 1px solid var(--hud-border);
        box-shadow: var(--hud-shadow);
    }

    /* ============================================================
       TOP UNIFIED COMMAND BAR
       ============================================================ */
    #hud-top-bar {
        position: absolute;
        top: 12px;
        left: 14px;
        right: 14px;
        height: 46px;
        z-index: 20;
        border-radius: 10px;
        padding: 0 12px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        transition: opacity 0.2s ease, transform 0.2s ease;
    }

    .bar-section {
        display: flex;
        align-items: center;
        gap: 10px;
        min-width: 0;
    }

    .brand-mark {
        display: flex;
        align-items: center;
        gap: 8px;
        white-space: nowrap;
    }
    .brand-mark svg {
        width: 16px;
        height: 16px;
        color: var(--hud-accent);
        flex-shrink: 0;
    }
    .brand-name {
        font-size: 0.84rem;
        font-weight: 700;
        letter-spacing: -0.015em;
        color: var(--hud-text);
    }
    .brand-scenario {
        font-size: 0.72rem;
        font-weight: 500;
        color: var(--hud-muted);
        padding-left: 8px;
        border-left: 1px solid var(--hud-divider);
        white-space: nowrap;
    }

    .v-divider {
        width: 1px;
        height: 20px;
        background: var(--hud-divider);
        flex-shrink: 0;
    }

    .env-strip {
        display: flex;
        align-items: center;
        gap: 12px;
        white-space: nowrap;
    }
    .clock-trigger {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: transparent;
        border: none;
        cursor: pointer;
        padding: 4px 6px;
        border-radius: 6px;
        transition: background 0.15s ease;
    }
    .clock-trigger:hover { background: var(--hud-surface); }
    .hud-clock {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.92rem;
        font-weight: 700;
        color: var(--hud-accent);
        font-variant-numeric: tabular-nums;
    }
    .tide-readout {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        font-weight: 600;
        color: var(--hud-emerald);
    }
    .tide-readout.low { color: var(--hud-rose); }
    .status-dot {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: currentColor;
        flex-shrink: 0;
    }
    .surge-readout {
        display: none;
        align-items: center;
        gap: 5px;
        font-size: 0.69rem;
        font-weight: 700;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        color: var(--hud-amber);
    }
    .surge-readout .status-dot { animation: pulse-dot 1.2s infinite alternate; }
    @keyframes pulse-dot {
        0% { opacity: 0.35; transform: scale(0.85); }
        100% { opacity: 1.0; transform: scale(1.15); }
    }

    .segmented {
        display: inline-flex;
        align-items: center;
        background: var(--hud-surface);
        border: 1px solid var(--hud-border);
        border-radius: 7px;
        padding: 2px;
        gap: 2px;
    }
    .seg-btn {
        background: transparent;
        border: none;
        color: var(--hud-muted);
        font-size: 0.72rem;
        font-weight: 600;
        padding: 4px 8px;
        border-radius: 5px;
        cursor: pointer;
        transition: all 0.14s ease;
        white-space: nowrap;
    }
    .seg-btn:hover { color: var(--hud-text); }
    .seg-btn.active {
        background: var(--hud-accent-strong);
        color: #FFFFFF;
    }

    .hud-btn {
        background: var(--hud-surface);
        border: 1px solid var(--hud-border);
        color: var(--hud-text-soft);
        height: 30px;
        padding: 0 10px;
        border-radius: 7px;
        font-size: 0.74rem;
        font-weight: 600;
        cursor: pointer;
        display: inline-flex;
        align-items: center;
        gap: 5px;
        transition: all 0.14s ease;
        white-space: nowrap;
    }
    .hud-btn:hover {
        background: var(--hud-surface-hover);
        border-color: var(--hud-accent);
        color: var(--hud-text);
    }
    .hud-btn.primary {
        background: var(--hud-accent-strong);
        border-color: var(--hud-accent);
        color: #FFFFFF;
    }
    .hud-btn.primary:hover { filter: brightness(1.08); }
    .hud-btn.icon-only { width: 30px; padding: 0; justify-content: center; }
    .hud-btn svg { width: 14px; height: 14px; flex-shrink: 0; }

    /* ============================================================
       BOTTOM UNIFIED TELEMETRY DOCK + CAMERA PRESET BAR
       ============================================================ */
    #hud-bottom-dock {
        position: absolute;
        bottom: 14px;
        left: 14px;
        z-index: 20;
        border-radius: 10px;
        padding: 8px 16px;
        display: flex;
        align-items: center;
        gap: 18px;
        transition: opacity 0.2s ease, transform 0.2s ease;
    }

    .dock-metric { display: flex; flex-direction: column; gap: 2px; min-width: 108px; }
    .dock-label {
        font-size: 0.62rem; font-weight: 600; text-transform: uppercase;
        letter-spacing: 0.06em; color: var(--hud-muted);
    }
    .dock-main { display: flex; align-items: baseline; gap: 5px; }
    .dock-val {
        font-family: 'JetBrains Mono', monospace; font-size: 1.02rem; font-weight: 700;
        color: var(--hud-text); font-variant-numeric: tabular-nums;
    }
    .dock-unit { font-size: 0.68rem; color: var(--hud-muted); }
    .dock-sub { font-size: 0.67rem; color: var(--hud-muted); white-space: nowrap; }
    .dock-divider { width: 1px; height: 34px; background: var(--hud-divider); flex-shrink: 0; }

    #hud-cam-bar {
        position: absolute;
        bottom: 14px;
        right: 14px;
        z-index: 20;
        border-radius: 10px;
        padding: 6px 8px;
        display: flex;
        align-items: center;
        gap: 6px;
        transition: opacity 0.2s ease, transform 0.2s ease;
    }
    .cam-label {
        font-size: 0.64rem; font-weight: 600; text-transform: uppercase;
        letter-spacing: 0.06em; color: var(--hud-muted); padding: 0 4px;
    }

    #controls-popover {
        position: absolute;
        bottom: 48px;
        right: 0;
        width: 230px;
        padding: 10px 12px;
        border-radius: 9px;
        display: none;
        flex-direction: column;
        gap: 5px;
        font-size: 0.72rem;
        color: var(--hud-text-soft);
    }
    #controls-popover.open { display: flex; }
    .pop-row { display: flex; justify-content: space-between; gap: 8px; }
    .pop-key { font-family: 'JetBrains Mono', monospace; font-size: 0.68rem; color: var(--hud-accent); }

    @media (max-width: 1220px) {
        .brand-scenario, .cam-label { display: none; }
        #hud-bottom-dock { gap: 12px; padding: 7px 12px; }
        .dock-metric { min-width: 90px; }
    }
    @media (max-width: 980px) {
        .tide-detail { display: none; }
        #hud-cam-bar { bottom: 72px; }
    }

    /* ============================================================
       VESSEL HOVER TOOLTIP
       ============================================================ */
    #vessel-tooltip {
        position: absolute;
        display: none;
        pointer-events: none;
        z-index: 50;
        padding: 11px 14px;
        width: 272px;
        border-radius: 10px;
        transform: translate(16px, 16px);
    }
    .tt-header {
        display: flex; align-items: center; justify-content: space-between;
        margin-bottom: 7px; padding-bottom: 6px; border-bottom: 1px solid var(--hud-divider); gap: 8px;
    }
    .tt-name { font-size: 0.84rem; font-weight: 700; color: var(--hud-text); }
    .tt-status { font-size: 0.64rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; }
    .tt-row { display: flex; justify-content: space-between; font-size: 0.72rem; margin-bottom: 4px; color: var(--hud-text-soft); }
    .tt-label { color: var(--hud-muted); }
    .tt-val { font-family: 'JetBrains Mono', monospace; font-weight: 600; }
    .cargo-bar-bg { width: 100%; height: 5px; background: var(--hud-surface); border-radius: 3px; overflow: hidden; margin: 6px 0; }
    .cargo-bar-fill { height: 100%; background: linear-gradient(90deg, var(--hud-accent), var(--hud-emerald)); width: 0%; transition: width 0.25s ease; }

    /* ============================================================
       MODALS (SETTINGS & ANALYTICS)
       ============================================================ */
    .modal-overlay {
        position: absolute; inset: 0; background: var(--overlay-bg);
        backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px);
        z-index: 100; display: none; align-items: center; justify-content: center; padding: 20px;
    }
    .modal-window {
        width: 100%; max-width: 680px; max-height: 86vh; overflow-y: auto;
        padding: 22px 24px; border-radius: 12px; display: flex; flex-direction: column; gap: 16px;
    }
    .modal-header {
        display: flex; align-items: center; justify-content: space-between;
        padding-bottom: 12px; border-bottom: 1px solid var(--hud-divider);
    }
    .modal-title { font-size: 1.02rem; font-weight: 700; color: var(--hud-text); letter-spacing: -0.01em; }
    .modal-close {
        background: transparent; border: none; color: var(--hud-muted);
        font-size: 1.35rem; cursor: pointer; padding: 2px 6px; line-height: 1; border-radius: 6px;
    }
    .modal-close:hover { color: var(--hud-text); background: var(--hud-surface); }

    .modal-tabs { display: flex; gap: 4px; border-bottom: 1px solid var(--hud-divider); padding-bottom: 8px; }
    .modal-tab-btn {
        background: transparent; border: none; color: var(--hud-muted);
        font-size: 0.78rem; font-weight: 600; padding: 6px 12px; border-radius: 6px; cursor: pointer; transition: all 0.14s ease;
    }
    .modal-tab-btn:hover { color: var(--hud-text); }
    .modal-tab-btn.active { background: var(--hud-surface-hover); color: var(--hud-accent); }
    .tab-content { display: none; }
    .tab-content.active { display: block; }

    .param-row {
        display: flex; align-items: center; justify-content: space-between;
        padding: 11px 0; border-bottom: 1px solid var(--hud-divider); gap: 14px;
    }
    .param-row:last-child { border-bottom: none; }
    .param-info { max-width: 60%; }
    .param-title { font-size: 0.82rem; font-weight: 600; color: var(--hud-text); }
    .param-desc { font-size: 0.71rem; color: var(--hud-muted); margin-top: 2px; line-height: 1.35; }
    .param-ctrl { display: flex; align-items: center; gap: 10px; }
    .param-ctrl input[type="range"] { accent-color: var(--hud-accent); cursor: pointer; }
    .param-val {
        font-family: 'JetBrains Mono', monospace; font-size: 0.8rem; font-weight: 700;
        color: var(--hud-accent); min-width: 66px; text-align: right;
    }

    .preset-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
    .preset-card {
        padding: 13px; border-radius: 9px; background: var(--hud-surface);
        border: 1px solid var(--hud-border); cursor: pointer; transition: all 0.15s ease;
    }
    .preset-card:hover { border-color: var(--hud-accent); background: var(--hud-surface-hover); }
    .preset-card.active { border-color: var(--hud-accent); box-shadow: inset 0 0 0 1px var(--hud-accent); }
    .preset-tag {
        font-size: 0.62rem; font-weight: 700; text-transform: uppercase;
        letter-spacing: 0.05em; color: var(--hud-accent); display: block; margin-bottom: 4px;
    }
    .preset-name { font-size: 0.82rem; font-weight: 700; color: var(--hud-text); margin-bottom: 4px; }
    .preset-desc { font-size: 0.7rem; color: var(--hud-muted); line-height: 1.38; }

    .live-summary-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-bottom: 14px; }
    .live-box { padding: 10px 12px; border-radius: 8px; background: var(--hud-surface); border: 1px solid var(--hud-border); }
    .live-box-label { font-size: 0.62rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em; color: var(--hud-muted); }
    .live-box-val { font-family: 'JetBrains Mono', monospace; font-size: 1.05rem; font-weight: 700; color: var(--hud-text); margin-top: 3px; }

    .table-container { width: 100%; overflow-x: auto; }
    table { width: 100%; border-collapse: collapse; font-size: 0.74rem; }
    th { text-align: left; padding: 9px 10px; color: var(--hud-muted); font-weight: 600; border-bottom: 1px solid var(--hud-divider); white-space: nowrap; }
    td { padding: 9px 10px; border-bottom: 1px solid var(--hud-divider); color: var(--hud-text-soft); }
    td.num, th.num { text-align: right; font-family: 'JetBrains Mono', monospace; }

    .modal-footer {
        display: flex; align-items: center; justify-content: space-between;
        gap: 10px; padding-top: 10px; border-top: 1px solid var(--hud-divider); flex-wrap: wrap;
    }

    body.hud-hidden #hud-top-bar,
    body.hud-hidden #hud-bottom-dock,
    body.hud-hidden #hud-cam-bar,
    body.hud-hidden #vessel-tooltip {
        opacity: 0;
        pointer-events: none;
        transform: translateY(-6px);
    }
    #hud-restore-btn { display: none; position: absolute; top: 14px; right: 14px; z-index: 999; }
    body.hud-hidden #hud-restore-btn { display: inline-flex !important; }
</style>
</head>
<body>

<canvas id="webgl-canvas"></canvas>

<button id="hud-restore-btn" class="hud-btn primary">Restore HUD (Esc)</button>

<!-- Unified Single-Row Top Command Bar -->
<header id="hud-top-bar" class="hud-glass">
    <div class="bar-section">
        <div class="brand-mark">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">
                <circle cx="12" cy="5" r="3"/>
                <line x1="12" y1="22" x2="12" y2="8"/>
                <path d="M5 12H2a10 10 0 0 0 20 0h-3"/>
            </svg>
            <span class="brand-name">Mercedes Fish Port</span>
            <span id="badge-scenario" class="brand-scenario">Baseline · 13 Berths</span>
        </div>
    </div>

    <div class="bar-section env-strip">
        <button id="clock-cycle-btn" class="clock-trigger" title="Click to cycle Dawn, Noon, Sunset, and Night">
            <span id="hud-clock" class="hud-clock">05:36 AM</span>
        </button>
        <span class="v-divider"></span>
        <span id="tide-indicator" class="tide-readout">
            <span class="status-dot"></span>
            <span id="tide-text">High Tide +2.08m</span>
            <span id="tide-detail" class="tide-detail">· Open</span>
        </span>
        <span id="surge-indicator" class="surge-readout">
            <span class="status-dot"></span>
            <span>Bulungan Surge</span>
        </span>
    </div>

    <div class="bar-section">
        <button id="btn-play" class="hud-btn primary">Pause</button>
        <div class="segmented" role="group" aria-label="Simulation Speed">
            <button class="seg-btn speed-btn active" data-speed="1">1x</button>
            <button class="seg-btn speed-btn" data-speed="2">2x</button>
            <button class="seg-btn speed-btn" data-speed="5">5x</button>
        </div>
        <button id="btn-reset" class="hud-btn icon-only" title="Reset Simulation">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <polyline points="1 4 1 10 7 10"/><path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10"/>
            </svg>
        </button>
        <span class="v-divider"></span>
        <button id="btn-theme-toggle" class="hud-btn icon-only" title="Switch HUD Light / Dark Surface">
            <svg id="theme-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/>
                <line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/>
                <line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/>
                <line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/>
            </svg>
        </button>
        <button id="btn-open-settings" class="hud-btn">Settings</button>
        <button id="btn-open-analytics" class="hud-btn">Analytics</button>
        <button id="btn-hide-hud" class="hud-btn icon-only" title="Hide HUD for Clean Screenshot (Esc to Restore)">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/>
            </svg>
        </button>
    </div>
</header>

<!-- Bottom-Left Single-Row Telemetry Dock -->
<section id="hud-bottom-dock" class="hud-glass">
    <div class="dock-metric">
        <span class="dock-label">Anchorage Queue</span>
        <div class="dock-main">
            <span id="kpi-queue-count" class="dock-val">0</span>
            <span class="dock-unit">craft</span>
        </div>
        <span class="dock-sub">Wait <span id="kpi-wait-time">0.00</span> hrs</span>
    </div>

    <span class="dock-divider"></span>

    <div class="dock-metric">
        <span class="dock-label">Wharf Berths</span>
        <div class="dock-main">
            <span id="kpi-berth-occ" class="dock-val">0</span>
            <span class="dock-unit">/ <span id="kpi-berth-total">13</span></span>
        </div>
        <span class="dock-sub"><span id="kpi-berth-util">0.0</span>% occupied</span>
    </div>

    <span class="dock-divider"></span>

    <div class="dock-metric">
        <span class="dock-label">Fleet Telemetry</span>
        <div class="dock-main">
            <span id="kpi-at-sea-count" class="dock-val">0</span>
            <span class="dock-unit">at sea</span>
        </div>
        <span class="dock-sub"><span id="kpi-bancas-active" style="color:var(--hud-amber); font-weight:600;">0</span> lightering · <span id="kpi-bancas-moored">8</span> standby</span>
    </div>

    <span class="dock-divider"></span>

    <div class="dock-metric">
        <span class="dock-label">Landed Progress</span>
        <div class="dock-main">
            <span id="kpi-boats-landed" class="dock-val" style="color:var(--hud-emerald);">0</span>
            <span class="dock-unit">boats</span>
        </div>
        <span class="dock-sub"><span id="kpi-crates-count">0</span> banyeras · <span id="kpi-throughput-rate">0.00</span>/hr</span>
    </div>
</section>

<!-- Bottom-Right Camera Presets & Help Popover -->
<nav id="hud-cam-bar" class="hud-glass">
    <span class="cam-label">View</span>
    <div class="segmented" role="group" aria-label="Camera Presets">
        <button class="seg-btn cam-btn active" data-cam="overview">Overview</button>
        <button class="seg-btn cam-btn" data-cam="wharf">Wharf</button>
        <button class="seg-btn cam-btn" data-cam="market">Market</button>
        <button class="seg-btn cam-btn" data-cam="anchorage">Bay</button>
        <button class="seg-btn cam-btn" data-cam="lighthouse">Beacon</button>
    </div>
    <button id="btn-help-controls" class="hud-btn icon-only" title="Navigation Controls">?</button>

    <div id="controls-popover" class="hud-glass">
        <div class="pop-row"><span>Orbit Camera</span><span class="pop-key">Left-Drag</span></div>
        <div class="pop-row"><span>Pan Harbor</span><span class="pop-key">Right-Drag</span></div>
        <div class="pop-row"><span>Zoom In / Out</span><span class="pop-key">Scroll</span></div>
        <div class="pop-row"><span>Cycle Sky Mood</span><span class="pop-key">Click Clock</span></div>
        <div class="pop-row"><span>Restore HUD</span><span class="pop-key">Esc Key</span></div>
    </div>
</nav>

<!-- Vessel Hover Tooltip -->
<div id="vessel-tooltip" class="hud-glass">
    <div class="tt-header">
        <span id="tt-vessel-name" class="tt-name">MV-MercedesQueen</span>
        <span id="tt-vessel-badge" class="tt-status" style="color:var(--hud-accent);">Direct Docked</span>
    </div>
    <div class="tt-row">
        <span class="tt-label">Class</span>
        <span id="tt-vessel-type" class="tt-val">Purse Seiner</span>
    </div>
    <div class="tt-row">
        <span class="tt-label">Tonnage / Draft</span>
        <span class="tt-val"><span id="tt-vessel-gt">24.5 GT</span> · <span id="tt-vessel-draft">2.1m</span></span>
    </div>
    <div class="tt-row">
        <span class="tt-label">Catch Remaining</span>
        <span id="tt-vessel-cargo" class="tt-val">180 / 180 banyeras</span>
    </div>
    <div class="cargo-bar-bg">
        <div id="tt-vessel-bar" class="cargo-bar-fill"></div>
    </div>
    <div class="tt-row">
        <span class="tt-label">Status</span>
        <span id="tt-vessel-state" class="tt-val" style="color:var(--hud-accent);">Unloading at Berth B4</span>
    </div>
    <div class="tt-row" style="margin-bottom:0;">
        <span class="tt-label">Cycle</span>
        <span id="tt-vessel-timer" class="tt-val" style="color:var(--hud-emerald);">24s remaining</span>
    </div>
</div>

<!-- Modal 1: Simulation Settings -->
<div id="modal-settings" class="modal-overlay">
    <div class="hud-glass modal-window">
        <div class="modal-header">
            <div class="modal-title">Simulation Configuration</div>
            <button class="modal-close" data-target="modal-settings">&times;</button>
        </div>

        <div class="modal-tabs">
            <button class="modal-tab-btn active" data-tab="tab-ops">Fleet &amp; Infrastructure</button>
            <button class="modal-tab-btn" data-tab="tab-presets">Policy Scenarios</button>
            <button class="modal-tab-btn" data-tab="tab-scene">Atmosphere &amp; UI</button>
        </div>

        <div class="modal-body">
            <div id="tab-ops" class="tab-content active">
                <div class="param-row">
                    <div class="param-info">
                        <div class="param-title">Medium Commercial Vessels</div>
                        <div class="param-desc">Total fleet cycling between San Miguel Bay fishing grounds and wharf unloading.</div>
                    </div>
                    <div class="param-ctrl">
                        <input type="range" id="sl-medium-fleet" min="5" max="30" step="1" value="12">
                        <span id="val-medium-fleet" class="param-val">12 craft</span>
                    </div>
                </div>

                <div class="param-row">
                    <div class="param-info">
                        <div class="param-title">Shuttle Bancas (Lightering Fleet)</div>
                        <div class="param-desc">Double-outrigger bancas servicing anchored vessels and shallow approaches.</div>
                    </div>
                    <div class="param-ctrl">
                        <input type="range" id="sl-bancas-fleet" min="2" max="25" step="1" value="8">
                        <span id="val-bancas-fleet" class="param-val">8 craft</span>
                    </div>
                </div>

                <div class="param-row">
                    <div class="param-info">
                        <div class="param-title">Wharf Apron Berths</div>
                        <div class="param-desc">Medium commercial berthing slips auto-spaced along the concrete waterfront.</div>
                    </div>
                    <div class="param-ctrl">
                        <input type="range" id="sl-berths" min="6" max="18" step="1" value="13">
                        <span id="val-berths" class="param-val">13 berths</span>
                    </div>
                </div>

                <div class="param-row">
                    <div class="param-info">
                        <div class="param-title">Unloading Cycle Pace</div>
                        <div class="param-desc">Time scale for banyera discharge durations across light, medium, and heavy hauls.</div>
                    </div>
                    <div class="param-ctrl">
                        <input type="range" id="sl-unload-scale" min="1.0" max="5.0" step="0.5" value="3.0">
                        <span id="val-unload-scale" class="param-val">15–35s</span>
                    </div>
                </div>

                <div class="param-row">
                    <div class="param-info">
                        <div class="param-title">Semi-Diurnal Shallow Bathymetry Gate</div>
                        <div class="param-desc">Restrict vessels with draft &gt;1.8m from entering the channel during low tide.</div>
                    </div>
                    <div class="param-ctrl">
                        <input type="checkbox" id="chk-tide" checked style="accent-color:var(--hud-accent); width:17px; height:17px; cursor:pointer;">
                        <span style="font-size:0.78rem; color:var(--hud-emerald); font-weight:600;">Active</span>
                    </div>
                </div>
            </div>

            <div id="tab-presets" class="tab-content">
                <div class="preset-grid">
                    <div class="preset-card active" data-preset="baseline">
                        <span class="preset-tag">Status Quo</span>
                        <div class="preset-name">1. Baseline Port Operations</div>
                        <div class="preset-desc">13 wharf berths, 12 commercial vessels, 8 shuttle bancas, and &gt;1.8m low-tide draft lock.</div>
                    </div>

                    <div class="preset-card" data-preset="staggered">
                        <span class="preset-tag" style="color:var(--hud-emerald);">Recommended First</span>
                        <div class="preset-name">2. Staggered Vessel Scheduling</div>
                        <div class="preset-desc">Immediate operational strategy: tide-aligned arrival windows &amp; berth coordination on 13 berths.</div>
                    </div>

                    <div class="preset-card" data-preset="expansion">
                        <span class="preset-tag" style="color:var(--hud-accent);">Capacity Option</span>
                        <div class="preset-name">3. Wharf Expansion (16 Berths)</div>
                        <div class="preset-desc">Expands physical berthing capacity from 13 to 16 berths to relieve peak slot competition.</div>
                    </div>

                    <div class="preset-card" data-preset="combined">
                        <span class="preset-tag" style="color:#A78BFA;">Integrated Option</span>
                        <div class="preset-name">4. Combined (Staggered + 16 Berths)</div>
                        <div class="preset-desc">Pairs coordinated staggered arrival scheduling with expanded 16-berth wharf capacity.</div>
                    </div>
                </div>
            </div>

            <div id="tab-scene" class="tab-content">
                <div class="param-row">
                    <div class="param-info">
                        <div class="param-title">Time of Day &amp; Sky Lighting</div>
                        <div class="param-desc">Jump immediately to inspect sunrise, tropical day, dusk, or night beacon illumination.</div>
                    </div>
                    <div class="segmented">
                        <button class="seg-btn time-chip" data-hour="5.6">Dawn</button>
                        <button class="seg-btn time-chip" data-hour="11.5">Noon</button>
                        <button class="seg-btn time-chip" data-hour="17.8">Sunset</button>
                        <button class="seg-btn time-chip" data-hour="22.5">Night</button>
                    </div>
                </div>

                <div class="param-row">
                    <div class="param-info">
                        <div class="param-title">Ocean Wave Intensity</div>
                        <div class="param-desc">Controls San Miguel Bay swell amplitude and real-time hull buoyancy pitch/roll.</div>
                    </div>
                    <div class="param-ctrl">
                        <input type="range" id="sl-wave-scale" min="0.3" max="2.0" step="0.1" value="1.0">
                        <span id="val-wave-scale" class="param-val">1.0x</span>
                    </div>
                </div>

                <div class="param-row">
                    <div class="param-info">
                        <div class="param-title">HUD Interface Surface</div>
                        <div class="param-desc">Calibrated dark maritime glass or crisp daylight frosted surface.</div>
                    </div>
                    <div class="segmented">
                        <button class="seg-btn theme-chip active" data-theme="dark">Dark</button>
                        <button class="seg-btn theme-chip" data-theme="light">Light</button>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>

<!-- Modal 2: Live Analytics & Policy Matrix -->
<div id="modal-analytics" class="modal-overlay">
    <div class="hud-glass modal-window" style="max-width: 760px;">
        <div class="modal-header">
            <div class="modal-title">Live Telemetry &amp; Policy Scenario Matrix</div>
            <button class="modal-close" data-target="modal-analytics">&times;</button>
        </div>

        <div class="modal-body">
            <div class="live-summary-grid">
                <div class="live-box">
                    <div class="live-box-label">Live Queue Wait</div>
                    <div id="live-wait" class="live-box-val">0.00 hrs</div>
                </div>
                <div class="live-box">
                    <div class="live-box-label">Avg Berth Util (&rho;)</div>
                    <div id="live-util" class="live-box-val">0.0%</div>
                </div>
                <div class="live-box">
                    <div class="live-box-label">Boats Landed</div>
                    <div id="live-boats-landed" class="live-box-val" style="color:var(--hud-emerald);">0 craft</div>
                </div>
                <div class="live-box">
                    <div class="live-box-label">Banyeras Unloaded</div>
                    <div id="live-crates" class="live-box-val">0</div>
                </div>
            </div>

            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>Scenario Architecture (SimPy DES Benchmark)</th>
                            <th class="num">Mean Wait (Wq &plusmn; 95% CI)</th>
                            <th class="num">Wait Reduction</th>
                            <th class="num">Turnaround</th>
                            <th class="num">Berth Util (&rho;b)</th>
                            <th class="num">Throughput (X)</th>
                        </tr>
                    </thead>
                    <tbody>
                        __POLICY_MATRIX_ROWS__
                    </tbody>
                </table>
            </div>
        </div>

        <div class="modal-footer">
            <button id="btn-screenshot-mode" class="hud-btn">Clean Screenshot Mode</button>
            <button id="btn-open-full-report" class="hud-btn primary">Open Full SimPy Research Report &rarr;</button>
        </div>
    </div>
</div>

<script>
(function() {
    'use strict';

    // -------------------------------------------------------------
    // 1. THREE.JS RENDERER, SCENE, CAMERA & SMOOTH PRESET TRANSITIONS
    // -------------------------------------------------------------
    const canvas = document.getElementById('webgl-canvas');
    const renderer = new THREE.WebGLRenderer({ canvas: canvas, antialias: true, powerPreference: 'high-performance' });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.12;
    renderer.outputEncoding = THREE.sRGBEncoding;

    const scene = new THREE.Scene();
    const fogColor = new THREE.Color(0x132540);
    scene.fog = new THREE.FogExp2(fogColor.getHex(), 0.00135);

    const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 1, 2800);
    camera.position.set(-120, 96, 198);

    const controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.055;
    controls.maxPolarAngle = Math.PI / 2 - 0.04;
    controls.minDistance = 20;
    controls.maxDistance = 820;
    controls.target.set(8, 6, -4);

    const CAMERA_PRESETS = {
        overview:   { pos: new THREE.Vector3(-120, 96, 198), target: new THREE.Vector3(8, 6, -4) },
        wharf:      { pos: new THREE.Vector3(14, 24, 58),    target: new THREE.Vector3(-42, 7, -8) },
        market:     { pos: new THREE.Vector3(-104, 20, 72),  target: new THREE.Vector3(-62, 8, 10) },
        anchorage:  { pos: new THREE.Vector3(225, 68, 128),  target: new THREE.Vector3(115, 2, 0) },
        lighthouse: { pos: new THREE.Vector3(145, 42, -52),  target: new THREE.Vector3(78, 22, -124) }
    };

    let camAnim = null;
    controls.addEventListener('start', () => { camAnim = null; });

    function flyToPreset(key) {
        const p = CAMERA_PRESETS[key];
        if (!p) return;
        camAnim = {
            startPos: camera.position.clone(),
            endPos: p.pos.clone(),
            startTarget: controls.target.clone(),
            endTarget: p.target.clone(),
            t: 0
        };
    }

    // -------------------------------------------------------------
    // 2. PROCEDURAL TEXTURES (FOAM, HALOS, SMOKE & PORT SIGNBOARDS)
    // -------------------------------------------------------------
    function createRadialGlowTexture(innerRGBA, midRGBA, outerRGBA) {
        const c = document.createElement('canvas');
        c.width = 128; c.height = 128;
        const ctx = c.getContext('2d');
        const g = ctx.createRadialGradient(64, 64, 2, 64, 64, 64);
        g.addColorStop(0.0, innerRGBA);
        g.addColorStop(0.4, midRGBA);
        g.addColorStop(1.0, outerRGBA);
        ctx.fillStyle = g;
        ctx.fillRect(0, 0, 128, 128);
        const tex = new THREE.CanvasTexture(c);
        tex.needsUpdate = true;
        return tex;
    }

    function createSignTexture(title, subtitle, bgHex, borderHex, textHex) {
        const c = document.createElement('canvas');
        c.width = 512; c.height = 128;
        const ctx = c.getContext('2d');
        ctx.fillStyle = bgHex;
        ctx.fillRect(0, 0, 512, 128);
        ctx.strokeStyle = borderHex;
        ctx.lineWidth = 8;
        ctx.strokeRect(6, 6, 500, 116);
        ctx.fillStyle = textHex;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.font = 'bold 42px Inter, Arial, sans-serif';
        ctx.fillText(title, 256, subtitle ? 48 : 66);
        if (subtitle) {
            ctx.font = '600 22px Inter, Arial, sans-serif';
            ctx.globalAlpha = 0.88;
            ctx.fillText(subtitle, 256, 92);
        }
        const tex = new THREE.CanvasTexture(c);
        tex.needsUpdate = true;
        return tex;
    }

    const foamRingTex = (function() {
        const c = document.createElement('canvas');
        c.width = 128; c.height = 128;
        const ctx = c.getContext('2d');
        const g = ctx.createRadialGradient(64, 64, 14, 64, 64, 62);
        g.addColorStop(0.0, 'rgba(224,242,254,0.0)');
        g.addColorStop(0.35, 'rgba(224,242,254,0.35)');
        g.addColorStop(0.65, 'rgba(255,255,255,0.85)');
        g.addColorStop(0.85, 'rgba(186,230,253,0.35)');
        g.addColorStop(1.0, 'rgba(186,230,253,0.0)');
        ctx.fillStyle = g;
        ctx.fillRect(0, 0, 128, 128);
        const tex = new THREE.CanvasTexture(c);
        tex.needsUpdate = true;
        return tex;
    })();

    const haloGlowTex = createRadialGlowTexture('rgba(255,252,235,1.0)', 'rgba(186,230,253,0.45)', 'rgba(56,189,248,0.0)');
    const warmLampGlowTex = createRadialGlowTexture('rgba(255,235,180,0.95)', 'rgba(245,158,11,0.38)', 'rgba(245,158,11,0.0)');
    const smokePuffTex = createRadialGlowTexture('rgba(226,232,240,0.58)', 'rgba(203,213,225,0.28)', 'rgba(203,213,225,0.0)');

    // -------------------------------------------------------------
    // 3. DYNAMIC 24-HOUR TROPICAL SKY DOME (GLSL)
    // -------------------------------------------------------------
    const skyUniforms = {
        uTopColor:     { value: new THREE.Color(0x0B1E3D) },
        uHorizonColor: { value: new THREE.Color(0xE88D5A) },
        uBottomColor:  { value: new THREE.Color(0x0A1B30) },
        uSunDir:       { value: new THREE.Vector3(0.85, 0.18, -0.35).normalize() },
        uSunColor:     { value: new THREE.Color(0xFFD28E) },
        uStarAlpha:    { value: 0.35 }
    };

    const skyMat = new THREE.ShaderMaterial({
        uniforms: skyUniforms,
        side: THREE.BackSide,
        depthWrite: false,
        vertexShader: `
            varying vec3 vWorldPos;
            void main() {
                vec4 wp = modelMatrix * vec4(position, 1.0);
                vWorldPos = wp.xyz;
                gl_Position = projectionMatrix * viewMatrix * wp;
            }
        `,
        fragmentShader: `
            uniform vec3 uTopColor;
            uniform vec3 uHorizonColor;
            uniform vec3 uBottomColor;
            uniform vec3 uSunDir;
            uniform vec3 uSunColor;
            uniform float uStarAlpha;
            varying vec3 vWorldPos;

            float hash(vec3 p) {
                p = fract(p * 0.3183099 + 0.1);
                p *= 17.0;
                return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
            }

            void main() {
                vec3 dir = normalize(vWorldPos);
                float h = dir.y;
                vec3 col = (h >= 0.0)
                    ? mix(uHorizonColor, uTopColor, pow(clamp(h, 0.0, 1.0), 0.55))
                    : mix(uHorizonColor, uBottomColor, clamp(-h * 4.0, 0.0, 1.0));

                float sunDot = max(dot(dir, normalize(uSunDir)), 0.0);
                float sunHalo = pow(sunDot, 10.0) * 0.42 + pow(sunDot, 64.0) * 0.65;
                float sunDisc = smoothstep(0.9985, 0.9996, sunDot) * 2.0;
                col += uSunColor * (sunHalo + sunDisc) * smoothstep(-0.08, 0.08, uSunDir.y);

                if (uStarAlpha > 0.02 && h > 0.08) {
                    vec3 cell = floor(dir * 260.0);
                    float star = smoothstep(0.9965, 0.9995, hash(cell));
                    col += vec3(0.85, 0.92, 1.0) * star * uStarAlpha * smoothstep(0.08, 0.35, h);
                }
                gl_FragColor = vec4(col, 1.0);
            }
        `
    });
    scene.add(new THREE.Mesh(new THREE.SphereGeometry(1600, 32, 20), skyMat));

    // -------------------------------------------------------------
    // 4. ATMOSPHERIC LIGHTING RIG
    // -------------------------------------------------------------
    const hemiLight = new THREE.HemisphereLight(0x7EC8E3, 0x1E293B, 0.85);
    scene.add(hemiLight);

    const sunLight = new THREE.DirectionalLight(0xFFE3B8, 1.6);
    sunLight.position.set(220, 95, -90);
    sunLight.castShadow = true;
    sunLight.shadow.mapSize.width = 1024;
    sunLight.shadow.mapSize.height = 1024;
    sunLight.shadow.bias = -0.0005;
    sunLight.shadow.camera.near = 20;
    sunLight.shadow.camera.far = 820;
    sunLight.shadow.camera.left = -310;
    sunLight.shadow.camera.right = 310;
    sunLight.shadow.camera.top = 310;
    sunLight.shadow.camera.bottom = -310;
    scene.add(sunLight);

    const moonFill = new THREE.DirectionalLight(0x60A5FA, 0.25);
    moonFill.position.set(-140, 120, 120);
    scene.add(moonFill);

    const harborFloodLights = [];
    const harborLampSprites = [];
    const nightEmissiveMats = [];

    // -------------------------------------------------------------
    // 5. CUSTOM GLSL OCEAN WATER SHADER + WAVE PHYSICS
    // -------------------------------------------------------------
    let waveScale = 1.0;

    function sampleWave(x, z, t) {
        const s = waveScale;
        const p1 = x * 0.032 + z * 0.014 + t * 1.65;
        const p2 = x * -0.021 + z * 0.041 + t * 1.32;
        const p3 = x * 0.058 - z * 0.036 + t * 2.15;
        const p4 = x * -0.015 - z * 0.024 + t * 0.95;

        const a1 = 0.42 * s, a2 = 0.28 * s, a3 = 0.14 * s, a4 = 0.22 * s;
        const y = Math.sin(p1) * a1 + Math.cos(p2) * a2 + Math.sin(p3) * a3 + Math.sin(p4) * a4;
        const dhdx = Math.cos(p1) * a1 * 0.032 + Math.sin(p2) * a2 * 0.021 + Math.cos(p3) * a3 * 0.058 - Math.cos(p4) * a4 * 0.015;
        const dhdz = Math.cos(p1) * a1 * 0.014 - Math.sin(p2) * a2 * 0.041 - Math.cos(p3) * a3 * 0.036 - Math.cos(p4) * a4 * 0.024;
        return { y: y, dhdx: dhdx, dhdz: dhdz };
    }

    const waterUniforms = {
        uTime:         { value: 0.0 },
        uWaveScale:    { value: 1.0 },
        uDeepColor:    { value: new THREE.Color(0x061E3C) },
        uShallowColor: { value: new THREE.Color(0x0E6B78) },
        uSkyHorizon:   { value: new THREE.Color(0xE88D5A) },
        uSkyTop:       { value: new THREE.Color(0x1D4ED8) },
        uSunDir:       { value: new THREE.Vector3(0.85, 0.18, -0.35).normalize() },
        uSunColor:     { value: new THREE.Color(0xFFD28E) },
        uFogColor:     { value: fogColor.clone() },
        uFogDensity:   { value: 0.00135 },
        uTideY:        { value: 0.0 }
    };

    const waterGeo = new THREE.PlaneGeometry(1500, 1500, 84, 84);
    waterGeo.rotateX(-Math.PI / 2);

    const waterMat = new THREE.ShaderMaterial({
        uniforms: waterUniforms,
        vertexShader: `
            uniform float uTime;
            uniform float uWaveScale;
            uniform float uTideY;
            varying vec3 vWorldPos;
            varying vec3 vNormal;
            varying float vCrest;

            void main() {
                vec3 pos = position;
                float x = pos.x;
                float z = pos.z;
                float t = uTime;
                float harborCalm = mix(0.45, 1.0, smoothstep(-35.0, 95.0, x));
                float amp = uWaveScale * harborCalm;

                float p1 = x * 0.032 + z * 0.014 + t * 1.65;
                float p2 = x * -0.021 + z * 0.041 + t * 1.32;
                float p3 = x * 0.058 - z * 0.036 + t * 2.15;
                float p4 = x * -0.015 - z * 0.024 + t * 0.95;

                float a1 = 0.42 * amp, a2 = 0.28 * amp, a3 = 0.14 * amp, a4 = 0.22 * amp;
                float h = sin(p1) * a1 + cos(p2) * a2 + sin(p3) * a3 + sin(p4) * a4;
                pos.y = h + uTideY;

                float dhdx = cos(p1) * a1 * 0.032 + sin(p2) * a2 * 0.021 + cos(p3) * a3 * 0.058 - cos(p4) * a4 * 0.015;
                float dhdz = cos(p1) * a1 * 0.014 - sin(p2) * a2 * 0.041 - cos(p3) * a3 * 0.036 - cos(p4) * a4 * 0.024;

                vNormal = normalize(vec3(-dhdx * 1.85, 1.0, -dhdz * 1.85));
                vCrest = clamp((h / max(0.25, amp)) * 0.5 + 0.5, 0.0, 1.0);

                vec4 wp = modelMatrix * vec4(pos, 1.0);
                vWorldPos = wp.xyz;
                gl_Position = projectionMatrix * viewMatrix * wp;
            }
        `,
        fragmentShader: `
            uniform float uTime;
            uniform vec3 uDeepColor;
            uniform vec3 uShallowColor;
            uniform vec3 uSkyHorizon;
            uniform vec3 uSkyTop;
            uniform vec3 uSunDir;
            uniform vec3 uSunColor;
            uniform vec3 uFogColor;
            uniform float uFogDensity;
            varying vec3 vWorldPos;
            varying vec3 vNormal;
            varying float vCrest;

            void main() {
                vec3 V = normalize(cameraPosition - vWorldPos);
                float r1 = sin(vWorldPos.x * 0.28 + uTime * 2.4 + vWorldPos.z * 0.19);
                float r2 = cos(vWorldPos.z * 0.34 - uTime * 2.1 + vWorldPos.x * 0.14);
                vec3 N = normalize(vNormal + vec3(r1 * 0.055, 0.0, r2 * 0.055));

                float nearWharf = 1.0 - smoothstep(-35.0, 75.0, vWorldPos.x);
                float nearBanks = smoothstep(95.0, 132.0, abs(vWorldPos.z)) * (1.0 - smoothstep(140.0, 260.0, vWorldPos.x));
                vec3 baseWater = mix(uDeepColor, uShallowColor, clamp(max(nearWharf * 0.85, nearBanks * 0.75), 0.0, 1.0));
                baseWater += vec3(0.02, 0.14, 0.16) * pow(vCrest, 3.0) * max(0.15, uSunDir.y + 0.2);

                float fresnel = clamp(0.06 + pow(1.0 - max(dot(N, V), 0.0), 4.0) * 0.84, 0.0, 0.92);
                vec3 reflDir = reflect(-V, N);
                vec3 skyRefl = mix(uSkyHorizon, uSkyTop, clamp(reflDir.y * 1.4, 0.0, 1.0));
                vec3 color = mix(baseWater, skyRefl, fresnel);

                vec3 L = normalize(uSunDir);
                vec3 H = normalize(L + V);
                float dayVis = smoothstep(-0.08, 0.14, L.y);
                color += uSunColor * (pow(max(dot(N, H), 0.0), 180.0) * 1.65 + pow(max(dot(N, H), 0.0), 28.0) * 0.26) * dayVis;

                float edgeDist = min(abs(vWorldPos.x + 35.0), min(abs(vWorldPos.z + 130.0), abs(vWorldPos.z - 130.0)));
                float foamWave = sin(edgeDist * 1.25 - uTime * 3.1 + sin(vWorldPos.z * 0.12) * 2.0) * 0.5 + 0.5;
                float shoreFoam = (1.0 - smoothstep(0.0, 7.5, edgeDist)) * smoothstep(0.35, 0.85, foamWave);
                float totalFoam = clamp(shoreFoam * 0.65 + smoothstep(0.84, 0.98, vCrest) * 0.18, 0.0, 0.78);
                vec3 foamColor = mix(vec3(0.55, 0.72, 0.82), vec3(0.95, 0.98, 1.0), clamp(dayVis + 0.35, 0.0, 1.0));
                color = mix(color, foamColor, totalFoam);

                float distCam = length(cameraPosition - vWorldPos);
                float fogFactor = 1.0 - exp(-uFogDensity * uFogDensity * distCam * distCam);
                color = mix(color, uFogColor, clamp(fogFactor, 0.0, 1.0));

                gl_FragColor = vec4(color, 1.0);
            }
        `
    });
    scene.add(new THREE.Mesh(waterGeo, waterMat));

    // -------------------------------------------------------------
    // 6. LIGHTHOUSE WITH DUAL VOLUMETRIC GLSL BEAMS
    // -------------------------------------------------------------
    const LighthouseRoot = new THREE.Group();
    LighthouseRoot.position.set(78, 0, -124);
    scene.add(LighthouseRoot);

    const rockMat = new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.92, metalness: 0.05 });
    const concreteMat = new THREE.MeshStandardMaterial({ color: 0x64748B, roughness: 0.78, metalness: 0.1 });

    const baseMound = new THREE.Mesh(new THREE.CylinderGeometry(9.5, 13.5, 4.5, 10), rockMat);
    baseMound.position.set(0, 2.0, 0);
    baseMound.receiveShadow = true;
    LighthouseRoot.add(baseMound);

    for (let i = 0; i < 10; i++) {
        const ang = (i / 10) * Math.PI * 2;
        const r = 8.5 + (i % 3) * 1.4;
        const boulder = new THREE.Mesh(new THREE.DodecahedronGeometry(2.4 + (i % 2) * 1.1, 0), rockMat);
        boulder.position.set(Math.cos(ang) * r, 1.0 + (i % 2) * 0.6, Math.sin(ang) * r);
        boulder.rotation.set(i, i * 0.7, 0);
        boulder.castShadow = true;
        LighthouseRoot.add(boulder);
    }

    const pedestal = new THREE.Mesh(new THREE.CylinderGeometry(5.2, 5.8, 3.2, 8), concreteMat);
    pedestal.position.set(0, 5.4, 0);
    pedestal.castShadow = true;
    LighthouseRoot.add(pedestal);

    const towerWhiteMat = new THREE.MeshStandardMaterial({ color: 0xF8FAFC, roughness: 0.45 });
    const towerRedMat = new THREE.MeshStandardMaterial({ color: 0xDC2626, roughness: 0.45 });

    const towerMesh = new THREE.Mesh(new THREE.CylinderGeometry(2.3, 4.1, 18.0, 20), towerWhiteMat);
    towerMesh.position.set(0, 16.0, 0);
    towerMesh.castShadow = true;
    LighthouseRoot.add(towerMesh);

    const stripe1 = new THREE.Mesh(new THREE.CylinderGeometry(3.22, 3.56, 3.4, 20), towerRedMat);
    stripe1.position.set(0, 13.0, 0);
    LighthouseRoot.add(stripe1);

    const stripe2 = new THREE.Mesh(new THREE.CylinderGeometry(2.58, 2.90, 3.2, 20), towerRedMat);
    stripe2.position.set(0, 20.0, 0);
    LighthouseRoot.add(stripe2);

    const LanternRoomGroup = new THREE.Group();
    LanternRoomGroup.position.set(0, 25.2, 0);
    LighthouseRoot.add(LanternRoomGroup);

    const galleryMat = new THREE.MeshStandardMaterial({ color: 0x1E293B, roughness: 0.5, metalness: 0.5 });
    LanternRoomGroup.add(new THREE.Mesh(new THREE.CylinderGeometry(3.5, 3.2, 0.9, 20), galleryMat));

    const railRing = new THREE.Mesh(new THREE.TorusGeometry(3.35, 0.08, 6, 24), galleryMat);
    railRing.rotation.x = Math.PI / 2;
    railRing.position.set(0, 1.0, 0);
    LanternRoomGroup.add(railRing);

    for (let i = 0; i < 8; i++) {
        const a = (i / 8) * Math.PI * 2;
        const post = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 1.0, 6), galleryMat);
        post.position.set(Math.cos(a) * 3.35, 0.5, Math.sin(a) * 3.35);
        LanternRoomGroup.add(post);
    }

    const lanternGlassMat = new THREE.MeshStandardMaterial({
        color: 0xFEF9C3, emissive: 0xFDE68A, emissiveIntensity: 1.4,
        roughness: 0.1, metalness: 0.1, transparent: true, opacity: 0.85
    });
    const lanternGlass = new THREE.Mesh(new THREE.CylinderGeometry(2.15, 2.15, 3.2, 16), lanternGlassMat);
    lanternGlass.position.set(0, 2.0, 0);
    LanternRoomGroup.add(lanternGlass);

    const cupolaMat = new THREE.MeshStandardMaterial({ color: 0x0F766E, roughness: 0.35, metalness: 0.65 });
    const roofCupola = new THREE.Mesh(new THREE.SphereGeometry(2.35, 16, 12, 0, Math.PI * 2, 0, Math.PI / 2), cupolaMat);
    roofCupola.position.set(0, 3.55, 0);
    LanternRoomGroup.add(roofCupola);

    const finialSpire = new THREE.Mesh(new THREE.ConeGeometry(0.25, 2.2, 8), galleryMat);
    finialSpire.position.set(0, 6.7, 0);
    LanternRoomGroup.add(finialSpire);

    const lighthouseHalo = new THREE.Sprite(new THREE.SpriteMaterial({
        map: haloGlowTex, color: 0xFFFBEB, transparent: true, opacity: 0.9,
        blending: THREE.AdditiveBlending, depthWrite: false
    }));
    lighthouseHalo.position.set(0, 2.0, 0);
    lighthouseHalo.scale.set(16, 16, 1);
    LanternRoomGroup.add(lighthouseHalo);

    const LightRotorPivot = new THREE.Group();
    LightRotorPivot.position.set(0, 2.0, 0);
    LanternRoomGroup.add(LightRotorPivot);

    LightRotorPivot.add(new THREE.PointLight(0xFEF3C7, 2.5, 45));

    const spotLight = new THREE.SpotLight(0xFFFBEB, 5.5, 360, Math.PI / 8, 0.55, 1.0);
    const spotTarget = new THREE.Object3D();
    spotTarget.position.set(0, -14, 145);
    LightRotorPivot.add(spotTarget);
    spotLight.target = spotTarget;
    LightRotorPivot.add(spotLight);

    const beamUniforms = { uColor: { value: new THREE.Color(0xFFF6D6) }, uIntensity: { value: 0.55 } };

    function createVolumetricBeam(length, endRadius, dirZ) {
        const geo = new THREE.ConeGeometry(endRadius, length, 32, 1, true);
        geo.translate(0, -length / 2, 0);
        geo.rotateX(-Math.PI / 2);
        geo.rotateX(Math.atan2(14, 145));
        if (dirZ < 0) geo.rotateY(Math.PI);

        return new THREE.Mesh(geo, new THREE.ShaderMaterial({
            uniforms: beamUniforms,
            transparent: true,
            depthWrite: false,
            side: THREE.DoubleSide,
            blending: THREE.AdditiveBlending,
            vertexShader: `
                varying vec2 vUv;
                varying vec3 vNormalView;
                varying vec3 vViewPos;
                void main() {
                    vUv = uv;
                    vNormalView = normalize(normalMatrix * normal);
                    vec4 mv = modelViewMatrix * vec4(position, 1.0);
                    vViewPos = -mv.xyz;
                    gl_Position = projectionMatrix * mv;
                }
            `,
            fragmentShader: `
                uniform vec3 uColor;
                uniform float uIntensity;
                varying vec2 vUv;
                varying vec3 vNormalView;
                varying vec3 vViewPos;
                void main() {
                    float axialFade = pow(clamp(vUv.y, 0.0, 1.0), 1.65) * smoothstep(1.0, 0.96, vUv.y);
                    float softEdge = pow(abs(dot(normalize(vNormalView), normalize(vViewPos))), 1.45);
                    gl_FragColor = vec4(uColor, axialFade * softEdge * uIntensity);
                }
            `
        }));
    }

    LightRotorPivot.add(createVolumetricBeam(155, 19, 1));
    LightRotorPivot.add(createVolumetricBeam(110, 13, -1));

    // -------------------------------------------------------------
    // 7. AUTHENTIC MERCEDES (PANDAWAN) FISH PORT LANDSCAPE & DETAILS
    //    (Strict boundary preserved: Water begins at X = -35.0)
    // -------------------------------------------------------------
    const WHARF_FRONT_X = -35.0;
    const NORTH_WALL_Z = -130.0;
    const SOUTH_WALL_Z = 130.0;
    const DECK_Y = 5.5;

    const sandMat      = new THREE.MeshStandardMaterial({ color: 0x8C7B65, roughness: 0.92 });
    const grassMat     = new THREE.MeshStandardMaterial({ color: 0x264631, roughness: 0.88 });
    const palmTrunkMat = new THREE.MeshStandardMaterial({ color: 0x6B4F35, roughness: 0.9 });
    const palmLeafMat  = new THREE.MeshStandardMaterial({ color: 0x2D6A4F, roughness: 0.75, side: THREE.DoubleSide });
    const steelMat     = new THREE.MeshStandardMaterial({ color: 0x94A3B8, roughness: 0.4, metalness: 0.65 });
    const asphaltMat   = new THREE.MeshStandardMaterial({ color: 0x293241, roughness: 0.88 });
    const wharfDeckMat = new THREE.MeshStandardMaterial({ color: 0x526072, roughness: 0.84, metalness: 0.06 });
    const lineWhiteMat = new THREE.MeshBasicMaterial({ color: 0xE2E8F0 });
    const lineYellowMat= new THREE.MeshBasicMaterial({ color: 0xFACC15 });

    // Authentic Pandawan Pavilion Colors (Cream-Yellow upper + Maroon lower + Blue roof + Dark Timber trusses)
    const creamMat      = new THREE.MeshStandardMaterial({ color: 0xF4E4BC, roughness: 0.72 });
    const maroonMat     = new THREE.MeshStandardMaterial({ color: 0x7F271E, roughness: 0.76 });
    const marketRoofMat = new THREE.MeshStandardMaterial({ color: 0x1D4F91, roughness: 0.42, metalness: 0.35 });
    const timberMat     = new THREE.MeshStandardMaterial({ color: 0x3D2618, roughness: 0.9 });
    const marketFloorMat= new THREE.MeshStandardMaterial({ color: 0x64748B, roughness: 0.68 });
    const bulbEmissive  = new THREE.MeshStandardMaterial({ color: 0xFFFBEB, emissive: 0xFDE047, emissiveIntensity: 1.2 });
    nightEmissiveMats.push(bulbEmissive);

    // --- 7A. EXPANDED CONCRETE PORT COMPLEX GROUND (X: -195 to -35, Z: -130 to +130) ---
    const portGround = new THREE.Mesh(new THREE.BoxGeometry(160, DECK_Y, 260), wharfDeckMat);
    portGround.position.set(-115, DECK_Y / 2, 0);
    portGround.receiveShadow = true;
    scene.add(portGround);

    // Coastal flanking shelves & backdrop hills pushed cleanly behind the town road
    const northLand = new THREE.Mesh(new THREE.BoxGeometry(440, 8, 175), sandMat);
    northLand.position.set(30, 3.5, -221);
    northLand.receiveShadow = true;
    scene.add(northLand);

    const southLand = new THREE.Mesh(new THREE.BoxGeometry(440, 8, 175), sandMat);
    southLand.position.set(30, 3.5, 221);
    southLand.receiveShadow = true;
    scene.add(southLand);

    function addCoastalHill(x, z, rx, ry, rz) {
        const hill = new THREE.Mesh(new THREE.SphereGeometry(1, 14, 10, 0, Math.PI * 2, 0, Math.PI / 2), grassMat);
        hill.scale.set(rx, ry, rz);
        hill.position.set(x, 3.0, z);
        hill.receiveShadow = true;
        scene.add(hill);
    }

    function addPalmTree(x, y, z, scale) {
        const g = new THREE.Group();
        g.position.set(x, y, z);
        const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.28 * scale, 0.52 * scale, 9.5 * scale, 6), palmTrunkMat);
        trunk.position.y = 4.7 * scale;
        trunk.rotation.z = (Math.random() - 0.5) * 0.22;
        trunk.castShadow = true;
        g.add(trunk);
        const crownY = 9.2 * scale;
        for (let i = 0; i < 6; i++) {
            const ang = (i / 6) * Math.PI * 2 + Math.random() * 0.3;
            const frond = new THREE.Mesh(new THREE.ConeGeometry(1.1 * scale, 5.2 * scale, 4), palmLeafMat);
            frond.position.set(Math.cos(ang) * 2.1 * scale, crownY - 0.3 * scale, Math.sin(ang) * 2.1 * scale);
            frond.rotation.z = -Math.PI / 2.6;
            frond.rotation.y = -ang;
            g.add(frond);
        }
        scene.add(g);
    }

    addCoastalHill(-235, -85, 78, 30, 105);
    addCoastalHill(-240, 75, 82, 34, 110);
    addCoastalHill(10, -212, 105, 22, 62);
    addCoastalHill(155, -218, 92, 20, 58);
    addCoastalHill(35, 210, 118, 24, 65);
    addCoastalHill(155, 214, 85, 20, 55);

    [
        [-138, 6.2, -148], [-98, 6.2, -146], [-55, 6.2, -148], [12, 6.2, -146], [42, 6.2, -144],
        [-132, 6.2, 148], [-82, 6.2, 148], [-25, 6.2, 146], [28, 6.2, 148], [72, 6.2, 145]
    ].forEach((pt, idx) => addPalmTree(pt[0], pt[1], pt[2], 0.9 + (idx % 3) * 0.2));

    // Breakwater Seawalls with Riprap Stones (North Z = -130, South Z = +130)
    const seawallMat = new THREE.MeshStandardMaterial({ color: 0x475569, roughness: 0.78, metalness: 0.15 });
    const northSeawall = new THREE.Mesh(new THREE.BoxGeometry(360, 7, 9), seawallMat);
    northSeawall.position.set(68, 3.5, -134.5);
    northSeawall.receiveShadow = true;
    scene.add(northSeawall);

    const southSeawall = new THREE.Mesh(new THREE.BoxGeometry(360, 7, 9), seawallMat);
    southSeawall.position.set(68, 3.5, 134.5);
    southSeawall.receiveShadow = true;
    scene.add(southSeawall);

    const riprapGeo = new THREE.DodecahedronGeometry(2.2, 0);
    for (let rx = -30; rx <= 235; rx += 16) {
        const rn = new THREE.Mesh(riprapGeo, rockMat);
        rn.position.set(rx + (rx % 7), 1.4, -129.8);
        rn.scale.set(1.3, 0.85, 1.0);
        rn.rotation.set(rx, rx * 0.5, 0);
        scene.add(rn);

        const rs = new THREE.Mesh(riprapGeo, rockMat);
        rs.position.set(rx + ((rx + 4) % 7), 1.4, 129.8);
        rs.scale.set(1.3, 0.85, 1.0);
        rs.rotation.set(rx * 0.3, rx, 0);
        scene.add(rs);
    }

    // Wharf edge pilings & yellow safety curb along X = -35.0 (split cleanly at the Z = 68.5 divider jetty)
    const fenderMat = new THREE.MeshStandardMaterial({ color: 0x0F172A, roughness: 0.9 });
    const pilingGeo = new THREE.CylinderGeometry(0.65, 0.65, 6.2, 8);
    for (let pz = -124; pz <= 124; pz += 12) {
        if (Math.abs(pz - 68.5) < 5.2) continue;
        const piling = new THREE.Mesh(pilingGeo, fenderMat);
        piling.position.set(-34.7, 2.4, pz);
        scene.add(piling);
    }
    const hazardLipMat = new THREE.MeshStandardMaterial({ color: 0xEAB308, roughness: 0.6 });
    const hazardLipNorth = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.22, 194), hazardLipMat);
    hazardLipNorth.position.set(-35.4, DECK_Y + 0.11, -33.0); // Z: -130 to 64.0
    scene.add(hazardLipNorth);
    const hazardLipSouth = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.22, 57), hazardLipMat);
    hazardLipSouth.position.set(-35.4, DECK_Y + 0.11, 101.5); // Z: 73.0 to 130.0
    scene.add(hazardLipSouth);

    // --- 7B. PANDAWAN FISH MARKET PAVILION (EXTERIOR + FULL INTERIOR DETAILS) ---
    const pavilionGroup = new THREE.Group();
    pavilionGroup.position.set(-59, DECK_Y, -16);
    scene.add(pavilionGroup);

    const PAV_W = 24;
    const PAV_L = 148;

    // Raised concrete market trading platform with stepped edge
    const marketSlab = new THREE.Mesh(new THREE.BoxGeometry(PAV_W, 0.65, PAV_L), marketFloorMat);
    marketSlab.position.set(0, 0.325, 0);
    marketSlab.receiveShadow = true;
    pavilionGroup.add(marketSlab);

    // Two-tone square columns (Maroon lower base + Cream-yellow upper column)
    const colLowerGeo = new THREE.BoxGeometry(0.95, 2.8, 0.95);
    const colUpperGeo = new THREE.BoxGeometry(0.9, 4.4, 0.9);
    const trussTieGeo = new THREE.BoxGeometry(PAV_W + 0.6, 0.38, 0.38);
    const trussDiagGeo = new THREE.BoxGeometry(5.2, 0.22, 0.22);

    for (let cz = -70; cz <= 70; cz += 14) {
        for (const cx of [-11.0, 11.0]) {
            const cBot = new THREE.Mesh(colLowerGeo, maroonMat);
            cBot.position.set(cx, 2.0, cz);
            cBot.castShadow = true;
            pavilionGroup.add(cBot);

            const cTop = new THREE.Mesh(colUpperGeo, creamMat);
            cTop.position.set(cx, 5.6, cz);
            cTop.castShadow = true;
            pavilionGroup.add(cTop);
        }

        // Exposed dark timber roof truss spanning each bay
        const tieBeam = new THREE.Mesh(trussTieGeo, timberMat);
        tieBeam.position.set(0, 7.6, cz);
        pavilionGroup.add(tieBeam);

        for (const side of [-1, 1]) {
            const rafter = new THREE.Mesh(new THREE.BoxGeometry(13.2, 0.3, 0.3), timberMat);
            rafter.position.set(side * 6.0, 9.15, cz);
            rafter.rotation.z = -side * 0.24;
            pavilionGroup.add(rafter);

            const strut = new THREE.Mesh(trussDiagGeo, timberMat);
            strut.position.set(side * 4.5, 8.35, cz);
            strut.rotation.z = side * 0.42;
            pavilionGroup.add(strut);
        }

        // Hanging warm market light bulb from truss center
        if (cz % 28 === 0) {
            const cord = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.2, 4), fenderMat);
            cord.position.set(0, 7.0, cz);
            pavilionGroup.add(cord);

            const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.24, 6, 6), bulbEmissive);
            bulb.position.set(0, 6.35, cz);
            pavilionGroup.add(bulb);

            if (cz === -28 || cz === 28) {
                const mLight = new THREE.PointLight(0xFDE68A, 1.8, 78, 1.4);
                mLight.position.set(0, 5.8, cz);
                pavilionGroup.add(mLight);
                harborFloodLights.push(mLight);
            }
        }
    }

    // Perimeter cream concrete beams supporting the blue corrugated roof
    for (const cx of [-11.0, 11.0]) {
        const topBeam = new THREE.Mesh(new THREE.BoxGeometry(0.75, 0.85, PAV_L), creamMat);
        topBeam.position.set(cx, 7.65, 0);
        pavilionGroup.add(topBeam);
    }

    // Blue pitched corrugated roof with cream fascia eaves
    const roofSlopeL = new THREE.Mesh(new THREE.BoxGeometry(14.6, 0.36, PAV_L + 4), marketRoofMat);
    roofSlopeL.position.set(-6.6, 9.55, 0);
    roofSlopeL.rotation.z = 0.24;
    roofSlopeL.castShadow = true;
    pavilionGroup.add(roofSlopeL);

    const roofSlopeR = new THREE.Mesh(new THREE.BoxGeometry(14.6, 0.36, PAV_L + 4), marketRoofMat);
    roofSlopeR.position.set(6.6, 9.55, 0);
    roofSlopeR.rotation.z = -0.24;
    roofSlopeR.castShadow = true;
    pavilionGroup.add(roofSlopeR);

    // Cream fascia boards along both eaves
    for (const side of [-1, 1]) {
        const fascia = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.65, PAV_L + 4.2), creamMat);
        fascia.position.set(side * 13.6, 7.82, 0);
        pavilionGroup.add(fascia);
    }

    // Overhead Pandawan Fish Port Signboard facing parking lot (-X) and harbor (+X)
    const portSignTex = createSignTexture('PANDAWAN FISH PORT', 'MERCEDES · CAMARINES NORTE', '#1E3A5F', '#FACC15', '#F8FAFC');
    const portSignMat = new THREE.MeshBasicMaterial({ map: portSignTex });
    const signLand = new THREE.Mesh(new THREE.PlaneGeometry(18, 3.6), portSignMat);
    signLand.rotation.y = -Math.PI / 2;
    signLand.position.set(-13.8, 8.9, 0);
    pavilionGroup.add(signLand);

    const signSea = new THREE.Mesh(new THREE.PlaneGeometry(18, 3.6), portSignMat);
    signSea.rotation.y = Math.PI / 2;
    signSea.position.set(13.8, 8.9, 0);
    pavilionGroup.add(signSea);

    // Enclosed Yellow/Maroon Cashier & Broker Booths inside Pavilion (matching photo)
    const boothYellowMat = new THREE.MeshStandardMaterial({ color: 0xEAB308, roughness: 0.6 });
    const boothOrangeMat = new THREE.MeshStandardMaterial({ color: 0xC2410C, roughness: 0.65 });
    [-48, -6, 36].forEach(bz => {
        const booth = new THREE.Group();
        booth.position.set(-4.5, 0.65, bz);
        const lower = new THREE.Mesh(new THREE.BoxGeometry(4.4, 1.5, 5.2), boothOrangeMat);
        lower.position.y = 0.75;
        lower.castShadow = true;
        booth.add(lower);

        const upper = new THREE.Mesh(new THREE.BoxGeometry(4.4, 1.9, 5.2), boothYellowMat);
        upper.position.y = 2.45;
        booth.add(upper);

        const cap = new THREE.Mesh(new THREE.BoxGeometry(4.7, 0.25, 5.5), creamMat);
        cap.position.y = 3.5;
        booth.add(cap);

        const win = new THREE.Mesh(new THREE.BoxGeometry(0.15, 1.0, 2.8), fenderMat);
        win.position.set(2.2, 2.35, 0);
        booth.add(win);

        pavilionGroup.add(booth);
    });

    // Interior Fish Market Props: Blue Ribbed Fish Crates Packed w/ Fish, Coolers, Banyera Basins, Hanging Scales & Traders
    const coolerOrange = new THREE.MeshStandardMaterial({ color: 0xF97316, roughness: 0.55 });
    const coolerBrick  = new THREE.MeshStandardMaterial({ color: 0xB91C1C, roughness: 0.6 });
    const coolerTeal   = new THREE.MeshStandardMaterial({ color: 0x0F766E, roughness: 0.55 });
    const coolerWhite  = new THREE.MeshStandardMaterial({ color: 0xF1F5F9, roughness: 0.85 });
    const basinRed     = new THREE.MeshStandardMaterial({ color: 0xDC2626, roughness: 0.45 });
    const basinBlue    = new THREE.MeshStandardMaterial({ color: 0x2563EB, roughness: 0.45 });
    const fishSilver   = new THREE.MeshStandardMaterial({ color: 0xCBD5E1, metalness: 0.65, roughness: 0.25 });
    const scaleDialMat = new THREE.MeshBasicMaterial({ color: 0xF8FAFC });

    // Procedural Packed Silver-Fish Texture (for blue fish crates!)
    function createFishFillTexture() {
        const c = document.createElement('canvas'); c.width = 128; c.height = 128;
        const ctx = c.getContext('2d');
        ctx.fillStyle = '#334155'; ctx.fillRect(0, 0, 128, 128);
        for (let i = 0; i < 42; i++) {
            const fx = (i * 37) % 116 + 6;
            const fy = (i * 53) % 116 + 6;
            const ang = ((i * 29) % 180) * Math.PI / 180;
            ctx.save();
            ctx.translate(fx, fy);
            ctx.rotate(ang);
            const g = ctx.createLinearGradient(-16, -4, 16, 4);
            g.addColorStop(0, '#64748B');
            g.addColorStop(0.45, '#E2E8F0');
            g.addColorStop(1, '#475569');
            ctx.fillStyle = g;
            ctx.beginPath();
            ctx.ellipse(0, 0, 15, 4.2, 0, 0, Math.PI * 2);
            ctx.fill();
            ctx.fillStyle = '#1E293B';
            ctx.fillRect(-13, -1.2, 22, 1.4);
            ctx.restore();
        }
        // Crushed ice flecks
        ctx.fillStyle = 'rgba(240, 249, 255, 0.55)';
        for (let j = 0; j < 28; j++) {
            ctx.fillRect((j * 41) % 122, (j * 67) % 122, 4, 3);
        }
        const tex = new THREE.CanvasTexture(c);
        tex.needsUpdate = true;
        return tex;
    }

    const crateBlueMat   = new THREE.MeshStandardMaterial({ color: 0x2563EB, roughness: 0.42 });
    const crateRibMat    = new THREE.MeshStandardMaterial({ color: 0x1D4ED8, roughness: 0.48 });
    const crateFishMat   = new THREE.MeshStandardMaterial({ map: createFishFillTexture(), metalness: 0.45, roughness: 0.32 });
    const _crateBoxGeo   = new THREE.BoxGeometry(0.68, 0.42, 0.96);
    const _crateRimGeo   = new THREE.BoxGeometry(0.73, 0.06, 1.01);
    const _crateRibXGeo  = new THREE.BoxGeometry(0.71, 0.05, 0.99);
    const _crateFishGeo  = new THREE.BoxGeometry(0.60, 0.08, 0.88);

    function createBlueFishCrate(withFish, scale) {
        const sc = scale || 1.0;
        const cg = new THREE.Group();
        const body = new THREE.Mesh(_crateBoxGeo, crateBlueMat);
        body.position.y = 0.21;
        body.castShadow = true;
        cg.add(body);
        const rim = new THREE.Mesh(_crateRimGeo, crateRibMat);
        rim.position.y = 0.42;
        cg.add(rim);
        const ribMid = new THREE.Mesh(_crateRibXGeo, crateRibMat);
        ribMid.position.y = 0.22;
        cg.add(ribMid);
        if (withFish !== false) {
            const fill = new THREE.Mesh(_crateFishGeo, crateFishMat);
            fill.position.y = 0.43;
            cg.add(fill);
        }
        if (sc !== 1.0) cg.scale.setScalar(sc);
        return cg;
    }

    function createFishCrateStack(cols, rows, layers, scale) {
        const sc = scale || 1.0;
        const sg = new THREE.Group();
        const stepX = 0.76 * sc;
        const stepZ = 1.04 * sc;
        const stepY = 0.45 * sc;
        for (let ly = 0; ly < layers; ly++) {
            for (let ix = 0; ix < cols; ix++) {
                for (let iz = 0; iz < rows; iz++) {
                    // Only top layer needs visible fish fill, saving draw weight
                    const cr = createBlueFishCrate(ly === layers - 1, sc);
                    cr.position.set(
                        (ix - (cols - 1) * 0.5) * stepX,
                        ly * stepY,
                        (iz - (rows - 1) * 0.5) * stepZ
                    );
                    sg.add(cr);
                }
            }
        }
        return sg;
    }

    const coolerGeo = new THREE.BoxGeometry(1.5, 1.15, 1.1);
    const basinGeo  = new THREE.CylinderGeometry(0.62, 0.48, 0.36, 10);
    const fishGeo   = new THREE.CylinderGeometry(0.54, 0.54, 0.08, 10);
    const tableGeo  = new THREE.BoxGeometry(2.2, 0.95, 5.2);
    const coolerMats = [coolerOrange, coolerBrick, coolerTeal, coolerWhite];

    for (let iz = -62; iz <= 62; iz += 11) {
        // Concrete/wood fish display tables along center aisle
        const tbl = new THREE.Mesh(tableGeo, concreteMat);
        tbl.position.set(3.5, 1.12, iz);
        tbl.castShadow = true;
        pavilionGroup.add(tbl);

        // Blue rectangular fish crates loaded with fish right ON display tables & stacked beside stalls!
        const tblCrateA = createBlueFishCrate(true, 1.0);
        tblCrateA.position.set(3.5, 1.62, iz - 1.3);
        pavilionGroup.add(tblCrateA);
        const tblCrateB = createBlueFishCrate(true, 1.0);
        tblCrateB.position.set(3.5, 1.62, iz + 1.2);
        tblCrateB.rotation.y = 0.12;
        pavilionGroup.add(tblCrateB);

        const floorStack = createFishCrateStack(2, 1, (Math.abs(iz) % 22 === 0) ? 3 : 2, 1.0);
        floorStack.position.set(1.2, 0.65, iz + 1.6);
        pavilionGroup.add(floorStack);

        const seaSideStack = createFishCrateStack(1, 2, 2, 1.0);
        seaSideStack.position.set(9.2, 0.65, iz);
        pavilionGroup.add(seaSideStack);

        // Insulated ice cooler boxes beside stalls
        const c1 = new THREE.Mesh(coolerGeo, coolerMats[Math.abs(iz) % 4]);
        c1.position.set(1.2, 1.22, iz - 1.4);
        c1.castShadow = true;
        pavilionGroup.add(c1);

        const c2 = new THREE.Mesh(coolerGeo, coolerMats[(Math.abs(iz) + 1) % 4]);
        c2.position.set(1.2, 1.22, iz + 0.1);
        c2.castShadow = true;
        pavilionGroup.add(c2);

        // Round red & blue banyera plastic basins filled with silvery fish
        for (let bi = 0; bi < 3; bi++) {
            const bMesh = new THREE.Mesh(basinGeo, (iz + bi) % 2 === 0 ? basinRed : basinBlue);
            bMesh.position.set(6.8 + (bi % 2) * 1.45, 0.84, iz - 1.5 + bi * 1.45);
            pavilionGroup.add(bMesh);

            const fishTop = new THREE.Mesh(fishGeo, fishSilver);
            fishTop.position.set(bMesh.position.x, 0.98, bMesh.position.z);
            pavilionGroup.add(fishTop);
        }

        // Hanging red circular spring weighing scale every second bay (interactive pivot!)
        if (Math.abs(iz) % 22 === 0) {
            const scalePivot = new THREE.Group();
            scalePivot.position.set(3.6, 7.5, iz);
            const chain = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 3.8, 4), fenderMat);
            chain.position.set(0, -1.9, 0);
            scalePivot.add(chain);

            const scaleBody = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.24, 12), basinRed);
            scaleBody.rotation.z = Math.PI / 2;
            scaleBody.position.set(0, -4.0, 0);
            scalePivot.add(scaleBody);

            const dial = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.26, 12), scaleDialMat);
            dial.rotation.z = Math.PI / 2;
            dial.position.set(0, -4.0, 0);
            scalePivot.add(dial);

            const pan = new THREE.Mesh(new THREE.CylinderGeometry(0.46, 0.36, 0.14, 10), steelMat);
            pan.position.set(0, -4.85, 0);
            scalePivot.add(pan);

            pavilionGroup.add(scalePivot);
            window._hangingScales = window._hangingScales || [];
            window._hangingScales.push({ pivot: scalePivot, worldZ: -16 + iz, sway: 0 });
        }
    }

    // Stylized Low-Poly Market Vendors & Buyers inside Pavilion
    const shirtPalette = [0x38BDF8, 0xF59E0B, 0x10B981, 0xEF4444, 0xE2E8F0, 0x6366F1];
    const skinMat = new THREE.MeshStandardMaterial({ color: 0xD4A373, roughness: 0.75 });
    const pantsMat = new THREE.MeshStandardMaterial({ color: 0x1E293B, roughness: 0.85 });
    const torsoGeo = new THREE.CylinderGeometry(0.32, 0.36, 0.95, 7);
    const headGeo  = new THREE.SphereGeometry(0.24, 7, 7);
    const legsGeo  = new THREE.CylinderGeometry(0.26, 0.28, 0.85, 6);

    function addPerson(parent, x, y, z, colorHex, rotY) {
        const p = new THREE.Group();
        p.position.set(x, y, z);
        p.rotation.y = rotY;
        const legs = new THREE.Mesh(legsGeo, pantsMat);
        legs.position.y = 0.42;
        p.add(legs);
        const torso = new THREE.Mesh(torsoGeo, new THREE.MeshStandardMaterial({ color: colorHex, roughness: 0.7 }));
        torso.position.y = 1.28;
        torso.castShadow = true;
        p.add(torso);
        const head = new THREE.Mesh(headGeo, skinMat);
        head.position.y = 1.98;
        p.add(head);
        parent.add(p);
    }

    // Replaced static market figures with articulated animated vendors, buyers & porters in Section 7F.

    // Concrete wheel stops lining the parking side of the Pandawan Pavilion (from photo)
    const wheelStopGeo = new THREE.BoxGeometry(0.75, 0.42, 2.2);
    for (let wz = -70; wz <= 68; wz += 5.5) {
        const ws = new THREE.Mesh(wheelStopGeo, concreteMat);
        ws.position.set(-73.5, DECK_Y + 0.21, -16 + wz);
        scene.add(ws);
    }

    // --- 7C. WATERFRONT SEAFOOD GRILLING STATION & KAINAN ("PALUTUAN / MANANG'S KAINAN") ---
    // Structurally accurate sloped timber roof: every post meets its beam & rafter flush (zero floating gaps!)
    const kainanGroup = new THREE.Group();
    kainanGroup.position.set(-60, DECK_Y, 96);
    scene.add(kainanGroup);

    const kainanDeck = new THREE.Mesh(
        new THREE.BoxGeometry(26, 0.5, 34),
        new THREE.MeshStandardMaterial({ color: 0x78716C, roughness: 0.85 })
    );
    kainanDeck.position.set(0, 0.25, 0);
    kainanDeck.receiveShadow = true;
    kainanGroup.add(kainanDeck);

    // Stepped perimeter stone curb around Palutuan deck
    const kainanCurb = new THREE.Mesh(new THREE.BoxGeometry(27.0, 0.24, 35.0), concreteMat);
    kainanCurb.position.set(0, 0.12, 0);
    kainanCurb.receiveShadow = true;
    kainanGroup.add(kainanCurb);

    // Exact roof slope geometry: y(x) = ROOF_CENTER_Y - x * Math.tan(ROOF_TILT)
    const K_ROOF_Y = 6.45;
    const K_ROOF_TILT = 0.085; // Slopes gently down toward the sea (+X) for rain runoff
    const kRoofHeightAt = (x) => K_ROOF_Y - x * Math.tan(K_ROOF_TILT);

    // Corrugated terracotta roof deck + subtle standing ribs + clean fascia trim
    const kainanRoofMat = new THREE.MeshStandardMaterial({ color: 0x9A3412, roughness: 0.52, metalness: 0.25 });
    const kainanRibMat  = new THREE.MeshStandardMaterial({ color: 0x7C2D12, roughness: 0.55, metalness: 0.28 });
    const kainanRoofPivot = new THREE.Group();
    kainanRoofPivot.position.set(0, K_ROOF_Y, 0);
    kainanRoofPivot.rotation.z = -K_ROOF_TILT;
    kainanGroup.add(kainanRoofPivot);

    const kainanRoof = new THREE.Mesh(new THREE.BoxGeometry(27.6, 0.28, 35.6), kainanRoofMat);
    kainanRoof.position.set(0, 0.14, 0);
    kainanRoof.castShadow = true;
    kainanRoofPivot.add(kainanRoof);

    // Corrugation ribs + exposed underside rafters aligned cleanly under the roof plane
    const kRibGeo = new THREE.BoxGeometry(27.5, 0.10, 0.24);
    const kRafterGeo = new THREE.BoxGeometry(26.6, 0.28, 0.24);
    for (let kz = -15.5; kz <= 15.5; kz += 3.1) {
        const rib = new THREE.Mesh(kRibGeo, kainanRibMat);
        rib.position.set(0, 0.30, kz);
        kainanRoofPivot.add(rib);
    }
    for (let kz = -15; kz <= 15; kz += 5) {
        const raf = new THREE.Mesh(kRafterGeo, timberMat);
        raf.position.set(0, -0.14, kz);
        kainanRoofPivot.add(raf);
    }

    // Perimeter cream fascia boards framing all 4 eaves neatly
    for (const sx of [-13.85, 13.85]) {
        const fX = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.42, 35.8), creamMat);
        fX.position.set(sx, 0.08, 0);
        kainanRoofPivot.add(fX);
    }
    for (const sz of [-17.85, 17.85]) {
        const fZ = new THREE.Mesh(new THREE.BoxGeometry(27.8, 0.42, 0.18), creamMat);
        fZ.position.set(0, 0.08, sz);
        kainanRoofPivot.add(fZ);
    }

    // Longitudinal timber support beams at kx = -11.5, 0, +11.5 directly under the rafters
    for (const kx of [-11.5, 0, 11.5]) {
        const beamY = kRoofHeightAt(kx) - 0.34;
        const beam = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.36, 32.0), timberMat);
        beam.position.set(kx, beamY, 0);
        kainanGroup.add(beam);
    }

    // Timber posts dynamically sized per X-column so every post locks flush into its top beam!
    const kPlinthGeo = new THREE.BoxGeometry(0.68, 0.42, 0.68);
    for (const kx of [-11.5, 0, 11.5]) {
        const beamBottomY = kRoofHeightAt(kx) - 0.48;
        const postH = beamBottomY - 0.50;
        const postGeo = new THREE.CylinderGeometry(0.22, 0.26, postH, 8);
        for (const kz of [-15, -5, 5, 15]) {
            if (kx === 0 && (kz === -5 || kz === 5)) continue; // Keep open dining center clear
            const plinth = new THREE.Mesh(kPlinthGeo, concreteMat);
            plinth.position.set(kx, 0.71, kz);
            kainanGroup.add(plinth);

            const post = new THREE.Mesh(postGeo, timberMat);
            post.position.set(kx, 0.50 + postH / 2, kz);
            post.castShadow = true;
            kainanGroup.add(post);

            // Diagonal knee-brace brackets at top of outer posts
            if (kx !== 0) {
                const brace = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.16, 1.35), timberMat);
                brace.position.set(kx, beamBottomY - 0.42, kz + (kz < 0 ? 0.48 : -0.48));
                brace.rotation.x = kz < 0 ? -0.78 : 0.78;
                kainanGroup.add(brace);
            }
        }
    }

    // Back Kitchen Sawali Partition, Tiled Serving Counter & Flush Display Showcase (Zero Overhang!)
    const sawaliMatK = new THREE.MeshStandardMaterial({ color: 0xA8804C, roughness: 0.88 });
    const kSawali = new THREE.Mesh(new THREE.BoxGeometry(0.26, 3.8, 20.0), sawaliMatK);
    kSawali.position.set(-11.35, 2.4, -2);
    kainanGroup.add(kSawali);

    const counterBase = new THREE.Mesh(new THREE.BoxGeometry(3.0, 1.45, 18.0), creamMat);
    counterBase.position.set(-9.4, 1.225, -2);
    counterBase.castShadow = true;
    kainanGroup.add(counterBase);

    const counterTop = new THREE.Mesh(new THREE.BoxGeometry(3.3, 0.14, 18.4), new THREE.MeshStandardMaterial({ color: 0xE2E8F0, roughness: 0.32 }));
    counterTop.position.set(-9.4, 2.02, -2);
    kainanGroup.add(counterTop);

    // Glass seafood showcase sitting squarely ON TOP of the serving counter (y = 2.09..2.99)
    const kGlassCase = new THREE.Mesh(
        new THREE.BoxGeometry(1.5, 0.90, 9.0),
        new THREE.MeshStandardMaterial({ color: 0xBAE6FD, roughness: 0.12, transparent: true, opacity: 0.42 })
    );
    kGlassCase.position.set(-9.0, 2.54, -2);
    kainanGroup.add(kGlassCase);

    // Fresh seafood platters inside the display case
    for (let pz = -5.2; pz <= 1.2; pz += 2.1) {
        const tray = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.08, 1.45), steelMat);
        tray.position.set(-9.0, 2.14, pz);
        kainanGroup.add(tray);
        const fishP = new THREE.Mesh(new THREE.BoxGeometry(0.65, 0.14, 1.05), fishSilver);
        fishP.position.set(-9.0, 2.24, pz);
        kainanGroup.add(fishP);
    }

    // Dedicated Charcoal Grilling Station (Ihawan) with Glowing Embers, Fish Skewers & Exhaust Hood
    const grillGroup = new THREE.Group();
    grillGroup.position.set(7.5, 0.5, 11.5);
    kainanGroup.add(grillGroup);

    const grillBase = new THREE.Mesh(new THREE.BoxGeometry(4.2, 1.45, 2.2), maroonMat);
    grillBase.position.y = 0.725;
    grillBase.castShadow = true;
    grillGroup.add(grillBase);

    const emberMat = new THREE.MeshStandardMaterial({ color: 0xEA580C, emissive: 0xF97316, emissiveIntensity: 2.2 });
    nightEmissiveMats.push(emberMat);
    const embers = new THREE.Mesh(new THREE.BoxGeometry(3.6, 0.25, 1.6), emberMat);
    embers.position.y = 1.46;
    grillGroup.add(embers);

    const grillGrate = new THREE.Mesh(new THREE.BoxGeometry(3.7, 0.08, 1.7), fenderMat);
    grillGrate.position.y = 1.62;
    grillGroup.add(grillGrate);

    for (let fx = -1.3; fx <= 1.3; fx += 0.65) {
        const gFish = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.12, 0.85), new THREE.MeshStandardMaterial({ color: 0x7C2D12, roughness: 0.7 }));
        gFish.position.set(fx, 1.72, 0);
        grillGroup.add(gFish);
    }

    // Exhaust Hood + Vertical Metal Chimney Flue piercing cleanly through the sloped roof
    const hood = new THREE.Mesh(new THREE.ConeGeometry(2.6, 1.6, 4), steelMat);
    hood.rotation.y = Math.PI / 4;
    hood.position.y = 3.85;
    grillGroup.add(hood);

    const chimney = new THREE.Mesh(new THREE.CylinderGeometry(0.40, 0.46, 4.4, 8), steelMat);
    chimney.position.y = 6.55;
    grillGroup.add(chimney);

    const chimneyCap = new THREE.Mesh(new THREE.ConeGeometry(0.72, 0.38, 8), steelMat);
    chimneyCap.position.y = 8.95;
    grillGroup.add(chimneyCap);

    // Waterfront Wooden Dining Tables & Benches (diners & server handled cleanly in Section 7F!)
    const woodTableMat = new THREE.MeshStandardMaterial({ color: 0x92400E, roughness: 0.75 });
    const dTableGeo = new THREE.BoxGeometry(2.6, 0.16, 4.2);
    const dBenchGeo = new THREE.BoxGeometry(0.65, 0.14, 4.0);
    [[-1.5, -9], [5.8, -9], [-1.5, 0], [5.8, 0], [-1.5, 9]].forEach((pos) => {
        const tg = new THREE.Group();
        tg.position.set(pos[0], 0.5, pos[1]);
        const top = new THREE.Mesh(dTableGeo, woodTableMat);
        top.position.y = 1.05;
        top.castShadow = true;
        tg.add(top);
        const leg = new THREE.Mesh(new THREE.BoxGeometry(1.4, 1.0, 2.8), timberMat);
        leg.position.y = 0.5;
        tg.add(leg);
        for (const s of [-1, 1]) {
            const bench = new THREE.Mesh(dBenchGeo, woodTableMat);
            bench.position.set(s * 1.85, 0.56, 0);
            tg.add(bench);
        }
        kainanGroup.add(tg);
    });

    // Single Consolidated Warm Kainan PointLight (60 FPS optimized!) + Dual Signboards
    const kainanLight = new THREE.PointLight(0xFBBF24, 2.6, 56, 1.4);
    kainanLight.position.set(2, 4.8, 2);
    kainanGroup.add(kainanLight);
    harborFloodLights.push(kainanLight);

    const kainanSignTex = createSignTexture('PALUTO & IHAWAN', 'FRESH GRILL · KAINAN', '#7C2D12', '#FBBF24', '#FEF3C7');
    const kainanSign = new THREE.Mesh(new THREE.PlaneGeometry(11.5, 2.4), new THREE.MeshBasicMaterial({ map: kainanSignTex }));
    kainanSign.rotation.y = Math.PI / 2;
    kainanSign.position.set(13.98, kRoofHeightAt(13.8) + 0.15, 0);
    kainanGroup.add(kainanSign);

    const kainanSignBack = new THREE.Mesh(new THREE.PlaneGeometry(11.5, 2.4), new THREE.MeshBasicMaterial({ map: kainanSignTex }));
    kainanSignBack.rotation.y = -Math.PI / 2;
    kainanSignBack.position.set(-13.98, kRoofHeightAt(-13.8) + 0.15, 0);
    kainanGroup.add(kainanSignBack);

    // Rising Grill Smoke Particle Pool cleanly anchored to chimney flue top
    const smokeOrigin = new THREE.Vector3(-52.5, DECK_Y + 9.2, 107.5);
    const smokePuffs = [];
    for (let si = 0; si < 14; si++) {
        const sp = new THREE.Sprite(new THREE.SpriteMaterial({
            map: smokePuffTex, color: 0xE2E8F0, transparent: true, opacity: 0.0, depthWrite: false
        }));
        scene.add(sp);
        smokePuffs.push({
            sprite: sp,
            age: (si / 14) * 5.0,
            maxAge: 5.0,
            driftX: 1.6 + Math.random() * 0.9,
            driftZ: -0.6 + Math.random() * 1.2
        });
    }

    function updateGrillSmoke(dt) {
        for (let i = 0; i < smokePuffs.length; i++) {
            const p = smokePuffs[i];
            p.age += dt;
            if (p.age >= p.maxAge) p.age = 0;
            const t = p.age / p.maxAge;
            p.sprite.position.set(
                smokeOrigin.x + p.driftX * p.age,
                smokeOrigin.y + p.age * 2.2,
                smokeOrigin.z + p.driftZ * p.age + Math.sin(p.age * 1.4) * 0.6
            );
            const sc = 2.0 + t * 6.5;
            p.sprite.scale.set(sc, sc, 1);
            p.sprite.material.opacity = Math.sin(t * Math.PI) * 0.42;
        }
    }

    // --- 7D. CUSTOMER PARKING AREA, REAL-WORLD BARRIERS, TRUCKS & VEHICLES ---
    // Wide concrete parking plaza (X = -114 to -74, Z = -92 to +96)
    const parkingBayMat = new THREE.MeshStandardMaterial({ color: 0x3B4656, roughness: 0.86 });
    const parkingLot = new THREE.Mesh(new THREE.PlaneGeometry(38, 184), parkingBayMat);
    parkingLot.rotation.x = -Math.PI / 2;
    parkingLot.position.set(-96, DECK_Y + 0.04, 2);
    parkingLot.receiveShadow = true;
    scene.add(parkingLot);

    // Painted Parking Stall Lines
    for (let pz = -78; pz <= 82; pz += 8.5) {
        const stallLine = new THREE.Mesh(new THREE.PlaneGeometry(9.5, 0.24), lineWhiteMat);
        stallLine.rotation.x = -Math.PI / 2;
        stallLine.position.set(-106, DECK_Y + 0.06, pz);
        scene.add(stallLine);
    }

    // Signature Photo Props: Yellow A-Frame Metal Barricade & Orange Tire-Base Rope Stanchions!
    function addYellowBarricade(x, z, rotY) {
        const g = new THREE.Group();
        g.position.set(x, DECK_Y, z);
        g.rotation.y = rotY;
        const barYellow = new THREE.MeshStandardMaterial({ color: 0xFACC15, roughness: 0.45 });
        const board = new THREE.Mesh(new THREE.BoxGeometry(3.8, 1.85, 0.14), barYellow);
        board.position.y = 1.9;
        board.castShadow = true;
        g.add(board);
        for (const sx of [-1.45, 1.45]) {
            const legF = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 2.3, 6), barYellow);
            legF.position.set(sx, 1.05, 0.42); legF.rotation.x = -0.32; g.add(legF);
            const legB = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 2.3, 6), barYellow);
            legB.position.set(sx, 1.05, -0.42); legB.rotation.x = 0.32; g.add(legB);
        }
        scene.add(g);
    }

    function addTireStanchion(x, z) {
        const g = new THREE.Group();
        g.position.set(x, DECK_Y, z);
        const orangeTireMat = new THREE.MeshStandardMaterial({ color: 0xEA580C, roughness: 0.72 });
        const tire = new THREE.Mesh(new THREE.TorusGeometry(0.72, 0.28, 8, 14), orangeTireMat);
        tire.rotation.x = Math.PI / 2;
        tire.position.y = 0.28;
        tire.castShadow = true;
        g.add(tire);
        const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 2.2, 6), orangeTireMat);
        pole.position.y = 1.1;
        g.add(pole);
        scene.add(g);
    }

    addYellowBarricade(-82, 42, Math.PI * 0.42);
    addYellowBarricade(-82, -52, Math.PI * 0.5);
    addTireStanchion(-82, 29);
    addTireStanchion(-82, 54);

    // Rope line connecting tire stanchion to barricade
    const ropeCurve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(-82, DECK_Y + 1.8, 29),
        new THREE.Vector3(-82, DECK_Y + 0.55, 35.5),
        new THREE.Vector3(-82, DECK_Y + 1.75, 40.5)
    ]);
    const ropeMesh = new THREE.Mesh(
        new THREE.TubeGeometry(ropeCurve, 12, 0.06, 5, false),
        new THREE.MeshStandardMaterial({ color: 0xD97706, roughness: 0.85 })
    );
    scene.add(ropeMesh);

    // Procedural Delivery Fish Trucks, Customer Cars, Tricycles & Motorcycles
    const wheelMat = new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.9 });
    const glassCarMat = new THREE.MeshStandardMaterial({ color: 0x0EA5E9, roughness: 0.15, metalness: 0.4 });
    const STATIC_LAND_OBSTACLES = [];
    function registerStaticBox(x, z, w, l, rotY) {
        const c = Math.abs(Math.cos(rotY || 0)), s = Math.abs(Math.sin(rotY || 0));
        STATIC_LAND_OBSTACLES.push({ x: x, z: z, hx: (c * w + s * l) * 0.5, hz: (s * w + c * l) * 0.5 });
    }

    function addDeliveryTruck(x, z, rotY, cabHex) {
        registerStaticBox(x, z, 3.2, 8.6, rotY);
        const g = new THREE.Group();
        g.position.set(x, DECK_Y, z);
        g.rotation.y = rotY;
        const box = new THREE.Mesh(new THREE.BoxGeometry(3.2, 2.7, 6.2), new THREE.MeshStandardMaterial({ color: 0xF1F5F9, roughness: 0.5 }));
        box.position.set(0, 2.15, -1.2);
        box.castShadow = true;
        g.add(box);
        const cab = new THREE.Mesh(new THREE.BoxGeometry(3.0, 2.1, 2.3), new THREE.MeshStandardMaterial({ color: cabHex, roughness: 0.4 }));
        cab.position.set(0, 1.75, 3.1);
        cab.castShadow = true;
        g.add(cab);
        const wind = new THREE.Mesh(new THREE.PlaneGeometry(2.5, 0.9), glassCarMat);
        wind.position.set(0, 2.15, 4.26);
        g.add(wind);
        const wGeo = new THREE.CylinderGeometry(0.55, 0.55, 0.4, 10);
        for (const wx of [-1.55, 1.55]) {
            for (const wz of [-3.0, 3.0]) {
                const w = new THREE.Mesh(wGeo, wheelMat);
                w.rotation.z = Math.PI / 2;
                w.position.set(wx, 0.55, wz);
                g.add(w);
            }
        }
        scene.add(g);
    }

    function addCustomerCar(x, z, rotY, colorHex) {
        registerStaticBox(x, z, 2.3, 4.8, rotY);
        const g = new THREE.Group();
        g.position.set(x, DECK_Y, z);
        g.rotation.y = rotY;
        const bodyMat = new THREE.MeshStandardMaterial({ color: colorHex, roughness: 0.35, metalness: 0.35 });
        const base = new THREE.Mesh(new THREE.BoxGeometry(2.3, 0.9, 4.8), bodyMat);
        base.position.y = 0.78;
        base.castShadow = true;
        g.add(base);
        const cabin = new THREE.Mesh(new THREE.BoxGeometry(2.05, 0.8, 2.5), bodyMat);
        cabin.position.set(0, 1.55, -0.2);
        cabin.castShadow = true;
        g.add(cabin);
        const glass = new THREE.Mesh(new THREE.BoxGeometry(2.1, 0.58, 2.15), glassCarMat);
        glass.position.set(0, 1.58, -0.2);
        g.add(glass);
        const wGeo = new THREE.CylinderGeometry(0.38, 0.38, 0.3, 8);
        for (const wx of [-1.15, 1.15]) {
            for (const wz of [-1.45, 1.45]) {
                const w = new THREE.Mesh(wGeo, wheelMat);
                w.rotation.z = Math.PI / 2;
                w.position.set(wx, 0.38, wz);
                g.add(w);
            }
        }
        scene.add(g);
    }

    // Shared Vehicle Chrome, Cushion, Light & Rim Materials
    const sharedWhiteMat = new THREE.MeshStandardMaterial({ color: 0xF8FAFC, roughness: 0.38 });
    const chromeMat      = new THREE.MeshStandardMaterial({ color: 0xE2E8F0, roughness: 0.20, metalness: 0.88 });
    const darkTrimMat    = new THREE.MeshStandardMaterial({ color: 0x1E293B, roughness: 0.72, metalness: 0.25 });
    const cushionMat     = new THREE.MeshStandardMaterial({ color: 0x1E3A5F, roughness: 0.85 });
    const canopyRoofMat  = new THREE.MeshStandardMaterial({ color: 0x333042, roughness: 0.65 });
    const canopySkirtMat = new THREE.MeshStandardMaterial({ color: 0x6B212A, roughness: 0.55, transparent: true, opacity: 0.86, side: THREE.DoubleSide });
    const headLightEmMat = new THREE.MeshStandardMaterial({ color: 0xFFFBEB, emissive: 0xFEF08A, emissiveIntensity: 1.3 });
    const amberBlinkMat  = new THREE.MeshStandardMaterial({ color: 0xF59E0B, emissive: 0xF59E0B, emissiveIntensity: 0.9 });
    const tailLightEmMat = new THREE.MeshStandardMaterial({ color: 0x991B1B, emissive: 0xEF4444, emissiveIntensity: 0.9 });
    nightEmissiveMats.push(headLightEmMat, amberBlinkMat, tailLightEmMat);

    // Helper: Spoked-Look Wheel (dark tire + silver rim + hub)
    const _tireGeo = new THREE.CylinderGeometry(0.37, 0.37, 0.16, 14); _tireGeo.rotateZ(Math.PI / 2);
    const _rimGeo  = new THREE.CylinderGeometry(0.24, 0.24, 0.18, 12); _rimGeo.rotateZ(Math.PI / 2);
    const _hubGeo  = new THREE.CylinderGeometry(0.08, 0.08, 0.22, 8);  _hubGeo.rotateZ(Math.PI / 2);
    function makeSpokedWheel() {
        const wg = new THREE.Group();
        wg.add(new THREE.Mesh(_tireGeo, wheelMat));
        wg.add(new THREE.Mesh(_rimGeo, chromeMat));
        wg.add(new THREE.Mesh(_hubGeo, darkTrimMat));
        return wg;
    }

    // Helper: Front TODA Plate Decal Canvas Texture (e.g. "M-TODA 281 / Mercedes")
    function createTodaNoseTexture(bgCss, numStr) {
        const c = document.createElement('canvas'); c.width = 256; c.height = 256;
        const ctx = c.getContext('2d');
        ctx.fillStyle = bgCss; ctx.fillRect(0, 0, 256, 256);
        ctx.fillStyle = 'rgba(255,255,255,0.12)'; ctx.fillRect(0, 0, 256, 24);
        ctx.fillStyle = '#FFFFFF'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.font = 'bold 34px Inter, Arial, sans-serif'; ctx.fillText('M-TODA', 128, 62);
        ctx.font = '800 84px Inter, Arial, sans-serif'; ctx.fillText(numStr, 128, 146);
        ctx.font = 'italic 600 26px Georgia, serif'; ctx.fillText('Mercedes', 128, 214);
        const tex = new THREE.CanvasTexture(c); tex.needsUpdate = true; return tex;
    }

    // Detailed Motorcycle Builder (Forward = +Z) — used standalone AND mounted on TODA Tricycles
    function buildDetailedMotorcycle(tankHex, withFishBox) {
        const g = new THREE.Group();
        const tankMat = new THREE.MeshStandardMaterial({ color: tankHex, roughness: 0.30, metalness: 0.45 });

        const wF = makeSpokedWheel(); wF.position.set(0, 0.37, 0.86); g.add(wF);
        const wR = makeSpokedWheel(); wR.position.set(0, 0.37, -0.78); g.add(wR);

        // Front chrome mudguard curving over front wheel
        const fFender = new THREE.Mesh(new THREE.TorusGeometry(0.41, 0.06, 6, 12, Math.PI * 0.65), chromeMat);
        fFender.rotation.y = Math.PI / 2; fFender.rotation.z = 0.52; fFender.position.set(0, 0.39, 0.86); g.add(fFender);

        // Twin telescopic forks + dark gaiters
        for (const fx of [-0.13, 0.13]) {
            const fork = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.036, 0.96, 6), chromeMat);
            fork.position.set(fx, 0.82, 0.66); fork.rotation.x = -0.34; g.add(fork);
            const boot = new THREE.Mesh(new THREE.CylinderGeometry(0.048, 0.048, 0.32, 6), darkTrimMat);
            boot.position.set(fx, 0.68, 0.72); boot.rotation.x = -0.34; g.add(boot);
        }

        // Engine block + chrome exhaust pipe along left (+X) side
        const engine = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.36, 0.56), darkTrimMat);
        engine.position.set(0, 0.56, 0.05); g.add(engine);
        const muffler = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.07, 1.05, 8), chromeMat);
        muffler.rotation.x = Math.PI / 2; muffler.position.set(0.24, 0.42, -0.45); g.add(muffler);

        // Sculpted teardrop fuel tank + white racing stripe
        const tank = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.28, 0.72), tankMat);
        tank.position.set(0, 0.98, 0.22); tank.castShadow = true; g.add(tank);
        const tankStripe = new THREE.Mesh(new THREE.BoxGeometry(0.44, 0.07, 0.64), sharedWhiteMat);
        tankStripe.position.set(0, 1.00, 0.22); g.add(tankStripe);

        // Padded long seat
        const seat = new THREE.Mesh(new THREE.BoxGeometry(0.38, 0.17, 0.94), darkTrimMat);
        seat.position.set(0, 0.91, -0.46); g.add(seat);

        // Swept chrome handlebars, twin gauges, round mirrors, big chrome headlight & amber blinkers
        const hBar = new THREE.Mesh(new THREE.CylinderGeometry(0.026, 0.026, 0.86, 6), chromeMat);
        hBar.rotation.z = Math.PI / 2; hBar.position.set(0, 1.25, 0.52); g.add(hBar);
        for (const sx of [-0.38, 0.38]) {
            const grip = new THREE.Mesh(new THREE.CylinderGeometry(0.036, 0.036, 0.16, 6), darkTrimMat);
            grip.rotation.z = Math.PI / 2; grip.position.set(sx, 1.25, 0.52); g.add(grip);
            const mStem = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 0.24, 4), chromeMat);
            mStem.position.set(sx * 0.85, 1.37, 0.52); g.add(mStem);
            const mirror = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.03, 8), chromeMat);
            mirror.rotation.x = Math.PI / 2; mirror.position.set(sx * 0.92, 1.48, 0.52); g.add(mirror);
            const blink = new THREE.Mesh(new THREE.SphereGeometry(0.055, 6, 6), amberBlinkMat);
            blink.position.set(sx * 0.55, 1.12, 0.78); g.add(blink);
        }
        const hlShell = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.10, 0.16, 10), chromeMat);
        hlShell.rotation.x = Math.PI / 2; hlShell.position.set(0, 1.12, 0.78); g.add(hlShell);
        const hlLens = new THREE.Mesh(new THREE.CylinderGeometry(0.115, 0.115, 0.04, 10), headLightEmMat);
        hlLens.rotation.x = Math.PI / 2; hlLens.position.set(0, 1.12, 0.86); g.add(hlLens);

        const tl = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.10, 0.08), tailLightEmMat);
        tl.position.set(0, 0.88, -0.94); g.add(tl);

        if (withFishBox) {
            const box = new THREE.Mesh(new THREE.BoxGeometry(0.56, 0.44, 0.56), basinBlue);
            box.position.set(0, 1.15, -0.80); box.castShadow = true; g.add(box);
        }
        return g;
    }

    // Authentic Philippine TODA Tricycle Builder (Forward = +Z; Sidecar on Rider's Right = -X, Moto on +X)
    function buildPhilippineTricycle(bodyHex, todaNum, tankHex) {
        const g = new THREE.Group();
        const bodyMat = new THREE.MeshStandardMaterial({ color: bodyHex, roughness: 0.40, metalness: 0.18 });
        const bodyHexCss = '#' + bodyHex.toString(16).padStart(6, '0');

        // 1. Motorcycle on rider's left (+X = +0.58)
        const moto = buildDetailedMotorcycle(tankHex || 0x991B1B, false);
        moto.position.set(0.58, 0, 0);
        g.add(moto);

        // 2. Tubular Steel Chassis Cross-Struts connecting Motorcycle to Sidecar
        for (const cz of [-0.55, 0.15, 0.62]) {
            const strut = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.032, 0.78, 6), darkTrimMat);
            strut.rotation.z = Math.PI / 2;
            strut.position.set(0.18, 0.46, cz);
            g.add(strut);
        }

        // 3. Sidecar Cabin Group (centered at X = -0.58)
        const sc = new THREE.Group();
        sc.position.set(-0.58, 0, -0.05);
        g.add(sc);

        // Sidecar floor pan & curved lower front apron cowling
        const floorPan = new THREE.Mesh(new THREE.BoxGeometry(1.12, 0.12, 1.98), bodyMat);
        floorPan.position.set(0, 0.40, 0); floorPan.castShadow = true; sc.add(floorPan);

        const noseLower = new THREE.Mesh(new THREE.BoxGeometry(1.14, 0.82, 0.62), bodyMat);
        noseLower.position.set(0, 0.82, 0.72); noseLower.castShadow = true; sc.add(noseLower);

        // Curved front nose bumper lip + TODA Decal Plate ("M-TODA 281 / Mercedes")
        const noseBump = new THREE.Mesh(new THREE.BoxGeometry(1.20, 0.24, 0.74), bodyMat);
        noseBump.position.set(0, 0.50, 0.78); sc.add(noseBump);

        const todaTex = createTodaNoseTexture(bodyHexCss, todaNum || '281');
        const todaPlate = new THREE.Mesh(new THREE.PlaneGeometry(0.86, 0.66), new THREE.MeshBasicMaterial({ map: todaTex }));
        todaPlate.position.set(0, 0.88, 1.04); sc.add(todaPlate);

        // Sidecar angled front windshield with black rubber trim + white eyebrow visor
        const wsFrame = new THREE.Mesh(new THREE.BoxGeometry(1.06, 0.58, 0.07), darkTrimMat);
        wsFrame.position.set(0, 1.48, 0.86); wsFrame.rotation.x = -0.22; sc.add(wsFrame);
        const wsGlass = new THREE.Mesh(new THREE.PlaneGeometry(0.92, 0.46), glassCarMat);
        wsGlass.position.set(0, 1.48, 0.90); wsGlass.rotation.x = -0.22; sc.add(wsGlass);
        const visor = new THREE.Mesh(new THREE.BoxGeometry(1.16, 0.18, 0.28), sharedWhiteMat);
        visor.position.set(0, 1.82, 0.88); visor.rotation.x = 0.18; sc.add(visor);

        // Rear enclosed cabin back & upper side walls (leaving clean open passenger doorway on outer side!)
        const backWall = new THREE.Mesh(new THREE.BoxGeometry(1.12, 1.46, 0.16), bodyMat);
        backWall.position.set(0, 1.15, -0.92); backWall.castShadow = true; sc.add(backWall);

        const innerWall = new THREE.Mesh(new THREE.BoxGeometry(0.10, 1.44, 1.55), bodyMat);
        innerWall.position.set(0.52, 1.14, -0.15); sc.add(innerWall);

        const outerRearWall = new THREE.Mesh(new THREE.BoxGeometry(0.10, 1.44, 0.65), bodyMat);
        outerRearWall.position.set(-0.52, 1.14, -0.62); sc.add(outerRearWall);

        // White vertical entry grab pillar framing the open doorway (just like reference photo!)
        const entryPillar = new THREE.Mesh(new THREE.BoxGeometry(0.10, 1.38, 0.12), sharedWhiteMat);
        entryPillar.position.set(-0.54, 1.16, 0.58); sc.add(entryPillar);

        // Interior Navy-Blue Cushioned Passenger Bench Seat & Backrest
        const seatBase = new THREE.Mesh(new THREE.BoxGeometry(0.96, 0.22, 0.68), cushionMat);
        seatBase.position.set(0, 0.66, -0.45); sc.add(seatBase);
        const seatBack = new THREE.Mesh(new THREE.BoxGeometry(0.96, 0.72, 0.18), cushionMat);
        seatBack.position.set(0, 1.10, -0.76); seatBack.rotation.x = -0.12; sc.add(seatBack);

        // Contoured Sidecar Roof + Rear Chrome Luggage Rack
        const scRoof = new THREE.Mesh(new THREE.BoxGeometry(1.18, 0.16, 1.94), bodyMat);
        scRoof.position.set(0, 1.92, -0.02); scRoof.castShadow = true; sc.add(scRoof);
        const rack = new THREE.Mesh(new THREE.BoxGeometry(0.92, 0.06, 0.36), chromeMat);
        rack.position.set(0, 1.25, -1.14); sc.add(rack);

        // Outer Sidecar Wheel + Curved Arched Fender + Chrome Side Bumper Rail
        const sideW = makeSpokedWheel();
        sideW.position.set(-0.74, 0.37, -0.42); sc.add(sideW);
        const sideFender = new THREE.Mesh(new THREE.TorusGeometry(0.43, 0.085, 6, 14, Math.PI * 0.92), bodyMat);
        sideFender.rotation.y = Math.PI / 2; sideFender.position.set(-0.74, 0.38, -0.42); sc.add(sideFender);
        const sideRail = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.92, 6), bodyMat);
        sideRail.rotation.x = Math.PI / 2; sideRail.position.set(-0.88, 0.44, -0.42); sc.add(sideRail);

        // 4. Separate Driver Overhead Rain/Sun Canopy (Trapal) with Maroon Valance Skirt & Steel Struts!
        const canopyG = new THREE.Group();
        canopyG.position.set(0.54, 2.26, -0.04);
        canopyG.rotation.z = -0.07;
        const cTop = new THREE.Mesh(new THREE.BoxGeometry(1.24, 0.10, 1.72), canopyRoofMat);
        cTop.castShadow = true; canopyG.add(cTop);
        const cSkirtF = new THREE.Mesh(new THREE.BoxGeometry(1.22, 0.24, 0.05), canopySkirtMat);
        cSkirtF.position.set(0, -0.14, 0.84); canopyG.add(cSkirtF);
        const cSkirtS = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.24, 1.70), canopySkirtMat);
        cSkirtS.position.set(0.60, -0.14, 0); canopyG.add(cSkirtS);
        g.add(canopyG);

        // Tubular steel canopy support struts connecting sidecar roof to driver canopy
        for (const sz of [-0.62, 0.56]) {
            const st = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.62, 5), darkTrimMat);
            st.position.set(0.05, 2.08, sz); st.rotation.z = -0.62; g.add(st);
        }

        return g;
    }

    function addTricycle(x, z, rotY, colorHex, todaNum, tankHex) {
        registerStaticBox(x, z, 2.3, 2.2, rotY);
        const g = buildPhilippineTricycle(colorHex, todaNum, tankHex);
        g.position.set(x, DECK_Y, z);
        g.rotation.y = rotY;
        scene.add(g);
    }

    // Open-Bed / Stake-Side Cargo Fish Truck loaded with multiple blue fish crates (Forward = +Z)
    function buildCargoFishTruck(cabHex, withCrates) {
        const g = new THREE.Group();
        const cabMat = new THREE.MeshStandardMaterial({ color: cabHex || 0x0284C7, roughness: 0.38, metalness: 0.25 });
        const bedMat = new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.72 });
        const railMat= new THREE.MeshStandardMaterial({ color: 0x1D4ED8, roughness: 0.55 });

        // Steel flatbed deck & side stake rails
        const deck = new THREE.Mesh(new THREE.BoxGeometry(3.15, 0.28, 6.2), bedMat);
        deck.position.set(0, 1.02, -1.2); deck.castShadow = true; g.add(deck);
        const sideL = new THREE.Mesh(new THREE.BoxGeometry(0.10, 0.92, 6.1), railMat);
        sideL.position.set(-1.52, 1.58, -1.2); g.add(sideL);
        const sideR = new THREE.Mesh(new THREE.BoxGeometry(0.10, 0.92, 6.1), railMat);
        sideR.position.set(1.52, 1.58, -1.2); g.add(sideR);
        const tailGate = new THREE.Mesh(new THREE.BoxGeometry(3.05, 0.92, 0.12), railMat);
        tailGate.position.set(0, 1.58, -4.25); g.add(tailGate);
        const headBoard = new THREE.Mesh(new THREE.BoxGeometry(3.05, 1.65, 0.14), railMat);
        headBoard.position.set(0, 1.92, 1.82); g.add(headBoard);

        // Multi-stack blue fish crates packed with fish inside bed
        const crateLoad = new THREE.Group();
        const crStack = createFishCrateStack(3, 4, 2, 1.06);
        crStack.position.set(0, 1.16, -1.2);
        crateLoad.add(crStack);
        crateLoad.visible = (withCrates !== false);
        g.add(crateLoad);
        g.userData.crateLoad = crateLoad;

        // Forward cab + windshield + headlights + tail-lights
        const cab = new THREE.Mesh(new THREE.BoxGeometry(3.0, 2.15, 2.35), cabMat);
        cab.position.set(0, 1.82, 3.1); cab.castShadow = true; g.add(cab);
        const wind = new THREE.Mesh(new THREE.PlaneGeometry(2.55, 0.95), glassCarMat);
        wind.position.set(0, 2.22, 4.29); g.add(wind);
        const grille = new THREE.Mesh(new THREE.BoxGeometry(1.9, 0.52, 0.08), darkTrimMat);
        grille.position.set(0, 1.32, 4.29); g.add(grille);
        for (const hx of [-1.05, 1.05]) {
            const hl = new THREE.Mesh(new THREE.BoxGeometry(0.38, 0.22, 0.08), headLightEmMat);
            hl.position.set(hx, 1.25, 4.29); g.add(hl);
            const tl = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.20, 0.08), tailLightEmMat);
            tl.position.set(hx, 0.96, -4.32); g.add(tl);
        }

        const wGeo = new THREE.CylinderGeometry(0.55, 0.55, 0.42, 12); wGeo.rotateZ(Math.PI / 2);
        for (const wx of [-1.52, 1.52]) {
            for (const wz of [-3.3, -2.0, 3.0]) {
                const w = new THREE.Mesh(wGeo, wheelMat); w.position.set(wx, 0.55, wz); g.add(w);
            }
        }
        return g;
    }

    // Heavy Semi-Trailer Hauler ("Howler") w/ Blue Curtain Frame & Stacked Fish Crates (Forward = +Z)
    function buildFishHaulerTruck(cabHex, tarpHex, withCrates) {
        const g = new THREE.Group();
        const cabMat  = new THREE.MeshStandardMaterial({ color: cabHex || 0xF8FAFC, roughness: 0.32, metalness: 0.22 });
        const tarpMat = new THREE.MeshStandardMaterial({ color: tarpHex || 0x2563EB, roughness: 0.58, side: THREE.DoubleSide });
        const chassisMat = new THREE.MeshStandardMaterial({ color: 0x1E293B, roughness: 0.78 });

        // Tractor Unit (Front +Z: z = 2.6..5.4)
        const tractorChassis = new THREE.Mesh(new THREE.BoxGeometry(2.7, 0.45, 4.6), chassisMat);
        tractorChassis.position.set(0, 0.86, 3.2); g.add(tractorChassis);
        const cabBody = new THREE.Mesh(new THREE.BoxGeometry(2.95, 2.75, 2.65), cabMat);
        cabBody.position.set(0, 2.32, 3.95); cabBody.castShadow = true; g.add(cabBody);
        // Aerodynamic roof spoiler (like Scania/Volvo semi in reference image!)
        const roofSpoiler = new THREE.Mesh(new THREE.BoxGeometry(2.75, 0.62, 1.45), cabMat);
        roofSpoiler.position.set(0, 3.92, 3.35); roofSpoiler.rotation.x = 0.22; g.add(roofSpoiler);
        const wind = new THREE.Mesh(new THREE.PlaneGeometry(2.55, 1.15), glassCarMat);
        wind.position.set(0, 2.82, 5.29); g.add(wind);
        const grille = new THREE.Mesh(new THREE.BoxGeometry(2.05, 1.05, 0.12), darkTrimMat);
        grille.position.set(0, 1.72, 5.29); g.add(grille);
        for (const hx of [-1.05, 1.05]) {
            const hl = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.22, 0.1), headLightEmMat);
            hl.position.set(hx, 1.28, 5.29); g.add(hl);
        }

        // Long Semi-Trailer Flatbed (z = -5.4..+2.2) with Half-Open Blue Curtain Frame so crates are visible!
        const tBed = new THREE.Mesh(new THREE.BoxGeometry(3.15, 0.34, 7.6), chassisMat);
        tBed.position.set(0, 1.15, -1.6); tBed.castShadow = true; g.add(tBed);
        const tFrontWall = new THREE.Mesh(new THREE.BoxGeometry(3.12, 2.65, 0.18), sharedWhiteMat);
        tFrontWall.position.set(0, 2.62, 2.1); g.add(tFrontWall);
        const tRearFrame = new THREE.Mesh(new THREE.BoxGeometry(3.12, 2.65, 0.22), tarpMat);
        tRearFrame.position.set(0, 2.62, -5.3); g.add(tRearFrame);
        const tRoof = new THREE.Mesh(new THREE.BoxGeometry(3.18, 0.16, 7.6), sharedWhiteMat);
        tRoof.position.set(0, 3.98, -1.6); tRoof.castShadow = true; g.add(tRoof);

        // Low side curtain boards + top rails leaving mid-bay open to showcase packed crates of fish!
        for (const sx of [-1.54, 1.54]) {
            const lowSide = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.85, 7.4), tarpMat);
            lowSide.position.set(sx, 1.72, -1.6); g.add(lowSide);
            const topRail = new THREE.Mesh(new THREE.BoxGeometry(0.10, 0.28, 7.5), tarpMat);
            topRail.position.set(sx, 3.82, -1.6); g.add(topRail);
            for (const pz of [-5.2, -2.8, -0.4, 2.0]) {
                const post = new THREE.Mesh(new THREE.BoxGeometry(0.12, 2.75, 0.14), chromeMat);
                post.position.set(sx, 2.60, pz); g.add(post);
            }
        }

        // Dense Multi-Tier Payload of Blue Fish Crates inside the Hauler Trailer!
        const crateLoad = new THREE.Group();
        const crStack = createFishCrateStack(3, 5, 3, 1.12);
        crStack.position.set(0, 1.32, -1.6);
        crateLoad.add(crStack);
        crateLoad.visible = (withCrates !== false);
        g.add(crateLoad);
        g.userData.crateLoad = crateLoad;

        // Multi-Axle Heavy Wheels (front steer + tandem drive + tri-axle trailer!)
        const wGeo = new THREE.CylinderGeometry(0.56, 0.56, 0.44, 12); wGeo.rotateZ(Math.PI / 2);
        for (const wx of [-1.45, 1.45]) {
            for (const wz of [-4.6, -3.3, -2.0, 1.8, 3.1, 4.4]) {
                const w = new THREE.Mesh(wGeo, wheelMat); w.position.set(wx, 0.56, wz); g.add(w);
            }
        }
        return g;
    }

    // Stretched Authentic Philippine Passenger Jeepney ("BASUD - MERCEDES") with Seated Passengers (Zero Fish Crates!)
    function buildPhilippineJeepney(routeText, subText) {
        const g = new THREE.Group();
        const redMat   = new THREE.MeshStandardMaterial({ color: 0xEF4444, roughness: 0.36, metalness: 0.22 });
        const tealMat  = new THREE.MeshStandardMaterial({ color: 0x0284C7, roughness: 0.38, metalness: 0.25 });
        const goldMat  = new THREE.MeshStandardMaterial({ color: 0xF59E0B, roughness: 0.45 });
        const chromeS  = new THREE.MeshStandardMaterial({ color: 0xCBD5E1, roughness: 0.25, metalness: 0.85 });

        // Wide Teal Front Bumper & Red Stretched Engine Hood (+Z Front)
        const bumper = new THREE.Mesh(new THREE.BoxGeometry(2.55, 0.48, 0.42), tealMat);
        bumper.position.set(0, 0.58, 3.65); bumper.castShadow = true; g.add(bumper);
        const hood = new THREE.Mesh(new THREE.BoxGeometry(1.94, 0.88, 1.75), redMat);
        hood.position.set(0, 1.06, 2.68); hood.castShadow = true; g.add(hood);
        for (let gx = -0.45; gx <= 0.45; gx += 0.18) {
            const slat = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.56, 0.08), chromeS);
            slat.position.set(gx, 1.04, 3.57); g.add(slat);
        }
        for (const hx of [-0.72, 0.72]) {
            const hl = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.12, 10), headLightEmMat);
            hl.rotation.x = Math.PI / 2; hl.position.set(hx, 1.18, 3.57); g.add(hl);
            const tl = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.16, 0.08), tailLightEmMat);
            tl.position.set(hx, 0.92, -3.94); g.add(tl);
        }

        // Stretched Long Philippine PUJ Passenger Cabin (length 5.65m, z = -3.9 to +1.75)
        const cabBase = new THREE.Mesh(new THREE.BoxGeometry(2.20, 0.88, 5.65), sharedWhiteMat);
        cabBase.position.set(0, 1.02, -1.08); cabBase.castShadow = true; g.add(cabBase);
        const sideStripes = new THREE.Mesh(new THREE.BoxGeometry(2.24, 0.24, 5.62), tealMat);
        sideStripes.position.set(0, 1.38, -1.08); g.add(sideStripes);
        // Side Route Sign Strip ("MERCEDES <-> BASUD") on both sides
        const sideRteTex = createSignTexture('MERCEDES ⇄ BASUD', 'CAMARINES NORTE PUJ', '#1E3A8A', '#FACC15', '#FFFFFF');
        const sideRteMat = new THREE.MeshBasicMaterial({ map: sideRteTex });
        for (const sx of [-1.13, 1.13]) {
            const sr = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 0.42), sideRteMat);
            sr.rotation.y = sx > 0 ? Math.PI / 2 : -Math.PI / 2;
            sr.position.set(sx, 0.92, -1.0); g.add(sr);
        }

        // Long Jeepney Roof + Chromed Handrails + 4 Window Stanchions per Side
        const roof = new THREE.Mesh(new THREE.BoxGeometry(2.26, 0.18, 5.88), redMat);
        roof.position.set(0, 2.40, -1.02); roof.castShadow = true; g.add(roof);
        for (const px of [-1.04, 1.04]) {
            for (const pz of [1.72, 0.02, -1.72, -3.65]) {
                const post = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.96, 0.14), tealMat);
                post.position.set(px, 1.88, pz); g.add(post);
            }
            const topBar = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 5.4, 6), chromeS);
            topBar.rotation.x = Math.PI / 2; topBar.position.set(px * 0.72, 2.26, -1.0); g.add(topBar);
        }

        // Rear entry step & vertical chrome grab handle
        const rearStep = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.14, 0.42), chromeS);
        rearStep.position.set(0, 0.48, -4.02); g.add(rearStep);
        const grabBar = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 1.45, 6), chromeS);
        grabBar.position.set(0.65, 1.65, -3.90); g.add(grabBar);

        // Front Illuminated Overhead Route Signboard ("BASUD - MERCEDES")
        const signTex = createSignTexture(routeText || 'BASUD - MERCEDES', subText || 'PASSENGER JEEPNEY', '#F59E0B', '#DC2626', '#7F1D1D');
        const signBoard = new THREE.Mesh(new THREE.BoxGeometry(1.88, 0.54, 0.18), goldMat);
        signBoard.position.set(0, 2.70, 1.86); g.add(signBoard);
        const signFace = new THREE.Mesh(new THREE.PlaneGeometry(1.78, 0.46), new THREE.MeshBasicMaterial({ map: signTex }));
        signFace.position.set(0, 2.70, 1.96); g.add(signFace);

        // Windshield frame + spare tire on left cowl
        const windGlass = new THREE.Mesh(new THREE.PlaneGeometry(1.82, 0.64), glassCarMat);
        windGlass.position.set(0, 1.86, 1.76); windGlass.rotation.x = -0.18; g.add(windGlass);
        const spareTire = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.24, 12), wheelMat);
        spareTire.rotation.z = Math.PI / 2; spareTire.position.set(-1.20, 1.18, 1.45); g.add(spareTire);
        const spareCap = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.26, 12), sharedWhiteMat);
        spareCap.rotation.z = Math.PI / 2; spareCap.position.set(-1.20, 1.18, 1.45); g.add(spareCap);

        // Two Longitudinal Padded Passenger Benches Facing Inward + Real Seated Passengers & Driver!
        for (const bx of [-0.76, 0.76]) {
            const bench = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.24, 4.45), cushionMat);
            bench.position.set(bx, 0.96, -1.35); g.add(bench);
        }
        const passShirts = [0x38BDF8, 0xFACC15, 0x10B981, 0xEC4899, 0xF97316, 0xE2E8F0];
        const passCoords = [
            { x: -0.72, z: -0.10, ry: Math.PI / 2 },  { x: 0.72, z: -0.25, ry: -Math.PI / 2 },
            { x: -0.72, z: -1.45, ry: Math.PI / 2 },  { x: 0.72, z: -1.60, ry: -Math.PI / 2 },
            { x: -0.72, z: -2.80, ry: Math.PI / 2 },  { x: 0.72, z: -2.95, ry: -Math.PI / 2 },
            { x:  0.46, z:  1.15, ry: 0.0 } // Seated Jeepney Driver behind steering wheel!
        ];
        passCoords.forEach((pc, pi) => {
            const pg = new THREE.Group();
            pg.position.set(pc.x, 1.04, pc.z);
            pg.rotation.y = pc.ry;
            const pShirt = new THREE.MeshStandardMaterial({ color: pi === 6 ? 0x1E3A8A : passShirts[pi % passShirts.length], roughness: 0.72 });
            const legs = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.28, 0.34), pantsMat);
            legs.position.set(0, -0.02, 0.14); pg.add(legs);
            const torso = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.22, 0.56, 7), pShirt);
            torso.position.set(0, 0.32, 0); pg.add(torso);
            const hd = new THREE.Mesh(new THREE.SphereGeometry(0.17, 7, 7), skinMat);
            hd.position.set(0, 0.74, 0); pg.add(hd);
            g.add(pg);
        });

        const wGeo = new THREE.CylinderGeometry(0.46, 0.46, 0.35, 12); wGeo.rotateZ(Math.PI / 2);
        for (const wx of [-1.15, 1.15]) {
            for (const wz of [-2.85, 2.45]) {
                const w = new THREE.Mesh(wGeo, wheelMat); w.position.set(wx, 0.46, wz); g.add(w);
            }
        }
        return g;
    }

    // Delivery / Cargo trucks & Heavy Hauler staged near Pandawan fish market loading bay
    addDeliveryTruck(-82, 12,  -Math.PI / 2, 0x1E293B);
    const parkedCargoA = buildCargoFishTruck(0x0284C7, true);
    parkedCargoA.position.set(-82, DECK_Y, -32); parkedCargoA.rotation.y = -Math.PI / 2; scene.add(parkedCargoA);
    registerStaticBox(-82, -32, 3.2, 8.6, -Math.PI / 2);
    const parkedCargoB = buildCargoFishTruck(0xDC2626, true);
    parkedCargoB.position.set(-82, DECK_Y, -10); parkedCargoB.rotation.y = -Math.PI / 2; scene.add(parkedCargoB);
    registerStaticBox(-82, -10, 3.2, 8.6, -Math.PI / 2);
    const parkedHauler = buildFishHaulerTruck(0xF8FAFC, 0x2563EB, true);
    parkedHauler.position.set(-83, DECK_Y, -54); parkedHauler.rotation.y = -Math.PI / 2; scene.add(parkedHauler);
    registerStaticBox(-83, -54, 3.2, 10.8, -Math.PI / 2);

    // Basud Passenger Jeepney & TODA Terminal parked beside South Loading Bay (no crates!)
    const parkedBasudJeep = buildPhilippineJeepney('BASUD - MERCEDES', 'CAM. NORTE PUJ');
    parkedBasudJeep.position.set(-83, DECK_Y, 34); parkedBasudJeep.rotation.y = -Math.PI / 2; scene.add(parkedBasudJeep);
    registerStaticBox(-83, 34, 2.4, 7.6, -Math.PI / 2);

    // Basud Jeepney & TODA Terminal Signboard
    const basudTermGroup = new THREE.Group();
    basudTermGroup.position.set(-79.5, DECK_Y, 58);
    const btPole = new THREE.Mesh(new THREE.CylinderGeometry(0.10, 0.12, 3.6, 6), steelMat);
    btPole.position.y = 1.8; basudTermGroup.add(btPole);
    const btTex = createSignTexture('BASUD TODA & PUJ', 'PASSENGER TERMINAL', '#0F172A', '#FACC15', '#FFFFFF');
    const btSign = new THREE.Mesh(new THREE.PlaneGeometry(4.4, 1.3), new THREE.MeshBasicMaterial({ map: btTex, side: THREE.DoubleSide }));
    btSign.rotation.y = -Math.PI / 2; btSign.position.set(-0.08, 3.2, 0); basudTermGroup.add(btSign);
    scene.add(basudTermGroup);

    // Customer cars & authentic Philippine TODA tricycles parked neatly in stalls
    addCustomerCar(-106, -65, Math.PI / 2, 0xE2E8F0);
    addCustomerCar(-106, -48, Math.PI / 2, 0x334155);
    addCustomerCar(-106, -22, Math.PI / 2, 0x1D4ED8);
    addCustomerCar(-106, 4,   Math.PI / 2, 0xB91C1C);
    addCustomerCar(-106, 21,  Math.PI / 2, 0xCBD5E1);
    addCustomerCar(-106, 46,  Math.PI / 2, 0x0F766E);
    addCustomerCar(-106, 63,  Math.PI / 2, 0x475569);

    addTricycle(-106, 72, Math.PI / 2, 0x2E8B3C, '281', 0x991B1B);
    addTricycle(-106, 78, Math.PI / 2, 0x0284C7, '014', 0x1E293B);
    addTricycle(-83,  72, 0.2,         0xEAB308, '088', 0x991B1B);
    addTricycle(-83,  80, -0.1,        0xEA580C, '105', 0x1D4ED8);

    // --- 7E. PORT ACCESS ROAD LOOP, ENTRY GATE & EXIT GATE + TOWN BACKDROP ---
    // Main coastal access road behind parking lot (X = -128) + North Entry & South Exit connectors
    const mainRoad = new THREE.Mesh(new THREE.PlaneGeometry(16, 250), asphaltMat);
    mainRoad.rotation.x = -Math.PI / 2;
    mainRoad.position.set(-128, DECK_Y + 0.05, 0);
    mainRoad.receiveShadow = true;
    scene.add(mainRoad);

    // Road dashed centerline
    for (let rz = -115; rz <= 115; rz += 12) {
        const dash = new THREE.Mesh(new THREE.PlaneGeometry(0.35, 5.5), lineYellowMat);
        dash.rotation.x = -Math.PI / 2;
        dash.position.set(-128, DECK_Y + 0.08, rz);
        scene.add(dash);
    }

    // Entry Connector Road (North, Z = -96) & Exit Connector Road (South, Z = +96)
    const entryRoad = new THREE.Mesh(new THREE.PlaneGeometry(34, 14), asphaltMat);
    entryRoad.rotation.x = -Math.PI / 2;
    entryRoad.position.set(-108, DECK_Y + 0.05, -96);
    scene.add(entryRoad);

    const exitRoad = new THREE.Mesh(new THREE.PlaneGeometry(34, 14), asphaltMat);
    exitRoad.rotation.x = -Math.PI / 2;
    exitRoad.position.set(-108, DECK_Y + 0.05, 96);
    scene.add(exitRoad);

    // Build Port Bidirectional Entry & Exit Gates with Steel Gate Wings, Dual Boom Barriers & Manned Guardhouses
    function addPortGate(x, z, title, accentHex) {
        const g = new THREE.Group();
        g.position.set(x, DECK_Y, z);

        // Two heavy concrete gate pillars framing the 2-way road lane
        for (const gz of [-7.8, 7.8]) {
            const pBot = new THREE.Mesh(new THREE.BoxGeometry(1.6, 2.4, 1.6), maroonMat);
            pBot.position.set(0, 1.2, gz); g.add(pBot);
            const pTop = new THREE.Mesh(new THREE.BoxGeometry(1.45, 4.5, 1.45), creamMat);
            pTop.position.set(0, 4.65, gz); g.add(pTop);
        }

        // Overhead Steel Arch Beam + Readable Bidirectional Signboard ("ENTRY & EXIT")
        const beam = new THREE.Mesh(new THREE.BoxGeometry(1.3, 1.85, 17.8), steelMat);
        beam.position.set(0, 7.25, 0);
        beam.castShadow = true;
        g.add(beam);

        const sTex = createSignTexture(title, 'ENTRY & EXIT · MERCEDES PORT', '#0F172A', accentHex, '#F8FAFC');
        const sMat = new THREE.MeshBasicMaterial({ map: sTex });
        const sOut = new THREE.Mesh(new THREE.PlaneGeometry(12.8, 2.2), sMat);
        sOut.rotation.y = -Math.PI / 2; sOut.position.set(-0.7, 7.25, 0); g.add(sOut);
        const sIn = new THREE.Mesh(new THREE.PlaneGeometry(12.8, 2.2), sMat);
        sIn.rotation.y = Math.PI / 2; sIn.position.set(0.7, 7.25, 0); g.add(sIn);

        // Manned Port Security Guardhouse (Open Wrap-Around Windows + Interior Desk + Security Sign + Beacon)
        const ghX = 0.2, ghZ = -10.8;
        const ghPlinth = new THREE.Mesh(new THREE.BoxGeometry(4.6, 0.30, 4.6), concreteMat);
        ghPlinth.position.set(ghX, 0.15, ghZ); g.add(ghPlinth);

        // Lower masonry walls
        const ghBase = new THREE.Mesh(new THREE.BoxGeometry(4.0, 1.25, 4.0), maroonMat);
        ghBase.position.set(ghX, 0.92, ghZ); ghBase.castShadow = true; g.add(ghBase);

        // 4 corner structural cream columns framing open security observation windows
        for (const cx of [-1.75, 1.75]) {
            for (const cz of [-1.75, 1.75]) {
                const col = new THREE.Mesh(new THREE.BoxGeometry(0.45, 2.15, 0.45), creamMat);
                col.position.set(ghX + cx, 2.60, ghZ + cz); g.add(col);
            }
        }
        // Translucent security glass panes + pass-through inspection counter ledge
        const ghGlassMat = new THREE.MeshStandardMaterial({
            color: 0xBAE6FD, roughness: 0.12, metalness: 0.2, transparent: true, opacity: 0.32, side: THREE.DoubleSide
        });
        const winLane = new THREE.Mesh(new THREE.PlaneGeometry(3.1, 1.45), ghGlassMat);
        winLane.position.set(ghX, 2.38, ghZ + 1.85); g.add(winLane);
        const winRoad = new THREE.Mesh(new THREE.PlaneGeometry(3.1, 1.45), ghGlassMat);
        winRoad.rotation.y = -Math.PI / 2; winRoad.position.set(ghX - 1.85, 2.38, ghZ); g.add(winRoad);
        const winYard = new THREE.Mesh(new THREE.PlaneGeometry(3.1, 1.45), ghGlassMat);
        winYard.rotation.y = Math.PI / 2; winYard.position.set(ghX + 1.85, 2.38, ghZ); g.add(winYard);

        // Exterior inspection counter ledge + interior desk & warm ceiling bulb
        const counterLedge = new THREE.Mesh(new THREE.BoxGeometry(3.6, 0.14, 0.72), steelMat);
        counterLedge.position.set(ghX, 1.56, ghZ + 2.08); g.add(counterLedge);
        const deskInside = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.12, 0.9), timberMat);
        deskInside.position.set(ghX, 1.35, ghZ + 1.1); g.add(deskInside);
        const ghBulb = new THREE.Mesh(new THREE.SphereGeometry(0.18, 6, 6), bulbEmissive);
        ghBulb.position.set(ghX, 3.45, ghZ); g.add(ghBulb);

        // Guardhouse Pitched Overhang Roof + Security Beacon + "GUARDHOUSE" Facia Sign
        const ghHeader = new THREE.Mesh(new THREE.BoxGeometry(4.1, 0.42, 4.1), creamMat);
        ghHeader.position.set(ghX, 3.68, ghZ); g.add(ghHeader);
        const ghRoof = new THREE.Mesh(new THREE.BoxGeometry(5.1, 0.36, 5.1), marketRoofMat);
        ghRoof.position.set(ghX, 4.02, ghZ); ghRoof.castShadow = true; g.add(ghRoof);
        const ghBeacon = new THREE.Mesh(
            new THREE.CylinderGeometry(0.18, 0.22, 0.34, 8),
            new THREE.MeshStandardMaterial({ color: 0xF59E0B, emissive: 0xF59E0B, emissiveIntensity: 1.4 })
        );
        ghBeacon.position.set(ghX, 4.35, ghZ); g.add(ghBeacon);
        const ghSignTex = createSignTexture('GUARDHOUSE', 'PORT SECURITY', '#1E3A8A', '#FACC15', '#FFFFFF');
        const ghSignMat = new THREE.MeshBasicMaterial({ map: ghSignTex });
        const ghSignL = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 0.68), ghSignMat);
        ghSignL.position.set(ghX, 3.68, ghZ + 2.08); g.add(ghSignL);
        const ghSignR = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 0.68), ghSignMat);
        ghSignR.rotation.y = -Math.PI / 2; ghSignR.position.set(ghX - 2.08, 3.68, ghZ); g.add(ghSignR);

        // Hinged Yellow/Dark Steel Gate Wings mounted on both Gate Pillars
        const gateRailMat = new THREE.MeshStandardMaterial({ color: 0xFACC15, roughness: 0.42, metalness: 0.35 });
        function buildSteelWing(dirZ) {
            const wg = new THREE.Group();
            for (const barY of [0.65, 1.55]) {
                const bar = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.14, 5.6), gateRailMat);
                bar.position.set(0, barY, dirZ * 2.8); wg.add(bar);
            }
            for (let bz = 0.6; bz <= 5.2; bz += 0.9) {
                const picket = new THREE.Mesh(new THREE.BoxGeometry(0.08, 1.3, 0.10), darkTrimMat);
                picket.position.set(0, 1.1, dirZ * bz); wg.add(picket);
            }
            return wg;
        }
        const swingIn = buildSteelWing(1);
        swingIn.position.set(-0.75, 0, -7.0); swingIn.rotation.y = -0.85; g.add(swingIn);
        const swingOut = buildSteelWing(-1);
        swingOut.position.set(-0.75, 0, 7.0); swingOut.rotation.y = 0.85; g.add(swingOut);

        // Dual Bidirectional Boom Barriers (Inbound & Outbound lanes)
        function buildBoom(posZ, dirZ) {
            const bp = new THREE.Group();
            bp.position.set(0.35, 1.38, posZ);
            const ped = new THREE.Mesh(new THREE.BoxGeometry(0.55, 1.45, 0.55), gateRailMat);
            ped.position.set(0, -0.65, 0); bp.add(ped);
            const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.085, 6.4, 6), towerRedMat);
            arm.rotation.x = Math.PI / 2; arm.position.set(0, 0, dirZ * 3.2); bp.add(arm);
            const stripe = new THREE.Mesh(new THREE.CylinderGeometry(0.094, 0.094, 1.6, 6), lineWhiteMat);
            stripe.rotation.x = Math.PI / 2; stripe.position.set(0, 0, dirZ * 4.2); bp.add(stripe);
            g.add(bp);
            return bp;
        }
        const boomIn  = buildBoom(-6.9, 1);
        const boomOut = buildBoom(6.9, -1);

        scene.add(g);
        return { boomIn, boomOut, swingIn, swingOut };
    }

    const entryGate = addPortGate(-118, -96, 'NORTH GATE', '#34D399');
    const exitGate  = addPortGate(-118, 96,  'SOUTH GATE', '#F59E0B');

    // Complete Perimeter Concrete Security Fence separating Port Compound from Town Road
    const fenceMat = new THREE.MeshStandardMaterial({ color: 0x94A3B8, roughness: 0.8 });
    const fenceMid = new THREE.Mesh(new THREE.BoxGeometry(0.6, 2.4, 166), fenceMat);
    fenceMid.position.set(-118, DECK_Y + 1.2, -1.0);
    scene.add(fenceMid);
    const fenceNorth = new THREE.Mesh(new THREE.BoxGeometry(0.6, 2.4, 21), fenceMat);
    fenceNorth.position.set(-118, DECK_Y + 1.2, -119.5);
    scene.add(fenceNorth);
    const fenceSouth = new THREE.Mesh(new THREE.BoxGeometry(0.6, 2.4, 25), fenceMat);
    fenceSouth.position.set(-118, DECK_Y + 1.2, 117.5);
    scene.add(fenceSouth);

    // Town / Mercedes Public Market Roof Silhouettes across the road (X = -155 to -182)
    const townRoofColors = [0x991B1B, 0x334155, 0x1E40AF, 0x166534, 0x7C2D12, 0x475569];
    const townSpecs = [
        { x: -162, z: -92, w: 28, h: 10, d: 38, r: 1 }, // Mercedes Public Market Hall
        { x: -160, z: -42, w: 22, h: 8,  d: 32, r: 0 },
        { x: -164, z: 2,   w: 24, h: 9,  d: 30, r: 2 },
        { x: -160, z: 46,  w: 22, h: 7.5,d: 30, r: 3 },
        { x: -164, z: 92,  w: 26, h: 8.5,d: 36, r: 4 }
    ];
    townSpecs.forEach((b, idx) => {
        const bldg = new THREE.Mesh(new THREE.BoxGeometry(b.w, b.h, b.d), idx % 2 === 0 ? creamMat : concreteMat);
        bldg.position.set(b.x, DECK_Y + b.h / 2, b.z);
        bldg.castShadow = true;
        bldg.receiveShadow = true;
        scene.add(bldg);

        const roof = new THREE.Mesh(
            new THREE.BoxGeometry(b.w + 2, 1.2, b.d + 2),
            new THREE.MeshStandardMaterial({ color: townRoofColors[b.r % townRoofColors.length], roughness: 0.6 })
        );
        roof.position.set(b.x, DECK_Y + b.h + 0.6, b.z);
        scene.add(roof);
    });

    // Tall Harbor Sodium Floodlight Masts along the Front Wharf Apron & Parking Lot
    function addHarborLightMast(x, z, armDirX) {
        const mast = new THREE.Group();
        mast.position.set(x, DECK_Y, z);
        const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.3, 14.5, 8), steelMat);
        pole.position.y = 7.25;
        pole.castShadow = true;
        mast.add(pole);

        const arm = new THREE.Mesh(new THREE.BoxGeometry(3.2, 0.22, 0.3), steelMat);
        arm.position.set(1.4 * armDirX, 14.3, 0);
        mast.add(arm);

        const lampHead = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.35, 1.4), new THREE.MeshBasicMaterial({ color: 0xFDE68A }));
        lampHead.position.set(2.6 * armDirX, 14.1, 0);
        mast.add(lampHead);

        if (arguments[3] === true) {
            const pLight = new THREE.PointLight(0xFBBF24, 2.4, 135, 1.3);
            pLight.position.set(3.2 * armDirX, 13.4, 0);
            mast.add(pLight);
            harborFloodLights.push(pLight);
        }

        const sprite = new THREE.Sprite(new THREE.SpriteMaterial({
            map: warmLampGlowTex, color: 0xFDE68A, transparent: true, opacity: 0.72,
            blending: THREE.AdditiveBlending, depthWrite: false
        }));
        sprite.position.set(2.8 * armDirX, 13.9, 0);
        sprite.scale.set(9.2, 9.2, 1);
        mast.add(sprite);
        harborLampSprites.push(sprite);

        scene.add(mast);
    }

    [-92, -46, 0, 46, 98].forEach(zPos => addHarborLightMast(-38.5, zPos, 1, zPos === -46 || zPos === 46));
    [-70, 10, 78].forEach(zPos => addHarborLightMast(-114, zPos, 1, zPos === 10));

    // -------------------------------------------------------------
    // 8. AUTO-SPACED MEDIUM BERTHS + DEDICATED SOUTH BANCA APRON
    // -------------------------------------------------------------
    let numBerths = 13;
    const BERTH_SLOTS = [];
    const bollardMat = new THREE.MeshStandardMaterial({ color: 0x0F172A, metalness: 0.75, roughness: 0.35 });
    const berthDecorGroup = new THREE.Group();
    scene.add(berthDecorGroup);

    function initBerths() {
        while (berthDecorGroup.children.length > 0) berthDecorGroup.remove(berthDecorGroup.children[0]);
        BERTH_SLOTS.length = 0;

        const minZ = -114.0, maxZ = 54.0;
        const spacing = numBerths > 1 ? (maxZ - minZ) / (numBerths - 1) : 0;

        for (let i = 0; i < numBerths; i++) {
            const z = minZ + i * spacing;
            BERTH_SLOTS.push({ id: i + 1, name: 'Berth B' + (i + 1), x: -28.0, dockX: -28.0, z: z, occupiedBy: null });

            const bollard = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.55, 1.3, 8), bollardMat);
            bollard.position.set(-36.0, DECK_Y + 0.6, z);
            berthDecorGroup.add(bollard);

            const pad = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 4.2), new THREE.MeshBasicMaterial({ color: 0xFBBF24 }));
            pad.rotation.x = -Math.PI / 2;
            pad.position.set(-37.8, DECK_Y + 0.06, z);
            berthDecorGroup.add(pad);
        }
    }
    initBerths();

    const BANCA_LANDING_SPOTS = [];
    const bancaPadMat = new THREE.MeshBasicMaterial({ color: 0x38BDF8 });
    for (let i = 0; i < 6; i++) {
        const bz = 90.0 + i * 5.8;
        BANCA_LANDING_SPOTS.push({ x: -29.0, z: bz });
        const bPad = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 2.6), bancaPadMat);
        bPad.rotation.x = -Math.PI / 2;
        bPad.position.set(-37.2, DECK_Y + 0.06, bz);
        scene.add(bPad);
    }

    // --- 8B. CONCRETE CEMENT DIVIDER JETTY (Bulging between Paluto & Pandawan Fish Port) ---
    const JETTY_MIN_X = -35.5, JETTY_MAX_X = -5.5;
    const JETTY_MIN_Z = 64.0,  JETTY_MAX_Z = 73.0;
    const JETTY_CX = (JETTY_MIN_X + JETTY_MAX_X) * 0.5; // -20.5
    const JETTY_CZ = (JETTY_MIN_Z + JETTY_MAX_Z) * 0.5; // 68.5
    const JETTY_LEN = JETTY_MAX_X - JETTY_MIN_X;        // 30.0
    const JETTY_WID = JETTY_MAX_Z - JETTY_MIN_Z;        // 9.0

    const dividerJettyGroup = new THREE.Group();
    scene.add(dividerJettyGroup);

    // Main concrete pier body extending into the harbor flush at DECK_Y = 5.5
    const jettyDeckBody = new THREE.Mesh(
        new THREE.BoxGeometry(JETTY_LEN, DECK_Y + 2.0, JETTY_WID),
        wharfDeckMat
    );
    jettyDeckBody.position.set(JETTY_CX, (DECK_Y - 2.0) * 0.5, JETTY_CZ);
    jettyDeckBody.receiveShadow = true;
    jettyDeckBody.castShadow = true;
    dividerJettyGroup.add(jettyDeckBody);

    // Weathered concrete waterline apron skirt around jetty base
    const jettyWaterlineMat = new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.92 });
    const jettyBaseSkirt = new THREE.Mesh(
        new THREE.BoxGeometry(JETTY_LEN + 0.25, 3.6, JETTY_WID + 0.25),
        jettyWaterlineMat
    );
    jettyBaseSkirt.position.set(JETTY_CX, 0.2, JETTY_CZ);
    dividerJettyGroup.add(jettyBaseSkirt);

    // Raised concrete center divider wall / parapet separating Pandawan & Paluto sides
    const jettyDividerMat = new THREE.MeshStandardMaterial({ color: 0x94A3B8, roughness: 0.85 });
    const dividerWall = new THREE.Mesh(
        new THREE.BoxGeometry(JETTY_LEN - 3.0, 0.95, 0.9),
        jettyDividerMat
    );
    dividerWall.position.set(JETTY_CX - 0.8, DECK_Y + 0.475, JETTY_CZ);
    dividerWall.castShadow = true;
    dividerWall.receiveShadow = true;
    dividerJettyGroup.add(dividerWall);

    const dividerCoping = new THREE.Mesh(
        new THREE.BoxGeometry(JETTY_LEN - 2.6, 0.18, 1.15),
        creamMat
    );
    dividerCoping.position.set(JETTY_CX - 0.8, DECK_Y + 1.0, JETTY_CZ);
    dividerJettyGroup.add(dividerCoping);

    // Yellow safety hazard curbs wrapping North, South, and East tip edges
    for (const jz of [JETTY_MIN_Z + 0.35, JETTY_MAX_Z - 0.35]) {
        const jCurbSide = new THREE.Mesh(new THREE.BoxGeometry(JETTY_LEN, 0.22, 0.7), hazardLipMat);
        jCurbSide.position.set(JETTY_CX, DECK_Y + 0.11, jz);
        dividerJettyGroup.add(jCurbSide);
    }
    const jCurbTip = new THREE.Mesh(new THREE.BoxGeometry(0.75, 0.22, JETTY_WID), hazardLipMat);
    jCurbTip.position.set(JETTY_MAX_X - 0.375, DECK_Y + 0.11, JETTY_CZ);
    dividerJettyGroup.add(jCurbTip);

    // Pilings & rubber fenders flanking both sides and the outer tip
    for (const px of [-29.5, -21.5, -13.5, -6.2]) {
        for (const pz of [JETTY_MIN_Z - 0.35, JETTY_MAX_Z + 0.35]) {
            const jPiling = new THREE.Mesh(pilingGeo, fenderMat);
            jPiling.position.set(px, 2.4, pz);
            dividerJettyGroup.add(jPiling);
        }
    }
    for (const pz of [JETTY_MIN_Z + 1.2, JETTY_CZ, JETTY_MAX_Z - 1.2]) {
        const tipPiling = new THREE.Mesh(pilingGeo, fenderMat);
        tipPiling.position.set(JETTY_MAX_X + 0.35, 2.4, pz);
        dividerJettyGroup.add(tipPiling);
    }

    // Cast-iron mooring bollards along North & South sides of the jetty
    for (const bx of [-27.0, -17.0, -8.5]) {
        for (const bz of [JETTY_MIN_Z + 1.0, JETTY_MAX_Z - 1.0]) {
            const jBollard = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.48, 1.15, 8), bollardMat);
            jBollard.position.set(bx, DECK_Y + 0.55, bz);
            dividerJettyGroup.add(jBollard);
        }
    }

    // Outer jetty tip warning beacon & light post
    const jPole = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.24, 7.2, 8), steelMat);
    jPole.position.set(JETTY_MAX_X - 1.8, DECK_Y + 3.6, JETTY_CZ);
    jPole.castShadow = true;
    dividerJettyGroup.add(jPole);

    const jLampHead = new THREE.Mesh(
        new THREE.CylinderGeometry(0.45, 0.45, 0.6, 10),
        new THREE.MeshBasicMaterial({ color: 0xFDE68A })
    );
    jLampHead.position.set(JETTY_MAX_X - 1.8, DECK_Y + 7.4, JETTY_CZ);
    dividerJettyGroup.add(jLampHead);

    const jBeaconSprite = new THREE.Sprite(new THREE.SpriteMaterial({
        map: warmLampGlowTex, color: 0xFBBF24, transparent: true, opacity: 0.72,
        blending: THREE.AdditiveBlending, depthWrite: false
    }));
    jBeaconSprite.position.set(JETTY_MAX_X - 1.8, DECK_Y + 7.4, JETTY_CZ);
    jBeaconSprite.scale.set(7.5, 7.5, 1);
    dividerJettyGroup.add(jBeaconSprite);
    harborLampSprites.push(jBeaconSprite);

    // -------------------------------------------------------------
    // 9. IALA LATERAL BUOY FAIRWAY
    // -------------------------------------------------------------
    const buoyObjects = [];
    const greenBuoyMat = new THREE.MeshStandardMaterial({ color: 0x10B981, roughness: 0.45 });
    const redBuoyMat = new THREE.MeshStandardMaterial({ color: 0xEF4444, roughness: 0.45 });
    const buoyBodyGeo = new THREE.CylinderGeometry(0.75, 1.35, 3.0, 10);
    const buoyBaseGeo = new THREE.CylinderGeometry(1.65, 1.5, 0.65, 10);
    const buoyLightGeo = new THREE.SphereGeometry(0.42, 8, 8);

    [
        { x: 175, zStarboard: -38, zPort: 38 },
        { x: 115, zStarboard: -32, zPort: 32 },
        { x: 52,  zStarboard: -28, zPort: 28 },
        { x: -4,  zStarboard: -24, zPort: 24 }
    ].forEach(pair => {
        [true, false].forEach(isGreen => {
            const g = new THREE.Group();
            g.position.set(pair.x, 0, isGreen ? pair.zStarboard : pair.zPort);
            const body = new THREE.Mesh(buoyBodyGeo, isGreen ? greenBuoyMat : redBuoyMat);
            body.position.y = 1.5;
            g.add(body);
            const collar = new THREE.Mesh(buoyBaseGeo, isGreen ? greenBuoyMat : redBuoyMat);
            collar.position.y = 0.25;
            g.add(collar);
            const lamp = new THREE.Mesh(buoyLightGeo, new THREE.MeshBasicMaterial({ color: isGreen ? 0x34D399 : 0xF87171 }));
            lamp.position.y = 3.2;
            g.add(lamp);
            const halo = new THREE.Sprite(new THREE.SpriteMaterial({
                map: haloGlowTex, color: isGreen ? 0x34D399 : 0xF87171,
                transparent: true, opacity: 0.75, blending: THREE.AdditiveBlending, depthWrite: false
            }));
            halo.position.y = 3.2;
            halo.scale.set(4.5, 4.5, 1);
            g.add(halo);
            scene.add(g);
            buoyObjects.push({ group: g, halo: halo, phase: Math.random() * Math.PI * 2 });
        });
    });

    // -------------------------------------------------------------
    // 10. HALF-SPACE BOUNDARY CLAMPING (UNCHANGED)
    // -------------------------------------------------------------
    function applyBoundaryClamps(boat) {
        if (boat.isDocked || boat.state === 'Unloading at Wharf' || boat.state === 'unloading_at_wharf') return;
        const R = boat.isSmallBoat ? 2.4 : 4.8;
        if (boat.mesh.position.x < WHARF_FRONT_X + R) {
            boat.mesh.position.x = WHARF_FRONT_X + R;
            boat.heading = Math.PI * 0.5;
            boat.mesh.rotation.y = boat.heading;
            boat.speed = Math.max(1.5, boat.speed * 0.6);
        }
        if (boat.mesh.position.z < NORTH_WALL_Z + R) {
            boat.mesh.position.z = NORTH_WALL_Z + R;
            boat.heading = 0;
            boat.mesh.rotation.y = boat.heading;
            boat.speed = Math.max(1.5, boat.speed * 0.6);
        }
        if (boat.mesh.position.z > SOUTH_WALL_Z - R) {
            boat.mesh.position.z = SOUTH_WALL_Z - R;
            boat.heading = Math.PI;
            boat.mesh.rotation.y = boat.heading;
            boat.speed = Math.max(1.5, boat.speed * 0.6);
        }

        // Solid AABB collision against the Cement Divider Jetty (Z in [64, 73], X in [-35.5, -5.5])
        const bx = boat.mesh.position.x, bz = boat.mesh.position.z;
        const qx = Math.max(JETTY_MIN_X, Math.min(bx, JETTY_MAX_X));
        const qz = Math.max(JETTY_MIN_Z, Math.min(bz, JETTY_MAX_Z));
        const jdx = bx - qx, jdz = bz - qz;
        const jDistSq = jdx * jdx + jdz * jdz;
        if (jDistSq < R * R) {
            if (jDistSq > 0.0001) {
                const jDist = Math.sqrt(jDistSq);
                const nx = jdx / jDist, nz = jdz / jDist;
                boat.mesh.position.x = qx + nx * (R + 0.15);
                boat.mesh.position.z = qz + nz * (R + 0.15);
                boat.heading = Math.atan2(nx, nz);
            } else {
                boat.mesh.position.x = JETTY_MAX_X + R + 0.25;
                boat.heading = Math.PI * 0.5;
            }
            boat.mesh.rotation.y = boat.heading;
            boat.speed = Math.max(1.2, boat.speed * 0.55);
        }
    }

    // -------------------------------------------------------------
    // 11. CURVED 3D PHILIPPINE VESSEL BUILDER (UNCHANGED)
    // -------------------------------------------------------------
    function makeCurvedHullGeometry(halfBeam, bowLen, sternLen, depth, taperStern) {
        const shape = new THREE.Shape();
        shape.moveTo(0, bowLen);
        shape.bezierCurveTo(halfBeam * 0.72, bowLen * 0.62, halfBeam, bowLen * 0.15, halfBeam, -sternLen * 0.45);
        shape.quadraticCurveTo(halfBeam * 0.92, -sternLen, halfBeam * taperStern, -sternLen);
        shape.lineTo(-halfBeam * taperStern, -sternLen);
        shape.quadraticCurveTo(-halfBeam * 0.92, -sternLen, -halfBeam, -sternLen * 0.45);
        shape.bezierCurveTo(-halfBeam, bowLen * 0.15, -halfBeam * 0.72, bowLen * 0.62, 0, bowLen);

        const geo = new THREE.ExtrudeGeometry(shape, {
            depth: depth, bevelEnabled: true, bevelThickness: 0.12, bevelSize: 0.08, bevelSegments: 2
        });
        geo.rotateX(Math.PI / 2);
        geo.translate(0, depth, 0);
        geo.computeVertexNormals();
        return geo;
    }

    const bancaHullGeo = makeCurvedHullGeometry(0.52, 3.1, 2.7, 0.68, 0.25);
    const medLowerGeo  = makeCurvedHullGeometry(1.88, 6.4, 5.4, 0.78, 0.72);
    const medUpperGeo  = makeCurvedHullGeometry(2.02, 6.7, 5.5, 1.15, 0.76);
    const medDeckGeo   = makeCurvedHullGeometry(1.82, 6.2, 5.2, 0.12, 0.74);

    const sharedTireMat     = new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.9 });
    const sharedBambooMat   = new THREE.MeshStandardMaterial({ color: 0xD97706, roughness: 0.65 });
    const sharedMetalMat    = new THREE.MeshStandardMaterial({ color: 0x94A3B8, metalness: 0.65, roughness: 0.35 });
    const sharedAntiFoulMat = new THREE.MeshStandardMaterial({ color: 0x991B1B, roughness: 0.55 });
    const sharedDeckMat     = new THREE.MeshStandardMaterial({ color: 0x475569, roughness: 0.78 });
    const navRedMat         = new THREE.MeshBasicMaterial({ color: 0xFF4444 });
    const navGreenMat       = new THREE.MeshBasicMaterial({ color: 0x22C55E });
    const navWhiteMat       = new THREE.MeshBasicMaterial({ color: 0xFFFBEB });

    const cabinWindowMat = new THREE.MeshStandardMaterial({
        color: 0x0EA5E9, emissive: 0xFBBF24, emissiveIntensity: 0.75, roughness: 0.15, metalness: 0.25
    });
    const squidBulbMat = new THREE.MeshStandardMaterial({
        color: 0xFEF9C3, emissive: 0xFEF08A, emissiveIntensity: 1.4
    });
    nightEmissiveMats.push(cabinWindowMat, squidBulbMat);

    function createVesselMesh(type) {
        const root = new THREE.Group();
        const meshVisualGroup = new THREE.Group();
        meshVisualGroup.name = 'visualGroup';
        root.add(meshVisualGroup);

        if (type === 'Banca') {
            const bancaHullMat = new THREE.MeshStandardMaterial({ color: 0x0284C7, roughness: 0.42 });
            const canopyMat = new THREE.MeshStandardMaterial({ color: 0xF1F5F9, roughness: 0.8, side: THREE.DoubleSide });

            const hull = new THREE.Mesh(bancaHullGeo, bancaHullMat);
            hull.position.y = 0.05;
            hull.castShadow = true;
            meshVisualGroup.add(hull);

            const trim = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.12, 3.2), sharedWhiteMat);
            trim.position.set(0, 0.72, 0.1);
            meshVisualGroup.add(trim);

            const tawidGeo = new THREE.CylinderGeometry(0.045, 0.045, 3.5, 6);
            [0.9, -0.95].forEach(tz => {
                const t = new THREE.Mesh(tawidGeo, sharedBambooMat);
                t.rotation.z = Math.PI / 2;
                t.position.set(0, 0.58, tz);
                meshVisualGroup.add(t);
            });

            const katigGeo = new THREE.CylinderGeometry(0.08, 0.08, 4.9, 8);
            [-1.68, 1.68].forEach(kx => {
                const k = new THREE.Mesh(katigGeo, sharedBambooMat);
                k.rotation.x = Math.PI / 2;
                k.position.set(kx, 0.12, 0);
                meshVisualGroup.add(k);
            });

            const canopy = new THREE.Mesh(new THREE.BoxGeometry(1.05, 0.05, 2.3), canopyMat);
            canopy.position.set(0, 1.32, -0.15);
            meshVisualGroup.add(canopy);

            const crateGroup = new THREE.Group();
            crateGroup.name = 'cargoCrates';
            const tubGeo = new THREE.CylinderGeometry(0.18, 0.15, 0.22, 8);
            const tubMatO = new THREE.MeshStandardMaterial({ color: 0xEA580C, roughness: 0.5 });
            const tubMatB = new THREE.MeshStandardMaterial({ color: 0x2563EB, roughness: 0.5 });
            for (let row = 0; row < 3; row++) {
                for (let col = 0; col < 2; col++) {
                    const tub = new THREE.Mesh(tubGeo, (row + col) % 2 === 0 ? tubMatO : tubMatB);
                    tub.position.set((col - 0.5) * 0.34, 0.72, -0.55 + row * 0.42);
                    crateGroup.add(tub);
                }
            }
            meshVisualGroup.add(crateGroup);

            const bowLamp = new THREE.Mesh(new THREE.SphereGeometry(0.1, 6, 6), navWhiteMat);
            bowLamp.position.set(0, 0.85, 2.4);
            meshVisualGroup.add(bowLamp);
        } else {
            const hullColors = { 'Basnig': 0x0369A1, 'Purse Seiner': 0x047857, 'Ring-Netter': 0xB45309 };
            const upperHullMat = new THREE.MeshStandardMaterial({ color: hullColors[type] || 0x0369A1, roughness: 0.42 });

            const lowerHull = new THREE.Mesh(medLowerGeo, sharedAntiFoulMat);
            lowerHull.castShadow = true;
            meshVisualGroup.add(lowerHull);

            const upperHull = new THREE.Mesh(medUpperGeo, upperHullMat);
            upperHull.position.y = 0.75;
            upperHull.castShadow = true;
            meshVisualGroup.add(upperHull);

            const mainDeck = new THREE.Mesh(medDeckGeo, sharedDeckMat);
            mainDeck.position.y = 1.88;
            meshVisualGroup.add(mainDeck);

            const bridgeLower = new THREE.Mesh(new THREE.BoxGeometry(2.55, 1.4, 3.6), sharedWhiteMat);
            bridgeLower.position.set(0, 2.65, 0.9);
            bridgeLower.castShadow = true;
            meshVisualGroup.add(bridgeLower);

            const bridgeUpper = new THREE.Mesh(new THREE.BoxGeometry(2.25, 1.15, 2.5), sharedWhiteMat);
            bridgeUpper.position.set(0, 3.9, 0.7);
            bridgeUpper.castShadow = true;
            meshVisualGroup.add(bridgeUpper);

            const roofTrim = new THREE.Mesh(new THREE.BoxGeometry(2.55, 0.14, 2.85), upperHullMat);
            roofTrim.position.set(0, 4.52, 0.7);
            meshVisualGroup.add(roofTrim);

            const winFore = new THREE.Mesh(new THREE.PlaneGeometry(1.95, 0.56), cabinWindowMat);
            winFore.position.set(0, 3.98, 1.97);
            meshVisualGroup.add(winFore);

            const winPort = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 0.52), cabinWindowMat);
            winPort.rotation.y = -Math.PI / 2;
            winPort.position.set(-1.14, 3.98, 0.7);
            meshVisualGroup.add(winPort);

            const winStbd = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 0.52), cabinWindowMat);
            winStbd.rotation.y = Math.PI / 2;
            winStbd.position.set(1.14, 3.98, 0.7);
            meshVisualGroup.add(winStbd);

            const portNav = new THREE.Mesh(new THREE.SphereGeometry(0.14, 6, 6), navRedMat);
            portNav.position.set(-1.32, 4.45, 1.5);
            meshVisualGroup.add(portNav);

            const stbdNav = new THREE.Mesh(new THREE.SphereGeometry(0.14, 6, 6), navGreenMat);
            stbdNav.position.set(1.32, 4.45, 1.5);
            meshVisualGroup.add(stbdNav);

            const mastPole = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.14, 5.4, 8), sharedMetalMat);
            mastPole.position.set(0, 5.1, 2.1);
            meshVisualGroup.add(mastPole);

            const mastHeadLight = new THREE.Mesh(new THREE.SphereGeometry(0.16, 6, 6), navWhiteMat);
            mastHeadLight.position.set(0, 7.8, 2.1);
            meshVisualGroup.add(mastHeadLight);

            const boomDerrick = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.08, 5.8, 8), sharedMetalMat);
            boomDerrick.rotation.x = -Math.PI / 3.7;
            boomDerrick.position.set(0, 3.55, -1.1);
            meshVisualGroup.add(boomDerrick);

            const netDrum = new THREE.Mesh(new THREE.CylinderGeometry(0.88, 0.88, 2.5, 12), sharedTireMat);
            netDrum.rotation.z = Math.PI / 2;
            netDrum.position.set(0, 2.45, -4.35);
            meshVisualGroup.add(netDrum);

            const tireGeo = new THREE.TorusGeometry(0.26, 0.1, 6, 10);
            for (const side of [-1, 1]) {
                for (const fz of [-3.0, -0.8, 1.4, 3.4]) {
                    const tire = new THREE.Mesh(tireGeo, sharedTireMat);
                    tire.rotation.y = Math.PI / 2;
                    tire.position.set(side * 2.04, 1.52, fz);
                    meshVisualGroup.add(tire);
                }
            }

            if (type === 'Basnig') {
                const outBoomGeo = new THREE.CylinderGeometry(0.08, 0.09, 9.8, 8);
                for (const side of [-1, 1]) {
                    const boom = new THREE.Mesh(outBoomGeo, sharedBambooMat);
                    boom.rotation.z = -side * (Math.PI / 3.1);
                    boom.position.set(side * 4.1, 3.1, 0.5);
                    meshVisualGroup.add(boom);

                    const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.2, 6, 6), squidBulbMat);
                    bulb.position.set(side * 7.6, 5.2, 0.5);
                    meshVisualGroup.add(bulb);
                }
            }

            const crateGroup = new THREE.Group();
            crateGroup.name = 'cargoCrates';
            const crateBoxGeo = new THREE.BoxGeometry(0.56, 0.42, 0.56);
            const crateMatBlue = new THREE.MeshStandardMaterial({ color: 0x1D4ED8, roughness: 0.5 });
            const crateMatOra = new THREE.MeshStandardMaterial({ color: 0xEA580C, roughness: 0.5 });
            for (let ix = -1; ix <= 1; ix++) {
                for (let iz = -2; iz <= 0; iz++) {
                    const crate = new THREE.Mesh(crateBoxGeo, (ix + iz) % 2 === 0 ? crateMatBlue : crateMatOra);
                    crate.position.set(ix * 0.66, 2.14, iz * 0.66 - 1.6);
                    crateGroup.add(crate);
                }
            }
            meshVisualGroup.add(crateGroup);
        }

        const bowSplash = new THREE.Mesh(
            new THREE.PlaneGeometry(type === 'Banca' ? 2.2 : 5.4, type === 'Banca' ? 2.4 : 5.8),
            new THREE.MeshBasicMaterial({ map: foamRingTex, color: 0xE0F2FE, transparent: true, opacity: 0.0, depthWrite: false, side: THREE.DoubleSide })
        );
        bowSplash.rotation.x = -Math.PI / 2;
        bowSplash.position.set(0, 0.14, type === 'Banca' ? 2.1 : 5.4);
        bowSplash.name = 'bowWake';
        meshVisualGroup.add(bowSplash);

        return root;
    }

    function updateVesselCrateVisuals(boat) {
        const cg = boat.mesh.getObjectByName('cargoCrates');
        if (!cg) return;
        const ratio = boat.maxCargo > 0 ? boat.cargo / boat.maxCargo : 0;
        cg.visible = ratio > 0.04;
        cg.scale.set(1.0, Math.max(0.12, ratio), 1.0);
    }

    function updateBancaCrateVisuals(banca) {
        const cg = banca.mesh.getObjectByName('cargoCrates');
        if (cg) cg.visible = banca.cargo > 0;
    }

    // -------------------------------------------------------------
    // 12. FEATHERED WORLD-SPACE FOAM WAKE POOL
    // -------------------------------------------------------------
    const MAX_WAKE_PARTICLES = 180;
    const wakePool = [];
    const wakePlaneGeo = new THREE.PlaneGeometry(2.6, 2.6);
    wakePlaneGeo.rotateX(-Math.PI / 2);

    for (let i = 0; i < MAX_WAKE_PARTICLES; i++) {
        const pm = new THREE.Mesh(wakePlaneGeo, new THREE.MeshBasicMaterial({
            map: foamRingTex, color: 0xE0F2FE, transparent: true, opacity: 0.0, depthWrite: false, side: THREE.DoubleSide
        }));
        pm.visible = false;
        scene.add(pm);
        wakePool.push({ mesh: pm, active: false, age: 0, maxLife: 2.5, expandRate: 2.2, initAlpha: 0.45, baseScale: 1.0 });
    }
    let wakeIdx = 0;

    function spawnWorldWake(x, z, boatScale, speedRatio, waveY) {
        const p = wakePool[wakeIdx];
        wakeIdx = (wakeIdx + 1) % MAX_WAKE_PARTICLES;
        p.active = true;
        p.age = 0;
        p.baseScale = boatScale;
        p.expandRate = 1.6 + speedRatio * 2.5;
        p.initAlpha = Math.min(0.58, 0.16 + speedRatio * 0.42);
        p.mesh.position.set(x, waveY + 0.12, z);
        p.mesh.rotation.y = Math.random() * Math.PI * 2;
        p.mesh.scale.setScalar(boatScale);
        p.mesh.material.opacity = p.initAlpha;
        p.mesh.visible = true;
    }

    function updateWorldWakeParticles(dt) {
        for (let i = 0; i < MAX_WAKE_PARTICLES; i++) {
            const p = wakePool[i];
            if (!p.active) continue;
            p.age += dt;
            if (p.age >= p.maxLife) {
                p.active = false;
                p.mesh.visible = false;
            } else {
                const progress = p.age / p.maxLife;
                p.mesh.scale.setScalar(p.baseScale + p.age * p.expandRate);
                p.mesh.material.opacity = p.initAlpha * Math.pow(1.0 - progress, 1.35);
            }
        }
    }

    // -------------------------------------------------------------
    // 13. DYNAMIC 24H ATMOSPHERE CONTROLLER
    // -------------------------------------------------------------
    const C_NIGHT_TOP = new THREE.Color(0x040A18), C_NIGHT_HOR = new THREE.Color(0x0F1F38);
    const C_DAWN_TOP  = new THREE.Color(0x162C56), C_DAWN_HOR  = new THREE.Color(0xEA8C55);
    const C_DAY_TOP   = new THREE.Color(0x1D5FB8), C_DAY_HOR   = new THREE.Color(0x9AD1EC);
    const C_DUSK_TOP  = new THREE.Color(0x1B254B), C_DUSK_HOR  = new THREE.Color(0xDF6A4B);
    const C_SUN_WARM  = new THREE.Color(0xFFAE52), C_SUN_DAY   = new THREE.Color(0xFFF7E6);
    const C_WATER_DEEP_N = new THREE.Color(0x041126), C_WATER_DEEP_D = new THREE.Color(0x072B52);
    const C_WATER_SHAL_N = new THREE.Color(0x083444), C_WATER_SHAL_D = new THREE.Color(0x0F7A8A);

    const _atmoSunVec = new THREE.Vector3();
    const _atmoTopCol = new THREE.Color();
    const _atmoHorCol = new THREE.Color();
    const _atmoSunCol = new THREE.Color();

    function updateAtmosphere(hour) {
        const sunAngle = ((hour - 6.0) / 12.0) * Math.PI;
        const elev = Math.sin(sunAngle);
        const azim = Math.cos(sunAngle);

        const sunVec = _atmoSunVec.set(azim * 0.92, Math.max(-0.25, elev * 0.88), -0.36).normalize();
        skyUniforms.uSunDir.value.copy(sunVec);
        waterUniforms.uSunDir.value.copy(sunVec);
        sunLight.position.copy(sunVec).multiplyScalar(280);

        const topCol = _atmoTopCol, horCol = _atmoHorCol, sunCol = _atmoSunCol;
        if (hour >= 4.5 && hour < 7.5) {
            const k = (hour - 4.5) / 3.0;
            if (k < 0.5) { topCol.lerpColors(C_NIGHT_TOP, C_DAWN_TOP, k * 2); horCol.lerpColors(C_NIGHT_HOR, C_DAWN_HOR, k * 2); }
            else { topCol.lerpColors(C_DAWN_TOP, C_DAY_TOP, (k - 0.5) * 2); horCol.lerpColors(C_DAWN_HOR, C_DAY_HOR, (k - 0.5) * 2); }
            sunCol.lerpColors(C_SUN_WARM, C_SUN_DAY, k);
        } else if (hour >= 7.5 && hour < 16.5) {
            topCol.copy(C_DAY_TOP); horCol.copy(C_DAY_HOR); sunCol.copy(C_SUN_DAY);
        } else if (hour >= 16.5 && hour < 19.5) {
            const k = (hour - 16.5) / 3.0;
            if (k < 0.5) { topCol.lerpColors(C_DAY_TOP, C_DUSK_TOP, k * 2); horCol.lerpColors(C_DAY_HOR, C_DUSK_HOR, k * 2); }
            else { topCol.lerpColors(C_DUSK_TOP, C_NIGHT_TOP, (k - 0.5) * 2); horCol.lerpColors(C_DUSK_HOR, C_NIGHT_HOR, (k - 0.5) * 2); }
            sunCol.lerpColors(C_SUN_DAY, C_SUN_WARM, k);
        } else {
            topCol.copy(C_NIGHT_TOP); horCol.copy(C_NIGHT_HOR); sunCol.copy(C_SUN_WARM);
        }

        const dayFactor = THREE.MathUtils.clamp((elev + 0.12) / 0.55, 0.0, 1.0);
        const nightFactor = 1.0 - dayFactor;

        skyUniforms.uTopColor.value.copy(topCol);
        skyUniforms.uHorizonColor.value.copy(horCol);
        skyUniforms.uSunColor.value.copy(sunCol);
        skyUniforms.uStarAlpha.value = THREE.MathUtils.clamp((nightFactor - 0.25) * 1.4, 0.0, 0.9);

        waterUniforms.uSkyTop.value.copy(topCol);
        waterUniforms.uSkyHorizon.value.copy(horCol);
        waterUniforms.uSunColor.value.copy(sunCol);
        waterUniforms.uDeepColor.value.lerpColors(C_WATER_DEEP_N, C_WATER_DEEP_D, dayFactor);
        waterUniforms.uShallowColor.value.lerpColors(C_WATER_SHAL_N, C_WATER_SHAL_D, dayFactor);

        fogColor.copy(horCol).lerp(topCol, 0.25);
        scene.fog.color.copy(fogColor);
        waterUniforms.uFogColor.value.copy(fogColor);

        sunLight.color.copy(sunCol);
        sunLight.intensity = 0.2 + dayFactor * 1.75;
        hemiLight.color.copy(horCol).lerp(C_SUN_DAY, 0.35);
        hemiLight.intensity = 0.42 + dayFactor * 0.65;
        moonFill.intensity = 0.08 + nightFactor * 0.38;

        const lampStrength = THREE.MathUtils.clamp(nightFactor * 1.25 + 0.18, 0.16, 1.0);
        harborFloodLights.forEach(l => { l.intensity = lampStrength * 2.2; });
        harborLampSprites.forEach(s => { s.material.opacity = lampStrength * 0.82; });
        nightEmissiveMats.forEach(m => { m.emissiveIntensity = 0.3 + lampStrength * 1.25; });

        spotLight.intensity = 1.4 + lampStrength * 6.5;
        beamUniforms.uIntensity.value = 0.14 + lampStrength * 0.48;
        lighthouseHalo.material.opacity = 0.35 + lampStrength * 0.65;
        lanternGlassMat.emissiveIntensity = 0.6 + lampStrength * 1.3;
    }

    // -------------------------------------------------------------
    // 14. FLEET DATA, TIDE MATH & KINEMATICS (UNCHANGED)
    // -------------------------------------------------------------
    function computeTide(t) { return 1.35 + 0.75 * Math.cos((t - 6.0) * (Math.PI / 6.0)); }

    let simTime = 5.6;
    let isPlaying = true;
    let timeScale = 1.0;
    let lastTime = performance.now();
    let tideLockActive = true;
    let staggeredScheduleActive = false;
    let totalCratesLanded = 0;
    let completedVesselCount = 0;
    let targetTotalMediumFleet = 12;
    let targetTotalBancas = 8;
    let unloadDurationScale = 3.0;
    const completedWaits = [];
    let elapsedSimHours = 0;
    let cumulativeBerthHours = 0;

    const vessels = [], bancas = [];

    function rollCatchLoad() {
        const r = Math.random();
        let banyeras, durationSec, tier;
        if (r < 0.35) { banyeras = Math.floor(35 + Math.random() * 26); durationSec = 15 + Math.random() * 4; tier = 'Light Catch'; }
        else if (r < 0.75) { banyeras = Math.floor(65 + Math.random() * 46); durationSec = 22 + Math.random() * 5; tier = 'Medium Catch'; }
        else { banyeras = Math.floor(115 + Math.random() * 46); durationSec = 30 + Math.random() * 6; tier = 'Heavy Catch'; }
        durationSec *= (unloadDurationScale / 3.0);
        return { banyeras: banyeras, maxCargo: banyeras, targetSec: durationSec, tier: tier };
    }

    function computeFishingDuration(hour) {
        if (hour >= 4.0 && hour <= 9.5) return 32 + Math.random() * 28;
        if (hour >= 11.0 && hour <= 16.0) return 75 + Math.random() * 60;
        return 48 + Math.random() * 38;
    }

    function initFleet() {
        elapsedSimHours = 0;
        cumulativeBerthHours = 0;
        totalCratesLanded = 0;
        completedVesselCount = 0;
        completedWaits.length = 0;
        vessels.forEach(v => scene.remove(v.mesh));
        vessels.length = 0;
        bancas.forEach(b => scene.remove(b.mesh));
        bancas.length = 0;
        BERTH_SLOTS.forEach(b => { b.occupiedBy = null; });

        const mediumNames = [
            'MV-MercedesQueen', 'MV-SanMiguel', 'MV-BicolExpress', 'MV-DaetStar',
            'MV-NagaPride', 'MV-PandanGem', 'MV-SanRoque', 'MV-BagongSilang',
            'MV-CamNorte', 'MV-PacificDawn', 'MV-Apolonio', 'MV-IslaVerde'
        ];

        const initialArrivingCount = Math.min(2, targetTotalMediumFleet);
        for (let i = 0; i < targetTotalMediumFleet; i++) {
            const vName = mediumNames[i % mediumNames.length] + (i >= mediumNames.length ? '-' + (Math.floor(i / mediumNames.length) + 1) : '');
            const selType = ['Basnig', 'Purse Seiner', 'Ring-Netter'][i % 3];
            const rDraft = selType === 'Basnig' ? (1.9 + (i % 3) * 0.1) : (1.6 + (i % 3) * 0.1);
            const catchData = rollCatchLoad();
            const mesh = createVesselMesh(selType);
            scene.add(mesh);

            const v = {
                id: 'Vessel-' + (i + 1), name: vName, type: selType,
                gt: parseFloat((18 + (i % 5) * 2.5).toFixed(1)), draft: parseFloat(rDraft.toFixed(2)),
                cargo: catchData.banyeras, maxCargo: catchData.maxCargo, targetSec: catchData.targetSec,
                tier: catchData.tier, totalUnloadSec: catchData.targetSec, unloadTimer: catchData.targetSec,
                mesh: mesh, state: 'AT_SEA_FISHING', assignedBerth: null, servicedByBanca: null,
                wait: 0, heading: 0, turnRate: 0, speed: 0, maxSpeed: 14.5, acceleration: 2.4, brakingDistance: 22.0,
                isSmallBoat: false, isDocked: false, bobOffset: Math.random() * Math.PI * 2,
                laneOffset: (Math.random() - 0.5) * 14.0, fishingTimer: 0, departureDelay: 0,
                castOffTargetX: -8, castOffTargetZ: 0, remainingSec: catchData.targetSec,
                baseAnchorHeading: -Math.PI / 2, channelStep: 1, departStep: 1,
                deepSeaTargetX: 290, deepSeaTargetZ: 0, holdX: 115, holdZ: 0, wakeTimer: 0, spawnScale: 1.0,
                countedLanded: false
            };

            if (i < initialArrivingCount) {
                // Start cleanly approaching from outer bay so zero banyeras unload before arrival!
                v.state = 'Arriving';
                v.mesh.visible = true;
                v.mesh.position.set(175 + i * 38, 0, -28 + i * 52);
                v.holdX = 112 + i * 16;
                v.holdZ = -20 + i * 40;
                v.heading = -Math.PI / 2;
                v.mesh.rotation.y = v.heading;
                v.speed = 6.5;
                updateVesselCrateVisuals(v);
            } else {
                v.state = 'AT_SEA_FISHING';
                v.mesh.visible = false;
                v.fishingTimer = (staggeredScheduleActive ? 12.0 : 6.0) + (i - initialArrivingCount) * 11.0;
            }
            vessels.push(v);
        }

        for (let i = 0; i < targetTotalBancas; i++) {
            const bMesh = createVesselMesh('Banca');
            scene.add(bMesh);
            const isTender = (i % 4 < 3);

            const b = {
                id: 'Banca-' + (i + 1), name: (isTender ? 'Tender #' : 'Banca #') + (i + 1),
                type: isTender ? 'Partner Lightering Tender' : 'Independent Fishing Banca',
                role: isTender ? 'tender' : 'independent', gt: 2.4, draft: 0.65,
                mesh: bMesh, state: isTender ? 'patrolling' : 'at_sea_fishing', targetBoat: null,
                landingSlotIdx: i % BANCA_LANDING_SPOTS.length,
                patrolTargetX: 95 + Math.random() * 55, patrolTargetZ: -55 + Math.random() * 110,
                cargo: 0, maxCargo: 40,
                heading: -Math.PI / 2, turnRate: 0, speed: 3.5, maxSpeed: 17.5, acceleration: 3.6, brakingDistance: 12.0,
                isSmallBoat: true, isDocked: false, bobOffset: Math.random() * Math.PI * 2,
                laneOffset: (Math.random() - 0.5) * 8.0, transferTimer: 0, unloadTimer: 0,
                castOffTargetX: -12, castOffTargetZ: 90, seaTimer: 10.0 + i * 8.0, wakeTimer: 0
            };

            if (isTender) {
                b.state = 'patrolling';
                b.mesh.position.set(95 + (i % 3) * 20, 0, -45 + (i % 4) * 30);
                b.mesh.rotation.y = b.heading;
            } else {
                b.state = 'at_sea_fishing';
                b.mesh.visible = false;
                b.seaTimer = 14.0 + i * 7.0;
            }
            updateBancaCrateVisuals(b);
            bancas.push(b);
        }
    }
    initFleet();

    const allCraftCache = [];

    function updateVesselKinematics(boat, targetX, targetZ, dt) {
        if (boat.isDocked) { boat.speed = 0; boat.turnRate = 0; return 0; }
        const dx = targetX - boat.mesh.position.x;
        const dz = targetZ - boat.mesh.position.z;
        const distToTarget = Math.hypot(dx, dz);
        const desiredHeading = Math.atan2(dx, dz);

        const scanRange = 25.0;
        const fwdX = Math.sin(boat.heading), fwdZ = Math.cos(boat.heading);
        let obstacleAhead = false, obstacleDist = 999.0;

        for (let i = 0; i < allCraftCache.length; i++) {
            const other = allCraftCache[i];
            if (other === boat || !other.mesh.visible) continue;
            const ox = other.mesh.position.x - boat.mesh.position.x;
            const oz = other.mesh.position.z - boat.mesh.position.z;
            const oDist = Math.hypot(ox, oz);
            if (oDist < scanRange && oDist > 0.5 && (ox * fwdX + oz * fwdZ) / oDist > 0.52) {
                obstacleAhead = true;
                if (oDist < obstacleDist) obstacleDist = oDist;
            }
        }

        let evasionYaw = 0, throttleScale = 1.0;
        if (obstacleAhead) {
            evasionYaw = 0.62 * Math.min(1.0, (scanRange - obstacleDist) / scanRange);
            if (obstacleDist < 14.5) throttleScale = 0.35;
        }

        let angleError = (desiredHeading + evasionYaw) - boat.heading;
        while (angleError > Math.PI) angleError -= Math.PI * 2;
        while (angleError < -Math.PI) angleError += Math.PI * 2;

        const maxTurnRate = boat.isSmallBoat ? 2.1 : 1.0;
        const turnStep = Math.sign(angleError) * Math.min(Math.abs(angleError), maxTurnRate * dt);
        boat.turnRate = dt > 0.0001 ? turnStep / dt : 0;
        boat.heading += turnStep;
        boat.mesh.rotation.y = boat.heading;

        const turnSlowdown = Math.max(0.32, Math.cos(Math.min(Math.abs(angleError), Math.PI / 2)));
        const arrivalBraking = Math.min(1.0, distToTarget / Math.max(1.0, boat.brakingDistance));
        const targetSpeed = boat.maxSpeed * turnSlowdown * arrivalBraking * throttleScale;
        boat.speed += (targetSpeed - boat.speed) * Math.min(1.0, boat.acceleration * dt);

        boat.mesh.position.x += Math.sin(boat.heading) * boat.speed * dt;
        boat.mesh.position.z += Math.cos(boat.heading) * boat.speed * dt;

        const rA = boat.isSmallBoat ? 2.0 : 4.2;
        for (let i = 0; i < allCraftCache.length; i++) {
            const other = allCraftCache[i];
            if (other === boat || !other.mesh.visible) continue;
            const minSep = rA + (other.isSmallBoat ? 2.0 : 4.2) + 1.8;
            const sdx = boat.mesh.position.x - other.mesh.position.x;
            const sdz = boat.mesh.position.z - other.mesh.position.z;
            const dSq = sdx * sdx + sdz * sdz;
            if (dSq < minSep * minSep && dSq > 0.001) {
                const dist = Math.sqrt(dSq);
                const push = (minSep - dist) * (other.isDocked ? 0.55 : 0.30);
                boat.mesh.position.x += (sdx / dist) * push;
                boat.mesh.position.z += (sdz / dist) * push;
            }
        }
        applyBoundaryClamps(boat);
        return distToTarget;
    }

    function applyWaveBuoyancy(boat, waveTime, tideY, isDocked) {
        const w = sampleWave(boat.mesh.position.x, boat.mesh.position.z, waveTime);
        const damp = isDocked ? 0.42 : THREE.MathUtils.clamp((boat.mesh.position.x + 35.0) / 130.0, 0.38, 1.0);
        boat.mesh.position.y = tideY + w.y * damp;

        const sinH = Math.sin(boat.heading), cosH = Math.cos(boat.heading);
        const slopeFwd = w.dhdx * sinH + w.dhdz * cosH;
        const slopeRight = w.dhdx * cosH - w.dhdz * sinH;
        const speedPitch = isDocked ? 0 : -(boat.speed / boat.maxSpeed) * 0.045;
        const bankRoll = isDocked ? 0 : -THREE.MathUtils.clamp(boat.turnRate * 0.14, -0.22, 0.22);

        boat.mesh.rotation.x = THREE.MathUtils.lerp(boat.mesh.rotation.x, -slopeFwd * 1.45 * damp + speedPitch, 0.14);
        boat.mesh.rotation.z = THREE.MathUtils.lerp(boat.mesh.rotation.z, slopeRight * 1.65 * damp + bankRoll, 0.14);
    }

    // -------------------------------------------------------------
    // 15. MAIN DES SIMULATION LOOP (UNCHANGED)
    // -------------------------------------------------------------
    function updateSimulation(deltaHours, stepDt, waveTime) {
        simTime = (simTime + deltaHours) % 24.0;
        const tide = computeTide(simTime);
        const tideOffsetY = (tide - 1.35) * 0.65;
        waterUniforms.uTideY.value = tideOffsetY;
        updateAtmosphere(simTime);

        allCraftCache.length = 0;
        for (let i = 0; i < vessels.length; i++) allCraftCache.push(vessels[i]);
        for (let i = 0; i < bancas.length; i++) allCraftCache.push(bancas[i]);

        const clockH = Math.floor(simTime);
        const clockM = Math.floor((simTime - clockH) * 60);
        const ampm = clockH >= 12 ? 'PM' : 'AM';
        const displayH = clockH % 12 === 0 ? 12 : clockH % 12;
        document.getElementById('hud-clock').textContent =
            String(displayH).padStart(2, '0') + ':' + String(clockM).padStart(2, '0') + ' ' + ampm;

        document.getElementById('surge-indicator').style.display = (simTime >= 3.0 && simTime <= 7.5) ? 'inline-flex' : 'none';

        const tideInd = document.getElementById('tide-indicator');
        const tideText = document.getElementById('tide-text');
        const tideDetail = document.getElementById('tide-detail');
        if (tide >= 1.6 || !tideLockActive) {
            tideInd.className = 'tide-readout';
            tideText.textContent = 'High Tide +' + tide.toFixed(2) + 'm';
            tideDetail.textContent = '· Open';
        } else {
            tideInd.className = 'tide-readout low';
            tideText.textContent = 'Low Tide +' + tide.toFixed(2) + 'm';
            tideDetail.textContent = '· >1.8m Lock';
        }

        let atSeaCount = 0;
        vessels.forEach(v => {
            if (v.state === 'AT_SEA_FISHING') {
                atSeaCount++;
                v.fishingTimer -= stepDt;
                if (v.fishingTimer <= 0) {
                    const rushHour = (simTime >= 3.5 && simTime <= 8.5);
                    const spawnProb = staggeredScheduleActive ? 0.65 : (rushHour ? 0.88 : 0.48);
                    if (Math.random() < spawnProb) {
                        const catchData = rollCatchLoad();
                        v.cargo = catchData.banyeras; v.maxCargo = catchData.maxCargo;
                        v.targetSec = catchData.targetSec; v.tier = catchData.tier;
                        v.totalUnloadSec = catchData.targetSec; v.unloadTimer = catchData.targetSec;
                        v.remainingSec = catchData.targetSec; v.isDocked = false;
                        v.spawnScale = 0.05; v.mesh.scale.setScalar(0.05);
                        v.mesh.position.set(248, 0, -95 + Math.random() * 190);
                        v.heading = -Math.PI / 2; v.mesh.rotation.y = v.heading; v.mesh.visible = true;
                        v.holdX = 108 + Math.random() * 42; v.holdZ = -65 + Math.random() * 130;
                        v.wait = 0;
                        v.countedLanded = false;
                        v.state = 'Arriving';
                        updateVesselCrateVisuals(v);
                    } else {
                        v.fishingTimer = 24 + Math.random() * 28;
                    }
                }
            }
        });

        let waitingCount = 0, occupiedCount = 0;

        vessels.forEach(v => {
            if (!v.mesh.visible) return;
            if (v.spawnScale < 1.0) {
                v.spawnScale = Math.min(1.0, v.spawnScale + stepDt * 0.7);
                v.mesh.scale.setScalar(v.spawnScale);
            }
            applyWaveBuoyancy(v, waveTime, tideOffsetY, v.isDocked);

            const bowWake = v.mesh.getObjectByName('bowWake');
            if (bowWake) bowWake.material.opacity = THREE.MathUtils.lerp(bowWake.material.opacity, Math.min(0.6, (Math.abs(v.speed) / v.maxSpeed) * 0.6), 0.14);

            if (Math.abs(v.speed) > 1.2) {
                v.wakeTimer += stepDt;
                if (v.wakeTimer > 0.11) {
                    v.wakeTimer = 0;
                    spawnWorldWake(v.mesh.position.x - Math.sin(v.heading) * 5.6, v.mesh.position.z - Math.cos(v.heading) * 5.6, 1.5, Math.min(1.0, Math.abs(v.speed) / v.maxSpeed), v.mesh.position.y);
                }
            }

            if (v.state === 'Arriving') {
                if (updateVesselKinematics(v, v.holdX, v.holdZ + v.laneOffset, stepDt) < 7.0) {
                    const freeBerth = BERTH_SLOTS.find(b => b.occupiedBy === null);
                    const canPassTide = !tideLockActive || tide >= 1.6 || v.draft <= 1.8;
                    const dispatchProb = staggeredScheduleActive ? 0.88 : 0.62;
                    if (freeBerth && canPassTide && Math.random() < dispatchProb) {
                        completedWaits.push(v.wait);
                        if (completedWaits.length > 60) completedWaits.shift();
                        freeBerth.occupiedBy = v.name; v.assignedBerth = freeBerth; v.state = 'Navigating Channel'; v.channelStep = 1;
                    } else {
                        v.state = 'Waiting at Anchorage'; v.baseAnchorHeading = -Math.PI / 2 + (Math.random() - 0.5) * 0.4; v.speed = 0;
                    }
                }
            } else if (v.state === 'Waiting at Anchorage') {
                waitingCount++; v.wait += deltaHours; v.speed = 0; v.turnRate = 0;
                v.heading = v.baseAnchorHeading + Math.sin(waveTime * 0.45 + v.bobOffset) * 0.12;
                v.mesh.rotation.y = v.heading;

                if (v.cargo <= 0) {
                    completedWaits.push(v.wait);
                    if (completedWaits.length > 60) completedWaits.shift();
                    if (!v.countedLanded) { v.countedLanded = true; completedVesselCount++; }
                    if (v.assignedBerth) { v.assignedBerth.occupiedBy = null; v.assignedBerth = null; }
                    v.state = 'Departing'; v.departStep = 2; v.deepSeaTargetX = 290; v.deepSeaTargetZ = -115 + Math.random() * 230;
                } else if (!v.servicedByBanca) {
                    const canPassTide = !tideLockActive || tide >= 1.6 || v.draft <= 1.8;
                    const freeBerth = BERTH_SLOTS.find(b => b.occupiedBy === null);
                    if (canPassTide && freeBerth && Math.random() < (staggeredScheduleActive ? 0.06 : 0.025)) {
                        completedWaits.push(v.wait);
                        if (completedWaits.length > 60) completedWaits.shift();
                        freeBerth.occupiedBy = v.name; v.assignedBerth = freeBerth; v.state = 'Navigating Channel'; v.channelStep = 1;
                    }
                }
            } else if (v.state === 'Navigating Channel') {
                if (v.channelStep === 1) {
                    if (updateVesselKinematics(v, 110, (v.assignedBerth.z * 0.25) + (v.laneOffset * 0.3), stepDt) < 13.0) v.channelStep = 2;
                } else if (v.channelStep === 2) {
                    if (updateVesselKinematics(v, 2.0, v.assignedBerth.z + (v.laneOffset * 0.15), stepDt) < 9.0) v.channelStep = 3;
                } else if (updateVesselKinematics(v, v.assignedBerth.dockX, v.assignedBerth.z, stepDt) < 3.0) {
                    v.mesh.position.x = v.assignedBerth.dockX; v.mesh.position.z = v.assignedBerth.z;
                    v.heading = 0; v.mesh.rotation.y = 0; v.speed = 0; v.turnRate = 0;
                    v.isDocked = true; v.state = 'Unloading at Wharf';
                    v.totalUnloadSec = v.targetSec; v.unloadTimer = v.targetSec; v.departureDelay = 1.2 + Math.random() * 2.2;
                }
            } else if (v.state === 'Unloading at Wharf') {
                occupiedCount++; v.isDocked = true; v.speed = 0; v.heading = 0; v.mesh.rotation.y = 0;
                v.mesh.position.x = v.assignedBerth.dockX; v.mesh.position.z = v.assignedBerth.z;

                v.unloadTimer -= stepDt;
                const progress = Math.min(1.0, Math.max(0, 1.0 - (v.unloadTimer / Math.max(0.1, v.totalUnloadSec))));
                const prevCargo = v.cargo;
                v.cargo = Math.max(0, Math.round(v.maxCargo * (1.0 - progress)));
                totalCratesLanded += Math.max(0, prevCargo - v.cargo);
                v.remainingSec = Math.max(0, v.unloadTimer);
                updateVesselCrateVisuals(v);

                if (v.unloadTimer <= 0) {
                    v.departureDelay -= stepDt;
                    if (v.departureDelay <= 0) {
                        if (!v.countedLanded) { v.countedLanded = true; completedVesselCount++; }
                        const berthZ = v.assignedBerth ? v.assignedBerth.z : v.mesh.position.z;
                        if (v.assignedBerth) { v.assignedBerth.occupiedBy = null; v.assignedBerth = null; }
                        v.isDocked = false; v.heading = 0.65; v.mesh.rotation.y = v.heading;
                        v.castOffTargetX = 4; v.castOffTargetZ = THREE.MathUtils.clamp(berthZ + 12, -95, 50);
                        v.state = 'Casting Off';
                    }
                }
            } else if (v.state === 'Casting Off') {
                if (updateVesselKinematics(v, v.castOffTargetX, v.castOffTargetZ, stepDt) < 7.0 || v.mesh.position.x >= -8) {
                    v.state = 'Departing'; v.departStep = 1; v.deepSeaTargetX = 290; v.deepSeaTargetZ = -115 + Math.random() * 230;
                }
            } else if (v.state === 'Departing') {
                if (v.departStep === 1) {
                    if (updateVesselKinematics(v, 52, (v.mesh.position.z * 0.45) + v.laneOffset, stepDt) < 13.0) v.departStep = 2;
                } else if (v.departStep === 2) {
                    if (updateVesselKinematics(v, 175, 8 + v.laneOffset, stepDt) < 16.0) v.departStep = 3;
                } else {
                    updateVesselKinematics(v, v.deepSeaTargetX, v.deepSeaTargetZ, stepDt);
                    if (v.mesh.position.x >= 245) {
                        v.mesh.visible = false; v.state = 'AT_SEA_FISHING'; v.speed = 0; v.fishingTimer = computeFishingDuration(simTime);
                    }
                }
            }
        });

        let activeBancas = 0;
        bancas.forEach(b => {
            if (!b.mesh.visible && b.state !== 'at_sea_fishing') return;
            if (b.mesh.visible) {
                applyWaveBuoyancy(b, waveTime, tideOffsetY, b.isDocked);
                const bowWake = b.mesh.getObjectByName('bowWake');
                if (bowWake) bowWake.material.opacity = THREE.MathUtils.lerp(bowWake.material.opacity, Math.min(0.5, (Math.abs(b.speed) / b.maxSpeed) * 0.5), 0.16);
                if (Math.abs(b.speed) > 1.2) {
                    b.wakeTimer += stepDt;
                    if (b.wakeTimer > 0.13) {
                        b.wakeTimer = 0;
                        spawnWorldWake(b.mesh.position.x - Math.sin(b.heading) * 2.5, b.mesh.position.z - Math.cos(b.heading) * 2.5, 0.72, Math.min(1.0, Math.abs(b.speed) / b.maxSpeed), b.mesh.position.y);
                    }
                }
            }

            if (b.role === 'tender') {
                if (b.state === 'patrolling') {
                    if (updateVesselKinematics(b, b.patrolTargetX, b.patrolTargetZ, stepDt) < 8.0) {
                        b.patrolTargetX = 95 + Math.random() * 55; b.patrolTargetZ = -55 + Math.random() * 110;
                    }
                    const targetMB = vessels.find(v => v.mesh.visible && v.state === 'Waiting at Anchorage' && v.cargo > 0 && !v.servicedByBanca);
                    if (targetMB) { targetMB.servicedByBanca = b.id; b.targetBoat = targetMB; b.state = 'to_anchorage'; }
                } else if (b.state === 'to_anchorage') {
                    activeBancas++;
                    if (!b.targetBoat || b.targetBoat.cargo <= 0 || !b.targetBoat.mesh.visible) { b.state = 'patrolling'; b.targetBoat = null; return; }
                    if (updateVesselKinematics(b, b.targetBoat.mesh.position.x - 4.8, b.targetBoat.mesh.position.z, stepDt) < 4.0) {
                        b.state = 'transferring'; b.transferTimer = 6.0 + Math.random() * 3.0; b.speed = 0;
                    }
                } else if (b.state === 'transferring') {
                    activeBancas++; b.speed = 0; b.transferTimer -= stepDt;
                    if (b.transferTimer <= 0) {
                        const take = Math.min(b.maxCargo, b.targetBoat ? b.targetBoat.cargo : 0);
                        b.cargo = take;
                        if (b.targetBoat) {
                            b.targetBoat.cargo -= take; b.targetBoat.servicedByBanca = null; updateVesselCrateVisuals(b.targetBoat);
                            if (b.targetBoat.cargo <= 0) {
                                if (!b.targetBoat.countedLanded) { b.targetBoat.countedLanded = true; completedVesselCount++; }
                                b.targetBoat.state = 'Departing'; b.targetBoat.departStep = 2;
                                b.targetBoat.deepSeaTargetX = 290; b.targetBoat.deepSeaTargetZ = -115 + Math.random() * 230;
                            }
                        }
                        updateBancaCrateVisuals(b); b.targetBoat = null; b.state = 'to_wharf';
                    }
                } else if (b.state === 'to_wharf') {
                    activeBancas++;
                    const landing = BANCA_LANDING_SPOTS[b.landingSlotIdx % BANCA_LANDING_SPOTS.length];
                    const routeAroundJetty = (b.mesh.position.x < -1.0 && b.mesh.position.z < 76.0);
                    const tx = routeAroundJetty ? 3.0 : landing.x;
                    const tz = routeAroundJetty ? 82.0 : landing.z;
                    if (updateVesselKinematics(b, tx, tz, stepDt) < 3.2 && !routeAroundJetty) {
                        b.mesh.position.x = landing.x; b.mesh.position.z = landing.z; b.heading = 0; b.mesh.rotation.y = 0;
                        b.speed = 0; b.isDocked = true; b.state = 'unloading_at_wharf'; b.unloadTimer = 7.5 + Math.random() * 3.5;
                    }
                } else if (b.state === 'unloading_at_wharf') {
                    activeBancas++; b.isDocked = true; b.speed = 0; b.unloadTimer -= stepDt;
                    if (b.unloadTimer <= 0) {
                        totalCratesLanded += b.cargo; b.cargo = 0; updateBancaCrateVisuals(b);
                        b.isDocked = false; b.heading = 0.85; b.mesh.rotation.y = b.heading;
                        b.castOffTargetX = 2.0; b.castOffTargetZ = Math.max(82.0, b.mesh.position.z - 4); b.state = 'casting_off';
                    }
                } else if (b.state === 'casting_off') {
                    activeBancas++;
                    if (updateVesselKinematics(b, b.castOffTargetX, b.castOffTargetZ, stepDt) < 6.0 || b.mesh.position.x >= -10) {
                        b.state = 'patrolling'; b.patrolTargetX = 95 + Math.random() * 55; b.patrolTargetZ = -55 + Math.random() * 110;
                    }
                }
            } else {
                if (b.state === 'to_wharf') {
                    activeBancas++;
                    const landing = BANCA_LANDING_SPOTS[b.landingSlotIdx % BANCA_LANDING_SPOTS.length];
                    const routeAroundJetty = (b.mesh.position.x < -1.0 && b.mesh.position.z < 76.0);
                    const tx = routeAroundJetty ? 3.0 : landing.x;
                    const tz = routeAroundJetty ? 82.0 : landing.z;
                    if (updateVesselKinematics(b, tx, tz, stepDt) < 3.2 && !routeAroundJetty) {
                        b.mesh.position.x = landing.x; b.mesh.position.z = landing.z; b.heading = 0; b.mesh.rotation.y = 0;
                        b.speed = 0; b.isDocked = true; b.state = 'unloading_at_wharf'; b.unloadTimer = 9.0 + Math.random() * 4.0;
                    }
                } else if (b.state === 'unloading_at_wharf') {
                    activeBancas++; b.isDocked = true; b.speed = 0; b.unloadTimer -= stepDt;
                    if (b.unloadTimer <= 0) {
                        totalCratesLanded += b.cargo; b.cargo = 0; updateBancaCrateVisuals(b);
                        completedVesselCount++;
                        b.isDocked = false; b.heading = 0.85; b.mesh.rotation.y = b.heading;
                        b.castOffTargetX = 2.0; b.castOffTargetZ = Math.max(82.0, b.mesh.position.z - 4); b.state = 'casting_off';
                    }
                } else if (b.state === 'casting_off') {
                    activeBancas++;
                    if (updateVesselKinematics(b, b.castOffTargetX, b.castOffTargetZ, stepDt) < 6.0 || b.mesh.position.x >= -10) {
                        b.state = 'to_sea'; b.patrolTargetX = 250; b.patrolTargetZ = -75 + Math.random() * 150;
                    }
                } else if (b.state === 'to_sea') {
                    activeBancas++;
                    if (updateVesselKinematics(b, b.patrolTargetX, b.patrolTargetZ, stepDt) < 10 || b.mesh.position.x >= 238) {
                        b.state = 'at_sea_fishing'; b.seaTimer = 18.0 + Math.random() * 22.0; b.mesh.visible = false;
                    }
                } else if (b.state === 'at_sea_fishing') {
                    b.seaTimer -= stepDt;
                    if (b.seaTimer <= 0) {
                        b.cargo = Math.floor(15 + Math.random() * 20); updateBancaCrateVisuals(b);
                        b.mesh.position.set(238, 0, -65 + Math.random() * 130); b.heading = -Math.PI / 2; b.mesh.rotation.y = b.heading;
                        b.mesh.visible = true; b.state = 'to_wharf';
                    }
                }
            }
        });

        for (let i = 0; i < buoyObjects.length; i++) {
            const bo = buoyObjects[i];
            const bw = sampleWave(bo.group.position.x, bo.group.position.z, waveTime);
            bo.group.position.y = tideOffsetY + bw.y * 0.75;
            bo.group.rotation.z = bw.dhdx * 1.6;
            bo.group.rotation.x = -bw.dhdz * 1.6;
            bo.halo.material.opacity = 0.45 + 0.45 * Math.sin(waveTime * 2.6 + bo.phase);
        }

        elapsedSimHours += deltaHours;
        cumulativeBerthHours += occupiedCount * deltaHours;
        let waitSum = 0;
        for (let i = 0; i < completedWaits.length; i++) waitSum += completedWaits[i];
        let liveAnchorSum = 0;
        vessels.forEach(v => { if (v.state === 'Waiting at Anchorage') liveAnchorSum += v.wait; });
        const denomWait = completedWaits.length + waitingCount;
        const meanWaitNum = denomWait > 0 ? (waitSum + liveAnchorSum) / denomWait : 0.0;
        const waitVal = meanWaitNum.toFixed(2);
        const utilVal = ((occupiedCount / numBerths) * 100).toFixed(1);
        const avgUtilVal = elapsedSimHours > 0.05 ? ((cumulativeBerthHours / (numBerths * elapsedSimHours)) * 100).toFixed(1) : utilVal;
        const cratesStr = Math.round(totalCratesLanded).toLocaleString();
        const throughputRate = elapsedSimHours > 0.05 ? (completedVesselCount / elapsedSimHours).toFixed(2) : '0.00';

        document.getElementById('kpi-queue-count').textContent = waitingCount;
        document.getElementById('kpi-wait-time').textContent = waitVal;
        document.getElementById('kpi-berth-util').textContent = utilVal;
        document.getElementById('kpi-berth-occ').textContent = occupiedCount;
        document.getElementById('kpi-berth-total').textContent = numBerths;
        document.getElementById('kpi-at-sea-count').textContent = atSeaCount;
        document.getElementById('kpi-bancas-active').textContent = activeBancas;
        document.getElementById('kpi-bancas-moored').textContent = Math.max(0, bancas.length - activeBancas);
        document.getElementById('kpi-boats-landed').textContent = completedVesselCount;
        document.getElementById('kpi-crates-count').textContent = cratesStr;
        document.getElementById('kpi-throughput-rate').textContent = throughputRate;

        document.getElementById('live-wait').textContent = waitVal + ' hrs';
        document.getElementById('live-util').textContent = avgUtilVal + '%';
        document.getElementById('live-boats-landed').textContent = completedVesselCount + ' craft';
        document.getElementById('live-crates').textContent = cratesStr;
    }

    updateAtmosphere(simTime);


    // -------------------------------------------------------------
    // 7F. POLISHED PORT ARCHITECTURE, INTERACTIVE NPCS & SMOOTH TRAFFIC
    //     - Zero-clipping waypoint pathing + smooth damped heading turns
    //     - Boat-to-Market Porters with smooth tub-lifting choreography
    //     - Market Sellers & Buyers: mutual facing, swaying hanging scale,
    //       bag/bucket handover + transaction pulse cue, walk to Cars/Motos/
    //       TODA Tricycles (or Palutuan to get fish grilled!)
    //     - Live Visitor Vehicles with seated drivers riding & dismounting
    //     - Palutuan Grill Cook + Waiter carrying grilled fish platter
    // -------------------------------------------------------------
    (function initLivingPortInteractive() {
        const DECK = DECK_Y;
        const PAV_Y = DECK + 0.65;

        const darkMetalMat = new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.42, metalness: 0.68 });
        const roofRibMat   = new THREE.MeshStandardMaterial({ color: 0x163D72, roughness: 0.42, metalness: 0.42 });
        const tileMat      = new THREE.MeshStandardMaterial({ color: 0xE2E8F0, roughness: 0.30 });
        const wetApronMat  = new THREE.MeshStandardMaterial({ color: 0x3F4D5E, roughness: 0.34, metalness: 0.18 });
        const sidewalkMat  = new THREE.MeshStandardMaterial({ color: 0x738294, roughness: 0.82 });
        const palletMat    = new THREE.MeshStandardMaterial({ color: 0x855E42, roughness: 0.90 });
        const bootMat      = new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.85 });
        const apronWhite   = new THREE.MeshStandardMaterial({ color: 0xF8FAFC, roughness: 0.72 });
        const apronBlue    = new THREE.MeshStandardMaterial({ color: 0x0284C7, roughness: 0.70 });
        const capMat       = new THREE.MeshStandardMaterial({ color: 0x1E293B, roughness: 0.80 });
        const bagWhiteMat  = new THREE.MeshStandardMaterial({ color: 0xF1F5F9, roughness: 0.55 });
        const bagRedMat    = new THREE.MeshStandardMaterial({ color: 0xEF4444, roughness: 0.55 });
        const festoonBulb  = new THREE.MeshStandardMaterial({ color: 0xFFFBEB, emissive: 0xFBBF24, emissiveIntensity: 1.5 });
        const townWinGlow  = new THREE.MeshStandardMaterial({ color: 0x1E293B, emissive: 0xFBBF24, emissiveIntensity: 0.65, roughness: 0.25 });
        nightEmissiveMats.push(festoonBulb, townWinGlow);

        const polishGroup = new THREE.Group();
        scene.add(polishGroup);

        // --- A. PANDAWAN PAVILION & HARBOR ARCHITECTURAL POLISH ---
        const wetApron = new THREE.Mesh(new THREE.PlaneGeometry(11.0, 256), wetApronMat);
        wetApron.rotation.x = -Math.PI / 2;
        wetApron.position.set(-41.2, DECK + 0.03, 0);
        wetApron.receiveShadow = true;
        polishGroup.add(wetApron);

        const pavStep = new THREE.Mesh(new THREE.BoxGeometry(25.6, 0.28, 149.6), sidewalkMat);
        pavStep.position.set(-59, DECK + 0.14, -16);
        pavStep.receiveShadow = true;
        polishGroup.add(pavStep);

        for (const dx of [-67.8, -49.8]) {
            const drain = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.04, 142), darkMetalMat);
            drain.position.set(dx, PAV_Y + 0.02, -16);
            polishGroup.add(drain);
        }

        const plinthGeo = new THREE.BoxGeometry(1.32, 0.42, 1.32);
        const capGeo    = new THREE.BoxGeometry(1.18, 0.26, 1.18);
        const pipeGeo   = new THREE.CylinderGeometry(0.11, 0.11, 7.2, 6);
        for (let cz = -70; cz <= 70; cz += 14) {
            for (const cx of [-11.0, 11.0]) {
                const pl = new THREE.Mesh(plinthGeo, concreteMat);
                pl.position.set(-59 + cx, PAV_Y + 0.21, -16 + cz);
                polishGroup.add(pl);
                const cp = new THREE.Mesh(capGeo, creamMat);
                cp.position.set(-59 + cx, DECK + 7.36, -16 + cz);
                polishGroup.add(cp);
                if (cz % 28 === 0) {
                    const pipe = new THREE.Mesh(pipeGeo, darkMetalMat);
                    pipe.position.set(-59 + cx + (cx > 0 ? 0.56 : -0.56), DECK + 4.1, -16 + cz);
                    polishGroup.add(pipe);
                }
            }
            const kp = new THREE.Mesh(new THREE.BoxGeometry(0.28, 2.9, 0.28), timberMat);
            kp.position.set(-59, DECK + 9.1, -16 + cz);
            polishGroup.add(kp);
        }

        const ridgeCap = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.42, 152.5), steelMat);
        ridgeCap.position.set(-59, DECK + 11.30, -16);
        polishGroup.add(ridgeCap);

        const ribGeo = new THREE.BoxGeometry(14.7, 0.14, 0.26);
        for (let rz = -86; rz <= 54; rz += 7) {
            const ribL = new THREE.Mesh(ribGeo, roofRibMat);
            ribL.position.set(-65.6, DECK + 9.74, rz); ribL.rotation.z = 0.24; polishGroup.add(ribL);
            const ribR = new THREE.Mesh(ribGeo, roofRibMat);
            ribR.position.set(-52.4, DECK + 9.74, rz); ribR.rotation.z = -0.24; polishGroup.add(ribR);
        }

        [-64, -32, 0, 32].forEach(vz => {
            const vent = new THREE.Mesh(new THREE.CylinderGeometry(0.65, 0.72, 0.88, 10), steelMat);
            vent.position.set(-59, DECK + 11.78, vz); polishGroup.add(vent);
        });

        for (const side of [-1, 1]) {
            const gutter = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.26, 152.2), steelMat);
            gutter.position.set(-59 + side * 13.85, DECK + 7.55, -16); polishGroup.add(gutter);
        }

        [
            { z: -56, t: 'BULUNGAN AUCTION',   s: 'WHOLESALE TRADING' },
            { z: -16, t: 'FRESH CATCH STALLS', s: 'RETAIL & WEIGHING' },
            { z: 24,  t: 'ICE & PACKING BAY',  s: 'BANYERA DISPATCH' }
        ].forEach(bn => {
            const tex = createSignTexture(bn.t, bn.s, '#0F172A', '#38BDF8', '#F8FAFC');
            const mesh = new THREE.Mesh(new THREE.PlaneGeometry(6.8, 1.45), new THREE.MeshBasicMaterial({ map: tex, side: THREE.DoubleSide }));
            mesh.position.set(-59, DECK + 6.75, bn.z); polishGroup.add(mesh);
        });

        // Cashier Booth Awnings, Glowing Windows & Ledges
        [-48, -6, 36].forEach(bz => {
            const wz = -16 + bz;
            const ledge = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.14, 3.4), tileMat);
            ledge.position.set(-61.2, PAV_Y + 1.54, wz); polishGroup.add(ledge);
            const winG = new THREE.Mesh(new THREE.PlaneGeometry(2.7, 0.92), townWinGlow);
            winG.rotation.y = Math.PI / 2; winG.position.set(-61.22, PAV_Y + 2.35, wz); polishGroup.add(winG);
            const awn = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.10, 3.8), marketRoofMat);
            awn.position.set(-60.85, PAV_Y + 3.05, wz); awn.rotation.z = -0.35; polishGroup.add(awn);
        });

        // Tiled Table Tops, Wooden Pallets & Fish-Washing Sinks
        for (let iz = -62; iz <= 62; iz += 11) {
            const wz = -16 + iz;
            const topTile = new THREE.Mesh(new THREE.BoxGeometry(2.3, 0.08, 5.3), tileMat);
            topTile.position.set(-55.5, PAV_Y + 0.96, wz); polishGroup.add(topTile);
            const pallet = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.14, 3.4), palletMat);
            pallet.position.set(-57.8, PAV_Y + 0.07, wz - 0.6); polishGroup.add(pallet);
            // Stacked blue fish crates on market pallets inside Pandawan Pavilion
            const palletCrates = createFishCrateStack(2, 2, (Math.abs(iz) % 22 === 0) ? 2 : 1, 0.95);
            palletCrates.position.set(-57.8, PAV_Y + 0.14, wz - 0.6);
            polishGroup.add(palletCrates);
        }

        // Wheeled Fish Crate Pushcarts (Kariton) staged along Pandawan wharf-side apron
        [-45, 18].forEach(cz => {
            const cart = new THREE.Group();
            cart.position.set(-46.8, DECK, cz);
            const cDeck = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.12, 2.2), timberMat);
            cDeck.position.y = 0.38; cart.add(cDeck);
            const cHandle = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.08, 0.08), steelMat);
            cHandle.position.set(0, 1.05, 1.05); cart.add(cHandle);
            const cPile = createFishCrateStack(1, 2, 2, 0.92);
            cPile.position.set(0, 0.44, -0.1); cart.add(cPile);
            for (const wx of [-0.65, 0.65]) {
                for (const wz of [-0.75, 0.75]) {
                    const cw = new THREE.Mesh(new THREE.CylinderGeometry(0.20, 0.20, 0.12, 8), wheelMat);
                    cw.rotation.z = Math.PI / 2; cw.position.set(wx, 0.20, wz); cart.add(cw);
                }
            }
            polishGroup.add(cart);
        });
        [-82, 46].forEach(sz => {
            const sink = new THREE.Mesh(new THREE.BoxGeometry(4.4, 1.1, 1.8), tileMat);
            sink.position.set(-64.5, PAV_Y + 0.55, sz); polishGroup.add(sink);
            const waterTop = new THREE.Mesh(new THREE.PlaneGeometry(3.8, 1.2), new THREE.MeshStandardMaterial({ color: 0x0EA5E9, roughness: 0.1 }));
            waterTop.rotation.x = -Math.PI / 2; waterTop.position.set(-64.5, PAV_Y + 1.11, sz); polishGroup.add(waterTop);
        });

        // Warm Festoon String Lights strictly mounted along the Palutuan sea-side beam (zero floating!)
        for (let fz = 82; fz <= 110; fz += 4.0) {
            const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.16, 6, 6), festoonBulb);
            bulb.position.set(-48.5, DECK + 5.15, fz);
            polishGroup.add(bulb);
        }

        // Crosswalks, Speed Bumps & Town Building Windows
        [-96, 96].forEach(gz => {
            for (let cz = -5.0; cz <= 5.0; cz += 2.0) {
                const stripe = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 0.85), lineWhiteMat);
                stripe.rotation.x = -Math.PI / 2; stripe.position.set(-114.5, DECK + 0.08, gz + cz); polishGroup.add(stripe);
            }
            const bump = new THREE.Mesh(new THREE.BoxGeometry(0.75, 0.18, 13.0), lineYellowMat);
            bump.position.set(-111.0, DECK + 0.09, gz); polishGroup.add(bump);
        });

        [
            { x: -147.8, z: -92, d: 34 }, { x: -148.8, z: -42, d: 28 },
            { x: -151.8, z: 2,   d: 26 }, { x: -148.8, z: 46,  d: 26 }, { x: -150.8, z: 92, d: 32 }
        ].forEach(tb => {
            for (let wz = -tb.d / 2 + 4; wz <= tb.d / 2 - 4; wz += 6.5) {
                const win = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 2.0), townWinGlow);
                win.rotation.y = Math.PI / 2; win.position.set(tb.x, DECK + 4.4, tb.z + wz); polishGroup.add(win);
            }
        });

        // Add Parked Detailed Motorcycles along Parking Lot
        [
            { x: -106, z: -38, rot: Math.PI / 2,  col: 0xDC2626, box: true  },
            { x: -106, z: -34, rot: Math.PI / 2,  col: 0x0284C7, box: false },
            { x: -106, z: -12, rot: Math.PI / 2,  col: 0x111827, box: true  },
            { x: -106, z: 32,  rot: Math.PI / 2,  col: 0x10B981, box: true  },
            { x: -106, z: 36,  rot: Math.PI / 2,  col: 0xF59E0B, box: false },
            { x: -83,  z: 62,  rot: -Math.PI / 2, col: 0x2563EB, box: true  }
        ].forEach(m => {
            registerStaticBox(m.x, m.z, 1.0, 2.1, m.rot);
            const moto = buildDetailedMotorcycle(m.col, m.box);
            moto.position.set(m.x, DECK, m.z); moto.rotation.y = m.rot; scene.add(moto);
        });

        // Register Pandawan Booths, Display Tables, Guardhouses & Gate Pillars as Static Colliders
        [-64, -22, 20].forEach(bz => registerStaticBox(-63.5, bz, 4.4, 5.2, 0));
        for (let iz = -62; iz <= 62; iz += 11) registerStaticBox(-55.2, -16 + iz, 2.1, 5.1, 0);
        registerStaticBox(-69.4, 94, 3.0, 18.0, 0);
        [-96, 96].forEach(gz => {
            registerStaticBox(-118, gz - 7.8, 1.7, 1.7, 0);
            registerStaticBox(-118, gz + 7.8, 1.7, 1.7, 0);
            registerStaticBox(-117.8, gz - 10.8, 4.2, 4.2, 0);
        });

        // --- B. ARTICULATED HUMAN FACTORY WITH SMOOTH ANIMATION & INTERACTION PROPS ---
        const limbLegGeo = new THREE.CylinderGeometry(0.11, 0.10, 0.78, 6);
        const limbArmGeo = new THREE.CylinderGeometry(0.085, 0.075, 0.68, 6);
        const bodyGeo    = new THREE.CylinderGeometry(0.27, 0.30, 0.82, 8);
        const headSphere = new THREE.SphereGeometry(0.22, 8, 8);

        function createArticulatedHuman(opts) {
            const root = new THREE.Group();
            const shirtMat = new THREE.MeshStandardMaterial({ color: opts.shirt || 0x38BDF8, roughness: 0.72 });
            const pantMat  = new THREE.MeshStandardMaterial({ color: opts.pants || 0x1E293B, roughness: 0.85 });

            const legL = new THREE.Group(); legL.position.set(-0.14, 0.82, 0);
            const legLM = new THREE.Mesh(limbLegGeo, pantMat); legLM.position.y = -0.39; legL.add(legLM);
            const bootL = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.14, 0.28), bootMat); bootL.position.set(0, -0.75, 0.05); legL.add(bootL);
            root.add(legL);

            const legR = new THREE.Group(); legR.position.set(0.14, 0.82, 0);
            const legRM = new THREE.Mesh(limbLegGeo, pantMat); legRM.position.y = -0.39; legR.add(legRM);
            const bootR = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.14, 0.28), bootMat); bootR.position.set(0, -0.75, 0.05); legR.add(bootR);
            root.add(legR);

            const upper = new THREE.Group(); upper.position.set(0, 0.82, 0); root.add(upper);
            const torso = new THREE.Mesh(bodyGeo, shirtMat); torso.position.y = 0.42; torso.castShadow = true; upper.add(torso);

            if (opts.apron) {
                const apron = new THREE.Mesh(new THREE.BoxGeometry(0.50, 0.72, 0.12), opts.apron === 'blue' ? apronBlue : apronWhite);
                apron.position.set(0, 0.28, 0.24); upper.add(apron);
            }

            const head = new THREE.Group(); head.position.y = 1.04; upper.add(head);
            const headM = new THREE.Mesh(headSphere, skinMat); headM.castShadow = true; head.add(headM);
            if (opts.cap) {
                const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.23, 0.24, 0.14, 8), capMat); cap.position.y = 0.14; head.add(cap);
                const brim = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.04, 0.24), capMat); brim.position.set(0, 0.09, 0.18); head.add(brim);
            }

            const armL = new THREE.Group(); armL.position.set(-0.34, 0.76, 0);
            const armLM = new THREE.Mesh(limbArmGeo, shirtMat); armLM.position.y = -0.30; armL.add(armLM); upper.add(armL);

            const armR = new THREE.Group(); armR.position.set(0.34, 0.76, 0);
            const armRM = new THREE.Mesh(limbArmGeo, shirtMat); armRM.position.y = -0.30; armR.add(armRM); upper.add(armR);

            // Carried Banyera Fish Tub (Porters)
            const banyeraCarry = new THREE.Group();
            banyeraCarry.position.set(0, 0.46, 0.54);
            const tub = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.34, 0.34, 10), opts.tubColor === 'blue' ? basinBlue : coolerOrange);
            banyeraCarry.add(tub);
            const fishFill = new THREE.Mesh(new THREE.CylinderGeometry(0.38, 0.38, 0.08, 10), fishSilver);
            fishFill.position.y = 0.15; banyeraCarry.add(fishFill);
            banyeraCarry.visible = false; upper.add(banyeraCarry);

            // Carried Shopping Bag or Fish Bucket (Buyers)
            const bagCarry = new THREE.Group();
            bagCarry.position.set(0.36, 0.08, 0.16);
            const bagMesh = (opts.bagType === 'bucket')
                ? new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.18, 0.34, 8), basinBlue)
                : new THREE.Mesh(new THREE.BoxGeometry(0.30, 0.38, 0.20), opts.bagColor === 'red' ? bagRedMat : bagWhiteMat);
            bagCarry.add(bagMesh); bagCarry.visible = false; upper.add(bagCarry);

            // Carried Grilled Fish Platter Tray (Palutuan Server)
            const trayCarry = new THREE.Group();
            trayCarry.position.set(0, 0.42, 0.48);
            const trayBoard = new THREE.Mesh(new THREE.BoxGeometry(0.75, 0.06, 0.52), woodTableMat);
            trayCarry.add(trayBoard);
            const trayFish = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.10, 0.24), new THREE.MeshStandardMaterial({ color: 0x9A3412, roughness: 0.6 }));
            trayFish.position.y = 0.07; trayCarry.add(trayFish);
            trayCarry.visible = false; upper.add(trayCarry);

            return {
                root, upper, head, legL, legR, armL, armR,
                banyeraCarry, bagCarry, trayCarry,
                walkPhase: Math.random() * 6.28, curSpeed: 0, liftRatio: 0
            };
        }

        // Smooth shortest-arc angular lerp (frame-rate independent!)
        function smoothTurn(current, target, rate, dt) {
            let diff = target - current;
            while (diff > Math.PI) diff -= Math.PI * 2;
            while (diff < -Math.PI) diff += Math.PI * 2;
            const alpha = 1.0 - Math.exp(-rate * dt);
            return current + diff * alpha;
        }

        function animateHuman(h, dt, mode, carryingTub, carryingBag, carryingTray) {
            const damp = 1.0 - Math.exp(-12.0 * dt);
            let tLegL = 0, tLegR = 0, tArmL = 0, tArmR = 0, tPitch = 0, tHeadX = 0, tBobY = 0;

            if (mode === 'walk') {
                h.walkPhase += dt * (4.0 + h.curSpeed * 1.9);
                const s = Math.sin(h.walkPhase);
                const stride = Math.min(0.68, h.curSpeed * 0.20);
                tLegL = s * stride;
                tLegR = -s * stride;
                if (carryingTub || carryingTray) {
                    tArmL = -1.12; tArmR = -1.12;
                } else {
                    tArmL = -s * stride * 0.82;
                    tArmR = carryingBag ? -0.28 : s * stride * 0.82;
                }
                tBobY = Math.abs(Math.cos(h.walkPhase)) * 0.055;
                tPitch = carryingTub ? -0.06 : 0.04;
            } else if (mode === 'stoop_lift') {
                h.walkPhase += dt * 3.5;
                tPitch = 0.56;
                tArmL = -0.78; tArmR = -0.78;
                tHeadX = -0.22;
            } else if (mode === 'weigh_sell') {
                h.walkPhase += dt * 4.2;
                tArmR = -1.35 + Math.sin(h.walkPhase) * 0.25; // Reaching toward hanging scale
                tArmL = -0.45 + Math.cos(h.walkPhase * 0.8) * 0.16;
                tHeadX = Math.sin(h.walkPhase * 0.7) * 0.12;
            } else if (mode === 'handover') {
                h.walkPhase += dt * 5.0;
                tArmL = -0.95; tArmR = -0.95;
                tPitch = 0.14;
            } else if (mode === 'inspect') {
                h.walkPhase += dt * 3.2;
                tPitch = 0.12;
                tHeadX = 0.18 + Math.sin(h.walkPhase) * 0.10;
                tArmR = -0.42 + Math.sin(h.walkPhase) * 0.14;
            } else if (mode === 'cook') {
                h.walkPhase += dt * 5.6;
                tArmR = -0.88 + Math.sin(h.walkPhase) * 0.34;
                tArmL = -0.58 + Math.cos(h.walkPhase * 0.7) * 0.18;
                tPitch = 0.10;
            } else if (mode === 'seated_ride') {
                tLegL = -1.15; tLegR = -1.15;
                tArmL = -1.05; tArmR = -1.05;
                tPitch = 0.12;
            } else if (mode === 'seated_dine') {
                h.walkPhase += dt * 2.4;
                tLegL = -1.35; tLegR = -1.35;
                tArmR = -0.65 + Math.sin(h.walkPhase) * 0.22;
                tArmL = -0.45;
            } else if (mode === 'guard_watch') {
                h.walkPhase += dt * 1.4;
                tArmR = -0.45;
                tArmL = -0.10;
                h.head.rotation.y += (Math.sin(h.walkPhase) * 0.45 - h.head.rotation.y) * damp;
            } else if (mode === 'guard_wave') {
                h.walkPhase += dt * 5.2;
                tArmR = -2.25 + Math.sin(h.walkPhase) * 0.35;
                tArmL = -0.25;
                h.head.rotation.y += (0.0 - h.head.rotation.y) * damp;
            }

            if (mode !== 'guard_watch') h.head.rotation.y += (0.0 - h.head.rotation.y) * damp;
            h.legL.rotation.x += (tLegL - h.legL.rotation.x) * damp;
            h.legR.rotation.x += (tLegR - h.legR.rotation.x) * damp;
            h.armL.rotation.x += (tArmL - h.armL.rotation.x) * damp;
            h.armR.rotation.x += (tArmR - h.armR.rotation.x) * damp;
            h.upper.rotation.x += (tPitch - h.upper.rotation.x) * damp;
            h.head.rotation.x += (tHeadX - h.head.rotation.x) * damp;
            h.upper.position.y += ((0.82 + tBobY) - h.upper.position.y) * damp;

            h.banyeraCarry.visible = !!carryingTub;
            h.bagCarry.visible = !!carryingBag;
            h.trayCarry.visible = !!carryingTray;
        }

        // Smooth waypoint-guided walker with Moving-Vehicle Yielding & Zero Instant Snaps
        let _activeLiveVehiclesRef = [];
        function isVehicleCrossingAhead(hx, hz) {
            for (let i = 0; i < _activeLiveVehiclesRef.length; i++) {
                const lv = _activeLiveVehiclesRef[i];
                if (lv.state !== 'entering' && lv.state !== 'exiting') continue;
                if (lv.curSpeed < 0.6) continue;
                const vx = lv.mesh.position.x, vz = lv.mesh.position.z;
                const dx = hx - vx, dz = hz - vz;
                const dist = Math.hypot(dx, dz);
                const stopRad = (lv.halfLen || 2.5) + 2.8;
                if (dist < stopRad) {
                    const fwdX = Math.sin(lv.mesh.rotation.y), fwdZ = Math.cos(lv.mesh.rotation.y);
                    // Yield if standing right in front of or closely alongside an oncoming vehicle
                    if ((dx * fwdX + dz * fwdZ) / Math.max(0.1, dist) > -0.15) return true;
                }
            }
            return false;
        }

        function walkAlongWaypoints(actor, waypoints, maxSpeed, dt) {
            if (actor.wpIdx >= waypoints.length) {
                actor.human.curSpeed = 0;
                return true;
            }
            if (isVehicleCrossingAhead(actor.human.root.position.x, actor.human.root.position.z)) {
                actor.human.curSpeed += (0 - actor.human.curSpeed) * (1.0 - Math.exp(-12.0 * dt));
                return false;
            }
            const pt = waypoints[actor.wpIdx];
            const dx = pt.x - actor.human.root.position.x;
            const dz = pt.z - actor.human.root.position.z;
            const dist = Math.hypot(dx, dz);

            if (dist < 0.45) {
                actor.wpIdx++;
                return actor.wpIdx >= waypoints.length;
            }

            const targetSpeed = (actor.wpIdx === waypoints.length - 1 && dist < 1.8)
                ? Math.max(1.0, maxSpeed * (dist / 1.8))
                : maxSpeed;
            actor.human.curSpeed += (targetSpeed - actor.human.curSpeed) * (1.0 - Math.exp(-8.0 * dt));

            const step = Math.min(dist, actor.human.curSpeed * dt);
            actor.human.root.position.x += (dx / dist) * step;
            actor.human.root.position.z += (dz / dist) * step;

            const desiredYaw = Math.atan2(dx, dz);
            actor.human.root.rotation.y = smoothTurn(actor.human.root.rotation.y, desiredYaw, 9.5, dt);
            return false;
        }

        function resolveHumanCollisions(allHumans) {
            const hRad = 0.36;
            // 1. Push humans cleanly out of Static Obstacles & Active Vehicles
            for (let i = 0; i < allHumans.length; i++) {
                const h = allHumans[i];
                let hx = h.root.position.x, hz = h.root.position.z;
                for (let oi = 0; oi < STATIC_LAND_OBSTACLES.length; oi++) {
                    const ob = STATIC_LAND_OBSTACLES[oi];
                    const ex = ob.hx + hRad, ez = ob.hz + hRad;
                    const dx = hx - ob.x, dz = hz - ob.z;
                    if (Math.abs(dx) < ex && Math.abs(dz) < ez) {
                        const px = ex - Math.abs(dx), pz = ez - Math.abs(dz);
                        if (px < pz) hx += (dx >= 0 ? px : -px);
                        else         hz += (dz >= 0 ? pz : -pz);
                    }
                }
                for (let vi = 0; vi < _activeLiveVehiclesRef.length; vi++) {
                    const lv = _activeLiveVehiclesRef[vi];
                    if (lv.state === 'waiting_entry') continue;
                    const vx = lv.mesh.position.x, vz = lv.mesh.position.z;
                    const vr = (lv.radius || 1.4) + 0.55;
                    const dx = hx - vx, dz = hz - vz;
                    const dSq = dx * dx + dz * dz;
                    if (dSq < vr * vr && dSq > 0.0001) {
                        const d = Math.sqrt(dSq);
                        const push = vr - d;
                        hx += (dx / d) * push;
                        hz += (dz / d) * push;
                    }
                }
                // Keep safely behind wharf edge
                hx = Math.min(-36.2, Math.max(-133.0, hx));
                h.root.position.x = hx;
                h.root.position.z = hz;
            }
            // 2. Pairwise Personal Space Separation between NPCs (Porters, Buyers, Drivers)
            const minSep = 0.88;
            for (let i = 0; i < allHumans.length; i++) {
                for (let j = i + 1; j < allHumans.length; j++) {
                    const a = allHumans[i].root.position, b = allHumans[j].root.position;
                    const dx = a.x - b.x, dz = a.z - b.z;
                    const dSq = dx * dx + dz * dz;
                    if (dSq < minSep * minSep && dSq > 0.0001) {
                        const d = Math.sqrt(dSq);
                        const push = (minSep - d) * 0.35;
                        const nx = (dx / d) * push, nz = (dz / d) * push;
                        a.x += nx; a.z += nz;
                        b.x -= nx; b.z -= nz;
                    }
                }
            }
        }

        function computeSurfaceY(x, z) {
            if (x < -46.8 && x > -71.2 && z > -90 && z < 58) return PAV_Y;
            if (x < -47.0 && x > -73.0 && z > 79 && z < 113) return DECK + 0.5;
            return DECK;
        }

        // Subtle emerald/gold transaction pulse ring pool (visual feedback when buyer & seller complete a sale!)
        const txPulsePool = [];
        const txRingGeo = new THREE.RingGeometry(0.28, 0.52, 16);
        txRingGeo.rotateX(-Math.PI / 2);
        for (let i = 0; i < 8; i++) {
            const m = new THREE.Mesh(txRingGeo, new THREE.MeshBasicMaterial({
                color: 0x34D399, transparent: true, opacity: 0.0, side: THREE.DoubleSide, depthWrite: false
            }));
            m.visible = false;
            scene.add(m);
            txPulsePool.push({ mesh: m, age: 0, active: false });
        }
        let txPulseIdx = 0;
        function spawnTransactionPulse(x, y, z) {
            const p = txPulsePool[txPulseIdx];
            txPulseIdx = (txPulseIdx + 1) % txPulsePool.length;
            p.active = true; p.age = 0;
            p.mesh.position.set(x, y, z);
            p.mesh.scale.setScalar(0.6);
            p.mesh.material.opacity = 0.85;
            p.mesh.visible = true;
        }
        function updateTransactionPulses(dt) {
            for (let i = 0; i < txPulsePool.length; i++) {
                const p = txPulsePool[i];
                if (!p.active) continue;
                p.age += dt;
                if (p.age >= 1.1) { p.active = false; p.mesh.visible = false; }
                else {
                    const k = p.age / 1.1;
                    p.mesh.position.y += dt * 0.9;
                    p.mesh.scale.setScalar(0.6 + k * 1.4);
                    p.mesh.material.opacity = (1.0 - k) * 0.85;
                }
            }
        }

        // --- C. MARKET VENDORS (SELLERS), PALUTUAN COOK, SERVER & DINERS ---
        const marketStalls = [];
        const vendors = [];
        const vendorColors = [0x0EA5E9, 0xF59E0B, 0x10B981, 0xEF4444, 0x8B5CF6, 0xEC4899];

        for (let iz = -56; iz <= 54; iz += 11) {
            const worldZ = -16 + iz;
            const vh = createArticulatedHuman({
                shirt: vendorColors[Math.abs(iz) % vendorColors.length],
                pants: 0x334155,
                apron: (iz % 2 === 0) ? 'white' : 'blue'
            });
            vh.root.position.set(-53.6, PAV_Y, worldZ);
            vh.root.rotation.y = -Math.PI / 2;
            scene.add(vh.root);

            // Link closest hanging weighing scale for live swaying animation
            let nearScale = null;
            if (window._hangingScales) {
                let bestD = 999;
                for (const sc of window._hangingScales) {
                    const d = Math.abs(sc.worldZ - worldZ);
                    if (d < bestD) { bestD = d; nearScale = sc; }
                }
            }

            const stall = {
                z: worldZ,
                buyerX: -58.6,
                buyerZ: worldZ,
                vendor: vh,
                scale: nearScale,
                phase: 'idle', // 'idle' | 'weighing' | 'handover'
                activeBuyer: null
            };
            marketStalls.push(stall);
            vendors.push({ human: vh, stall: stall });
        }

        // Palutuan Animated Grill Cook + Active Platter Server + Seated Diners
        const grillCook = createArticulatedHuman({ shirt: 0xF8FAFC, pants: 0x1E293B, apron: 'white', cap: true });
        grillCook.root.position.set(-52.5, DECK + 0.5, 105.6);
        grillCook.root.rotation.y = 0;
        scene.add(grillCook.root);

        const palutuanServer = {
            human: createArticulatedHuman({ shirt: 0xF97316, pants: 0x1E293B, apron: 'white' }),
            wpIdx: 0,
            waypoints: [],
            state: 'to_grill',
            timer: 1.5,
            tableIdx: 0
        };
        palutuanServer.human.root.position.set(-66.5, DECK + 0.5, 94);
        scene.add(palutuanServer.human.root);
        const palutuanTables = [
            { x: -58.8, z: 87 }, { x: -56.4, z: 96 }, { x: -58.8, z: 105 }, { x: -56.4, z: 87 }
        ];

        // Seated Waterfront Diners at Paluto & Ihawan
        const seatedDiners = [];
        [
            { x: -59.6, z: 87,  rot: -Math.PI / 2, col: 0x38BDF8 },
            { x: -52.4, z: 96,  rot:  Math.PI / 2, col: 0xF59E0B },
            { x: -59.6, z: 105, rot: -Math.PI / 2, col: 0x10B981 },
            { x: -63.3, z: 96,  rot:  Math.PI / 2, col: 0xA78BFA }
        ].forEach(d => {
            const dh = createArticulatedHuman({ shirt: d.col, pants: 0x1E293B });
            dh.root.position.set(d.x, DECK + 0.35, d.z);
            dh.root.rotation.y = d.rot;
            scene.add(dh.root);
            seatedDiners.push(dh);
        });

        // --- D. BOAT-TO-MARKET PORTERS (KARGADORS WITH OBSTACLE-FREE APRON LANES) ---
        const porters = [];
        const porterDropPoints = [
            { x: -49.2, z: -60, viaX: -43.2 }, { x: -49.2, z: -38, viaX: -43.2 },
            { x: -49.2, z: -16, viaX: -43.2 }, { x: -49.2, z: 6,   viaX: -43.2 },
            { x: -49.2, z: 28,  viaX: -43.2 }, { x: -77.5, z: -32, viaX: -43.2, toTruck: true },
            { x: -77.5, z: -10, viaX: -43.2, toTruck: true }, { x: -77.5, z: 12, viaX: -43.2, toTruck: true }
        ];

        function pickDockedBoatZ(fallbackZ) {
            const docked = [];
            for (let i = 0; i < vessels.length; i++) if (vessels[i].mesh.visible && vessels[i].isDocked) docked.push(vessels[i].mesh.position.z);
            for (let i = 0; i < bancas.length; i++) if (bancas[i].mesh.visible && bancas[i].isDocked) docked.push(bancas[i].mesh.position.z);
            return docked.length > 0 ? docked[Math.floor(Math.random() * docked.length)] : fallbackZ;
        }

        function buildPorterToBoatPath(curX, curZ, boatZ) {
            const pts = [];
            if (curX < -46) pts.push({ x: -43.5, z: curZ });
            pts.push({ x: -43.0, z: boatZ });
            pts.push({ x: -36.8, z: boatZ });
            return pts;
        }

        function buildPorterToDropPath(curZ, dropPt) {
            const pts = [{ x: -43.2, z: curZ }];
            if (dropPt.toTruck) {
                // Route cleanly around South or North end of Pandawan pavilion to reach truck bay!
                const endZ = (curZ < -16) ? -91 : 60;
                pts.push({ x: -43.2, z: endZ });
                pts.push({ x: -75.8, z: endZ });
                pts.push({ x: dropPt.x, z: dropPt.z });
            } else {
                pts.push({ x: -43.2, z: dropPt.z });
                pts.push({ x: dropPt.x, z: dropPt.z });
            }
            return pts;
        }

        for (let i = 0; i < 12; i++) {
            const h = createArticulatedHuman({
                shirt: [0xF97316, 0x0284C7, 0xEAB308, 0x16A34A, 0xDC2626][i % 5],
                pants: 0x1E293B, cap: true, tubColor: (i % 2 === 0) ? 'orange' : 'blue'
            });
            const startZ = -68 + i * 14;
            h.root.position.set(-43.0, DECK, startZ);
            scene.add(h.root);
            const dropPt = porterDropPoints[i % porterDropPoints.length];
            const isCarry = (i % 2 === 1);
            porters.push({
                human: h,
                state: isCarry ? 'carrying_to_market' : 'to_boat',
                waypoints: isCarry ? buildPorterToDropPath(startZ, dropPt) : buildPorterToBoatPath(-43.0, startZ, startZ),
                wpIdx: 0,
                dropPt: dropPt,
                timer: 0,
                speed: 3.3 + (i % 3) * 0.42
            });
        }

        // --- E. INTERACTIVE MARKET BUYERS (PARKING -> AISLE -> WEIGH/BUY -> VEHICLE OR PALUTUAN) ---
        const parkedAnchors = [
            { x: -101.8, z: -65, kind: 'car' },   { x: -101.8, z: -48, kind: 'car' },
            { x: -101.8, z: -36, kind: 'moto' },  { x: -101.8, z: -22, kind: 'car' },
            { x: -101.8, z: -12, kind: 'moto' },  { x: -101.8, z: 4,   kind: 'car' },
            { x: -101.8, z: 21,  kind: 'car' },   { x: -101.8, z: 34,  kind: 'moto' },
            { x: -101.8, z: 46,  kind: 'car' },   { x: -101.8, z: 63,  kind: 'car' },
            { x: -101.8, z: 72,  kind: 'trike' }, { x: -85.8,  z: 74,  kind: 'trike' }
        ];

        // Obstacle-free path between parking lot (X ~ -101) and Pandawan market aisle (X ~ -58.6)
        // Crosses through clean gaps between booths (Z = -84, -44, 0, +42, +62)
        const AISLE_GATES_Z = [-82, -44, 0, 42, 60];
        function nearestGateZ(z) {
            let best = AISLE_GATES_Z[0], bd = 999;
            for (const g of AISLE_GATES_Z) { const d = Math.abs(g - z); if (d < bd) { bd = d; best = g; } }
            return best;
        }
        function buildParkingToStallPath(fromX, fromZ, stall) {
            const gz = nearestGateZ((fromZ + stall.buyerZ) * 0.5);
            return [
                { x: -90.5, z: fromZ },
                { x: -90.5, z: gz },
                { x: -73.0, z: gz },
                { x: -58.8, z: gz },
                { x: stall.buyerX, z: stall.buyerZ }
            ];
        }
        function buildStallToParkingPath(stall, toX, toZ) {
            const gz = nearestGateZ((stall.buyerZ + toZ) * 0.5);
            return [
                { x: -58.8, z: gz },
                { x: -73.0, z: gz },
                { x: -90.5, z: gz },
                { x: -90.5, z: toZ },
                { x: toX,   z: toZ }
            ];
        }
        function buildStallToPalutuanPath(stall) {
            return [
                { x: -58.8, z: 62 },
                { x: -66.5, z: 78 },
                { x: -66.8, z: 94 }
            ];
        }

        const buyers = [];
        for (let i = 0; i < 12; i++) {
            const anc = parkedAnchors[i % parkedAnchors.length];
            const st = marketStalls[i % marketStalls.length];
            const h = createArticulatedHuman({
                shirt: [0xE2E8F0, 0x38BDF8, 0xF43F5E, 0x34D399, 0xFBBF24, 0xA78BFA][i % 6],
                pants: 0x334155,
                bagColor: (i % 2 === 0) ? 'white' : 'red',
                bagType: (i % 3 === 0) ? 'bucket' : 'bag'
            });
            h.root.position.set(anc.x + 2, DECK, anc.z);
            scene.add(h.root);

            buyers.push({
                human: h,
                homeX: anc.x,
                homeZ: anc.z,
                stall: st,
                state: 'to_market',
                waypoints: buildParkingToStallPath(anc.x + 2, anc.z, st),
                wpIdx: 0,
                timer: 0,
                speed: 2.75 + (i % 3) * 0.35,
                visitPalutuan: (i % 4 === 0)
            });
        }

        // --- F. LIVE VISITOR VEHICLES (CAR, PHILIPPINE TODA TRICYCLE, MOTORCYCLE) ---
        // Includes visibly seated rider/driver while driving through Entry & Exit gates!
        function buildLiveSedan(hex) {
            const g = new THREE.Group();
            const bMat = new THREE.MeshStandardMaterial({ color: hex, roughness: 0.32, metalness: 0.38 });
            const base = new THREE.Mesh(new THREE.BoxGeometry(2.3, 0.9, 4.8), bMat);
            base.position.y = 0.78; base.castShadow = true; g.add(base);
            const cab = new THREE.Mesh(new THREE.BoxGeometry(2.05, 0.8, 2.5), bMat);
            cab.position.set(0, 1.55, -0.2); cab.castShadow = true; g.add(cab);
            const glass = new THREE.Mesh(new THREE.BoxGeometry(2.1, 0.56, 2.15), glassCarMat);
            glass.position.set(0, 1.58, -0.2); g.add(glass);
            for (const hx of [-0.75, 0.75]) {
                const hl = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.22, 0.1), headLightEmMat); hl.position.set(hx, 0.82, 2.41); g.add(hl);
                const tl = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.22, 0.1), tailLightEmMat); tl.position.set(hx, 0.82, -2.41); g.add(tl);
            }
            const wGeo = new THREE.CylinderGeometry(0.38, 0.38, 0.3, 8); wGeo.rotateZ(Math.PI / 2);
            for (const wx of [-1.15, 1.15]) for (const wz of [-1.45, 1.45]) {
                const w = new THREE.Mesh(wGeo, wheelMat); w.position.set(wx, 0.38, wz); g.add(w);
            }
            return g;
        }

        // Uniformed Port Security Guards stationed at North & South Guardhouses
        const portGuards = [
            // North Gate Guardhouse (Z = -96): 1 inside counter booth + 1 active gate lane guard
            { human: createArticulatedHuman({ shirt: 0x1E3A8A, pants: 0x0F172A, cap: true }), gate: 'north', role: 'booth', x: -117.8, y: DECK + 0.30, z: -106.8, baseYaw: 0.1 },
            { human: createArticulatedHuman({ shirt: 0x1D4ED8, pants: 0x0F172A, cap: true }), gate: 'north', role: 'lane',  x: -115.6, y: DECK,        z: -104.2, baseYaw: -0.4 },
            // South Gate Guardhouse (Z = +96): 1 inside counter booth + 1 active gate lane guard
            { human: createArticulatedHuman({ shirt: 0x1E3A8A, pants: 0x0F172A, cap: true }), gate: 'south', role: 'booth', x: -117.8, y: DECK + 0.30, z: 85.2,   baseYaw: 0.1 },
            { human: createArticulatedHuman({ shirt: 0x1D4ED8, pants: 0x0F172A, cap: true }), gate: 'south', role: 'lane',  x: -115.6, y: DECK,        z: 87.8,   baseYaw: -0.4 }
        ];
        portGuards.forEach(pg => {
            pg.human.root.position.set(pg.x, pg.y, pg.z);
            pg.human.root.rotation.y = pg.baseYaw;
            scene.add(pg.human.root);
        });

        const liveVehicles = [
            { kind: 'trike',   mesh: buildPhilippineTricycle(0x2E8B3C, '281', 0x991B1B), parkX: -105.2, parkZ: -56.5, stallIdx: 4, delay: 0.5,  dir: 'N_TO_S', halfLen: 1.6, radius: 1.15, seatOffset: { x: 0.58, y: 0.42, z: -0.35 } },
            { kind: 'hauler',  mesh: buildFishHaulerTruck(0xF8FAFC, 0x2563EB, true),     parkX: -85.8,  parkZ: -71.0, stallIdx: 2, delay: 3.0,  dir: 'S_TO_N', halfLen: 5.4, radius: 1.75, seatOffset: null, alternatesCrates: true },
            { kind: 'car',     mesh: buildLiveSedan(0x38BDF8),                           parkX: -105.2, parkZ: -75.0, stallIdx: 1, delay: 7.5,  dir: 'N_TO_S', halfLen: 2.4, radius: 1.30, seatOffset: null },
            { kind: 'truck',   mesh: buildCargoFishTruck(0x0EA5E9, true),                parkX: -83.5,  parkZ: -21.0, stallIdx: 5, delay: 12.0, dir: 'N_TO_S', halfLen: 4.3, radius: 1.70, seatOffset: null, alternatesCrates: true },
            { kind: 'jeepney', mesh: buildPhilippineJeepney('BASUD - MERCEDES', 'CAM. NORTE PUJ'), parkX: -85.5, parkZ: 47.5, stallIdx: 8, delay: 16.5, dir: 'S_TO_N', halfLen: 4.0, radius: 1.45, seatOffset: null, alternatesCrates: false },
            { kind: 'moto',    mesh: buildDetailedMotorcycle(0xEF4444, true),            parkX: -105.2, parkZ: 12.5,  stallIdx: 7, delay: 21.0, dir: 'N_TO_S', halfLen: 1.2, radius: 0.80, seatOffset: { x: 0.0, y: 0.42, z: -0.35 } },
            { kind: 'trike',   mesh: buildPhilippineTricycle(0xEAB308, '042', 0x0284C7), parkX: -105.2, parkZ: 54.5,  stallIdx: 9, delay: 25.5, dir: 'S_TO_N', halfLen: 1.6, radius: 1.15, seatOffset: { x: 0.58, y: 0.42, z: -0.35 } }
        ];
        _activeLiveVehiclesRef = liveVehicles;

        liveVehicles.forEach((lv, idx) => {
            const fromSouth = (lv.dir === 'S_TO_N');
            const laneX = fromSouth ? -91.2 : -98.8; // Separated 2-way parking aisles!
            lv.laneX = laneX;
            lv.doorX = (lv.parkX < -95) ? (lv.parkX + 2.6) : (lv.parkX - 2.6);
            lv.startPos = fromSouth ? { x: -128, z: 124, yaw: Math.PI } : { x: -128, z: -124, yaw: 0 };
            lv.mesh.position.set(lv.startPos.x, DECK, lv.startPos.z);
            lv.mesh.rotation.y = lv.startPos.yaw;
            scene.add(lv.mesh);

            // Walking driver actor
            lv.driver = createArticulatedHuman({
                shirt: [0x10B981, 0xF59E0B, 0xF8FAFC, 0x0EA5E9, 0xEF4444, 0xFBBF24, 0x38BDF8][idx % 7],
                pants: 0x0F172A,
                cap: (lv.kind !== 'car'),
                bagColor: (idx % 2 === 0) ? 'white' : 'red',
                bagType: (lv.kind === 'moto' || lv.kind === 'truck' || lv.kind === 'hauler') ? 'bucket' : 'bag'
            });
            lv.driver.root.visible = false;
            scene.add(lv.driver.root);

            // Visible seated rider mounted on Motorcycle & TODA Tricycle while driving!
            if (lv.seatOffset) {
                lv.rider = createArticulatedHuman({
                    shirt: [0x10B981, 0xF59E0B, 0xF8FAFC, 0x0EA5E9, 0xEF4444, 0xFBBF24, 0x38BDF8][idx % 7],
                    pants: 0x0F172A, cap: true
                });
                lv.rider.root.position.set(lv.seatOffset.x, lv.seatOffset.y, lv.seatOffset.z);
                lv.mesh.add(lv.rider.root);
            }

            lv.state = 'waiting_entry';
            lv.timer = lv.delay;
            lv.tripCount = 0;
            lv.wpIdx = 0;
            lv.driverWpIdx = 0;
            lv.driverWaypoints = [];
            lv.curSpeed = 0;
            lv.stuckTimer = 0;
            lv.stall = marketStalls[lv.stallIdx % marketStalls.length];

            // Smart off-lane paths: separated 2-way aisles + parallel curb bays for Hauler & Basud Jeepney!
            if (lv.kind === 'hauler') {
                lv.entryPath = [ { x: -128, z: 100 }, { x: -112, z: 100 }, { x: laneX, z: 83 }, { x: laneX, z: -60 }, { x: lv.parkX, z: -63 }, { x: lv.parkX, z: lv.parkZ } ];
                lv.exitPath  = [ { x: lv.parkX, z: -80 }, { x: laneX, z: -84 }, { x: -112, z: -100 }, { x: -128, z: -100 }, { x: -128, z: -124 } ];
            } else if (lv.kind === 'jeepney') {
                lv.entryPath = [ { x: -128, z: 100 }, { x: -112, z: 100 }, { x: laneX, z: 83 }, { x: lv.parkX, z: 62 }, { x: lv.parkX, z: lv.parkZ } ];
                lv.exitPath  = [ { x: lv.parkX, z: 41 }, { x: laneX, z: 36 }, { x: laneX, z: -83 }, { x: -112, z: -100 }, { x: -128, z: -100 }, { x: -128, z: -124 } ];
            } else {
                lv.entryPath = fromSouth
                    ? [ { x: -128, z: 100 }, { x: -112, z: 100 }, { x: laneX, z: 83 }, { x: laneX, z: lv.parkZ }, { x: lv.parkX, z: lv.parkZ } ]
                    : [ { x: -128, z: -92 }, { x: -112, z: -92 }, { x: laneX, z: -80 }, { x: laneX, z: lv.parkZ }, { x: lv.parkX, z: lv.parkZ } ];
                lv.exitPath = fromSouth
                    ? [ { x: laneX, z: lv.parkZ }, { x: laneX, z: -83 }, { x: -112, z: -100 }, { x: -128, z: -100 }, { x: -128, z: -124 } ]
                    : [ { x: laneX, z: lv.parkZ }, { x: laneX, z: 82 },  { x: -112, z: 92 },   { x: -128, z: 92 },   { x: -128, z: 124 } ];
            }
        });

        function driveVehicleSmooth(lv, path, maxSpeed, dt) {
            const pt = path[lv.wpIdx];
            const dx = pt.x - lv.mesh.position.x;
            const dz = pt.z - lv.mesh.position.z;
            const dist = Math.hypot(dx, dz);
            const reachTol = (lv.wpIdx === path.length - 1) ? 1.15 : 1.45;
            if (dist < reachTol) {
                lv.wpIdx++;
                lv.stuckTimer = 0;
                return lv.wpIdx >= path.length;
            }

            const isFinalPullIn = (lv.wpIdx === path.length - 1);
            let targetSpd = (isFinalPullIn && dist < 7.5)
                ? Math.max(2.4, maxSpeed * (dist / 7.5))
                : maxSpeed;

            const baseFwdX = dx / Math.max(0.01, dist), baseFwdZ = dz / Math.max(0.01, dist);
            const perpX = baseFwdZ, perpZ = -baseFwdX;
            let swerveBias = 0;

            // Smart Layer 1 & 2: Forward Headway Sensor + Active Lateral Swerve Around Vehicles Ahead
            for (let j = 0; j < liveVehicles.length; j++) {
                const other = liveVehicles[j];
                if (other === lv || other.state === 'waiting_entry') continue;
                const ox = other.mesh.position.x - lv.mesh.position.x;
                const oz = other.mesh.position.z - lv.mesh.position.z;
                const oDist = Math.hypot(ox, oz);
                const otherParked = (other.state !== 'entering' && other.state !== 'exiting');
                const safeFollow = (lv.halfLen || 2.5) + (other.halfLen || 2.5) + (otherParked ? 1.2 : 2.6);

                if (oDist < safeFollow && oDist > 0.05) {
                    const fwdDot = (ox * baseFwdX + oz * baseFwdZ) / oDist;
                    const latOff = ox * perpX + oz * perpZ;
                    const corridorW = (lv.radius || 1.4) + (other.radius || 1.4) + 0.65;

                    if (fwdDot > 0.35 && Math.abs(latOff) < corridorW) {
                        // Obstacle directly in driving corridor: steer laterally around it + throttle down smoothly!
                        const avoidDir = (latOff >= 0) ? -1 : 1;
                        swerveBias += avoidDir * 1.15 * (1.0 - oDist / safeFollow);
                        if (oDist < (lv.radius || 1.4) + (other.radius || 1.4) + 1.2) {
                            targetSpd = otherParked ? maxSpeed * 0.45 : 0.0;
                        } else {
                            targetSpd = Math.min(targetSpd, maxSpeed * 0.45);
                        }
                    }
                }
                const minSep = (lv.radius || 1.4) + (other.radius || 1.4) + 0.25;
                if (oDist < minSep && oDist > 0.01) {
                    const push = (minSep - oDist) * 0.22;
                    lv.mesh.position.x -= (ox / oDist) * push;
                    lv.mesh.position.z -= (oz / oDist) * push;
                }
            }

            // Smart Layer 3: Static Parked Vehicle Avoidance (relaxed during final pull-in/pull-out inside bay)
            const inBayZone = (lv.state === 'entering' && isFinalPullIn && dist < 4.8) ||
                              (lv.state === 'exiting' && lv.wpIdx === 0 && dist < 4.8);
            if (!inBayZone) {
                for (let si = 0; si < STATIC_LAND_OBSTACLES.length; si++) {
                    const ob = STATIC_LAND_OBSTACLES[si];
                    const vr = (lv.radius || 1.3) + 0.12;
                    const rx = lv.mesh.position.x - ob.x, rz = lv.mesh.position.z - ob.z;
                    const ex = ob.hx + vr, ez = ob.hz + vr;
                    if (Math.abs(rx) < ex && Math.abs(rz) < ez) {
                        const px = ex - Math.abs(rx), pz = ez - Math.abs(rz);
                        if (px < pz) lv.mesh.position.x += (rx >= 0 ? px : -px) * 0.40;
                        else         lv.mesh.position.z += (rz >= 0 ? pz : -pz) * 0.40;
                    }
                }
            }

            // Smart Layer 4: Anti-Deadlock Stuck Recovery (never permanently freezes in parking lot!)
            if (targetSpd < 0.8 || lv.curSpeed < 0.6) lv.stuckTimer = (lv.stuckTimer || 0) + dt;
            else lv.stuckTimer = Math.max(0, (lv.stuckTimer || 0) - dt * 2.0);

            if (lv.stuckTimer > 1.5) {
                targetSpd = Math.max(targetSpd, maxSpeed * 0.65);
                // Swerve smoothly toward central aisle X = -95.0 to bypass deadlock!
                swerveBias += (lv.mesh.position.x > -95.0 ? -1 : 1) * 0.9;
                if (isFinalPullIn && dist < 3.2) {
                    lv.wpIdx++;
                    lv.stuckTimer = 0;
                    return lv.wpIdx >= path.length;
                }
            }

            const steerX = baseFwdX + perpX * swerveBias;
            const steerZ = baseFwdZ + perpZ * swerveBias;
            const sLen = Math.hypot(steerX, steerZ) || 1.0;
            const dirX = steerX / sLen, dirZ = steerZ / sLen;

            lv.curSpeed += (targetSpd - lv.curSpeed) * (1.0 - Math.exp(-5.2 * dt));
            const step = Math.min(dist, lv.curSpeed * dt);
            lv.mesh.position.x += dirX * step;
            lv.mesh.position.z += dirZ * step;
            if (lv.curSpeed > 0.25) {
                lv.mesh.rotation.y = smoothTurn(lv.mesh.rotation.y, Math.atan2(dirX, dirZ), 6.5, dt);
            }
            return false;
        }

        // --- G. PER-FRAME INTERACTIVE LIVING PORT LOOP (WITH CLEAN SUBSTEPPING) ---
        window.updateLivingPort = function(dt, simSpeed) {
            if (simSpeed <= 0) return;
            const totalDt = dt * simSpeed;
            const subSteps = Math.max(1, Math.ceil(totalDt / 0.045));
            const subDt = totalDt / subSteps;
            for (let s = 0; s < subSteps; s++) {
                stepLivingPort(subDt);
            }
        };
        function stepLivingPort(stepDt) {
            if (stepDt <= 0) return;

            updateTransactionPulses(stepDt);

            // 1. Update Porters carrying fish tubs from docked boats -> market/trucks
            for (let i = 0; i < porters.length; i++) {
                const p = porters[i];
                const surfY = computeSurfaceY(p.human.root.position.x, p.human.root.position.z);
                p.human.root.position.y += (surfY - p.human.root.position.y) * (1.0 - Math.exp(-12 * stepDt));

                if (p.state === 'to_boat') {
                    const done = walkAlongWaypoints(p, p.waypoints, p.speed, stepDt);
                    animateHuman(p.human, stepDt, 'walk', false, false, false);
                    if (done) { p.state = 'loading_from_boat'; p.timer = 1.6 + Math.random() * 1.1; }
                } else if (p.state === 'loading_from_boat') {
                    p.timer -= stepDt;
                    p.human.root.rotation.y = smoothTurn(p.human.root.rotation.y, Math.PI / 2, 8.0, stepDt);
                    const lifted = p.timer < 0.65;
                    animateHuman(p.human, stepDt, lifted ? 'handover' : 'stoop_lift', lifted, false, false);
                    if (p.timer <= 0) {
                        p.dropPt = porterDropPoints[Math.floor(Math.random() * porterDropPoints.length)];
                        p.waypoints = buildPorterToDropPath(p.human.root.position.z, p.dropPt);
                        p.wpIdx = 0;
                        p.state = 'carrying_to_market';
                    }
                } else if (p.state === 'carrying_to_market') {
                    const done = walkAlongWaypoints(p, p.waypoints, p.speed * 0.86, stepDt);
                    animateHuman(p.human, stepDt, 'walk', true, false, false);
                    if (done) { p.state = 'dropping_off'; p.timer = 1.15; }
                } else if (p.state === 'dropping_off') {
                    p.timer -= stepDt;
                    animateHuman(p.human, stepDt, 'stoop_lift', p.timer > 0.45, false, false);
                    if (p.timer <= 0) {
                        const boatZ = THREE.MathUtils.clamp(pickDockedBoatZ(-40 + Math.random() * 110), -104, 118);
                        p.waypoints = buildPorterToBoatPath(p.human.root.position.x, p.human.root.position.z, boatZ);
                        p.wpIdx = 0;
                        p.state = 'to_boat';
                    }
                }
            }

            // 2. Update Market Buyers (Inspect -> Weigh/Buy Handover -> Vehicle Loading OR Palutuan Grill!)
            for (let i = 0; i < buyers.length; i++) {
                const b = buyers[i];
                const surfY = computeSurfaceY(b.human.root.position.x, b.human.root.position.z);
                b.human.root.position.y += (surfY - b.human.root.position.y) * (1.0 - Math.exp(-12 * stepDt));

                if (b.state === 'to_market') {
                    const done = walkAlongWaypoints(b, b.waypoints, b.speed, stepDt);
                    animateHuman(b.human, stepDt, 'walk', false, false, false);
                    if (done) {
                        b.stall.phase = 'weighing';
                        b.stall.activeBuyer = b;
                        b.state = 'inspecting';
                        b.timer = 2.4 + Math.random() * 1.6;
                    }
                } else if (b.state === 'inspecting') {
                    b.timer -= stepDt;
                    b.human.root.rotation.y = smoothTurn(b.human.root.rotation.y, Math.PI / 2, 8.0, stepDt);
                    animateHuman(b.human, stepDt, 'inspect', false, false, false);
                    if (b.stall.scale) b.stall.scale.sway = Math.min(1.0, b.stall.scale.sway + stepDt * 1.4);
                    if (b.timer <= 0) {
                        b.stall.phase = 'handover';
                        b.state = 'handover';
                        b.timer = 1.3;
                        spawnTransactionPulse(-56.0, PAV_Y + 2.2, b.stall.z);
                    }
                } else if (b.state === 'handover') {
                    b.timer -= stepDt;
                    animateHuman(b.human, stepDt, 'handover', false, b.timer < 0.7, false);
                    if (b.timer <= 0) {
                        if (b.stall.activeBuyer === b) { b.stall.phase = 'idle'; b.stall.activeBuyer = null; }
                        if (b.visitPalutuan && Math.random() < 0.45) {
                            b.waypoints = buildStallToPalutuanPath(b.stall);
                            b.wpIdx = 0;
                            b.state = 'to_palutuan';
                        } else {
                            b.waypoints = buildStallToParkingPath(b.stall, b.homeX, b.homeZ);
                            b.wpIdx = 0;
                            b.state = 'to_vehicle';
                        }
                    }
                } else if (b.state === 'to_palutuan') {
                    const done = walkAlongWaypoints(b, b.waypoints, b.speed * 0.92, stepDt);
                    animateHuman(b.human, stepDt, 'walk', false, true, false);
                    if (done) {
                        b.state = 'at_palutuan';
                        b.timer = 3.2;
                    }
                } else if (b.state === 'at_palutuan') {
                    b.timer -= stepDt;
                    b.human.root.rotation.y = smoothTurn(b.human.root.rotation.y, -Math.PI / 2, 8.0, stepDt);
                    animateHuman(b.human, stepDt, 'handover', false, b.timer > 1.8, false);
                    if (b.timer <= 0) {
                        b.waypoints = [{ x: -76.0, z: 86 }, { x: -90.5, z: b.homeZ }, { x: b.homeX, z: b.homeZ }];
                        b.wpIdx = 0;
                        b.state = 'to_vehicle';
                    }
                } else if (b.state === 'to_vehicle') {
                    const done = walkAlongWaypoints(b, b.waypoints, b.speed * 0.92, stepDt);
                    animateHuman(b.human, stepDt, 'walk', false, true, false);
                    if (done) {
                        b.state = 'loading_vehicle';
                        b.timer = 2.2 + Math.random() * 1.8;
                    }
                } else if (b.state === 'loading_vehicle') {
                    b.timer -= stepDt;
                    b.human.root.rotation.y = smoothTurn(b.human.root.rotation.y, -Math.PI / 2, 8.0, stepDt);
                    animateHuman(b.human, stepDt, 'stoop_lift', false, b.timer > 1.0, false);
                    if (b.timer <= 0) {
                        b.stall = marketStalls[Math.floor(Math.random() * marketStalls.length)];
                        b.waypoints = buildParkingToStallPath(b.homeX, b.homeZ, b.stall);
                        b.wpIdx = 0;
                        b.state = 'to_market';
                    }
                }
            }

            // 3. Update Market Vendors + Swaying Hanging Scales + Palutuan Cook, Server & Diners
            for (let i = 0; i < vendors.length; i++) {
                const v = vendors[i];
                const mode = (v.stall.phase === 'weighing') ? 'weigh_sell'
                    : (v.stall.phase === 'handover') ? 'handover'
                    : (i % 3 === 0 ? 'inspect' : 'idle');
                animateHuman(v.human, stepDt, mode, false, false, false);
            }

            if (window._hangingScales) {
                for (let i = 0; i < window._hangingScales.length; i++) {
                    const sc = window._hangingScales[i];
                    sc.sway = Math.max(0, sc.sway - stepDt * 0.35);
                    const tNow = performance.now() * 0.004 + i;
                    sc.pivot.rotation.z = Math.sin(tNow) * (0.025 + sc.sway * 0.16);
                    sc.pivot.rotation.x = Math.cos(tNow * 0.8) * (0.015 + sc.sway * 0.08);
                }
            }

            animateHuman(grillCook, stepDt, 'cook', false, false, false);
            for (let i = 0; i < seatedDiners.length; i++) animateHuman(seatedDiners[i], stepDt, 'seated_dine', false, false, false);

            // Palutuan Server carrying grilled fish platters from ihawan grill -> waterfront dining tables
            if (palutuanServer.state === 'to_grill') {
                if (palutuanServer.waypoints.length === 0) {
                    palutuanServer.waypoints = [{ x: -56.0, z: 102.0 }, { x: -53.8, z: 105.0 }];
                    palutuanServer.wpIdx = 0;
                }
                const done = walkAlongWaypoints(palutuanServer, palutuanServer.waypoints, 2.6, stepDt);
                animateHuman(palutuanServer.human, stepDt, 'walk', false, false, false);
                if (done) { palutuanServer.state = 'pickup_grill'; palutuanServer.timer = 1.8; }
            } else if (palutuanServer.state === 'pickup_grill') {
                palutuanServer.timer -= stepDt;
                palutuanServer.human.root.rotation.y = smoothTurn(palutuanServer.human.root.rotation.y, 0.3, 8.0, stepDt);
                animateHuman(palutuanServer.human, stepDt, 'handover', false, false, palutuanServer.timer < 0.8);
                if (palutuanServer.timer <= 0) {
                    const tbl = palutuanTables[palutuanServer.tableIdx % palutuanTables.length];
                    palutuanServer.tableIdx++;
                    palutuanServer.waypoints = [{ x: -56.2, z: 101.0 }, { x: tbl.x, z: tbl.z }];
                    palutuanServer.wpIdx = 0;
                    palutuanServer.state = 'serving_table';
                }
            } else if (palutuanServer.state === 'serving_table') {
                const done = walkAlongWaypoints(palutuanServer, palutuanServer.waypoints, 2.4, stepDt);
                animateHuman(palutuanServer.human, stepDt, 'walk', false, false, true);
                if (done) { palutuanServer.state = 'drop_platter'; palutuanServer.timer = 1.8; }
            } else if (palutuanServer.state === 'drop_platter') {
                palutuanServer.timer -= stepDt;
                animateHuman(palutuanServer.human, stepDt, 'handover', false, false, palutuanServer.timer > 0.9);
                if (palutuanServer.timer <= 0) {
                    palutuanServer.waypoints = [{ x: -66.5, z: 94.0 }];
                    palutuanServer.wpIdx = 0;
                    palutuanServer.state = 'to_counter';
                }
            } else if (palutuanServer.state === 'to_counter') {
                const done = walkAlongWaypoints(palutuanServer, palutuanServer.waypoints, 2.7, stepDt);
                animateHuman(palutuanServer.human, stepDt, 'walk', false, false, false);
                if (done) { palutuanServer.waypoints = []; palutuanServer.state = 'to_grill'; }
            }

            // 4. Update Live Visitor Vehicles (Sedan, TODA Tricycle, Motorcycle) + Boom Barriers
            let entryGateOpen = false, exitGateOpen = false;
            for (let i = 0; i < liveVehicles.length; i++) {
                const lv = liveVehicles[i];
                if (lv.rider && lv.rider.root.visible) animateHuman(lv.rider, stepDt, 'seated_ride', false, false, false);

                if (lv.mesh.position.x > -130 && lv.mesh.position.x < -104) {
                    if (Math.abs(lv.mesh.position.z + 96) < 15) entryGateOpen = true;
                    if (Math.abs(lv.mesh.position.z - 96) < 15) exitGateOpen = true;
                }

                if (lv.state === 'waiting_entry') {
                    lv.timer -= stepDt;
                    if (lv.timer <= 0) {
                        // Hold spawn slightly if another vehicle is still clearing the gate road entrance
                        const spawnBlocked = liveVehicles.some(o => o !== lv && o.state !== 'waiting_entry' &&
                            Math.hypot(o.mesh.position.x - lv.startPos.x, o.mesh.position.z - lv.startPos.z) < 14.0);
                        if (!spawnBlocked) {
                            lv.tripCount++;
                            // Hauler & trucks sometimes arrive packed full of fish crates, sometimes empty to load!
                            if (lv.alternatesCrates && lv.mesh.userData.crateLoad) {
                                lv.mesh.userData.crateLoad.visible = (lv.tripCount % 2 === 1);
                            }
                            lv.mesh.position.set(lv.startPos.x, DECK, lv.startPos.z);
                            lv.mesh.rotation.y = lv.startPos.yaw;
                            lv.wpIdx = 0; lv.curSpeed = 4.0;
                            if (lv.rider) lv.rider.root.visible = true;
                            lv.state = 'entering';
                        }
                    }
                } else if (lv.state === 'entering') {
                    const maxSpd = (lv.kind === 'hauler') ? 9.5 : 11.2;
                    if (driveVehicleSmooth(lv, lv.entryPath, maxSpd, stepDt)) {
                        if (lv.rider) lv.rider.root.visible = false;
                        // Orient parked vehicle neatly toward market/stalls!
                        const parkYaw = (lv.parkX < -95) ? Math.PI / 2 : -Math.PI / 2;
                        if (lv.kind !== 'hauler' && lv.kind !== 'jeepney') lv.mesh.rotation.y = parkYaw;
                        lv.driver.root.position.set(lv.doorX, DECK, lv.parkZ);
                        lv.driver.root.visible = true;
                        lv.driverWaypoints = buildParkingToStallPath(lv.doorX, lv.parkZ, lv.stall);
                        lv.driverWpIdx = 0;
                        lv.state = 'driver_to_market';
                    }
                } else if (lv.state === 'driver_to_market') {
                    const proxy = { human: lv.driver, wpIdx: lv.driverWpIdx };
                    const done = walkAlongWaypoints(proxy, lv.driverWaypoints, 3.1, stepDt);
                    lv.driverWpIdx = proxy.wpIdx;
                    const sy = computeSurfaceY(lv.driver.root.position.x, lv.driver.root.position.z);
                    lv.driver.root.position.y += (sy - lv.driver.root.position.y) * (1.0 - Math.exp(-12 * stepDt));
                    animateHuman(lv.driver, stepDt, 'walk', false, false, false);
                    if (done) {
                        lv.stall.phase = 'weighing';
                        lv.state = 'driver_buying';
                        lv.timer = 3.6;
                    }
                } else if (lv.state === 'driver_buying') {
                    lv.timer -= stepDt;
                    lv.driver.root.rotation.y = smoothTurn(lv.driver.root.rotation.y, Math.PI / 2, 8.0, stepDt);
                    if (lv.stall.scale && lv.timer > 1.2) lv.stall.scale.sway = Math.min(1.0, lv.stall.scale.sway + stepDt * 1.4);
                    if (lv.timer <= 1.2 && lv.stall.phase === 'weighing') {
                        lv.stall.phase = 'handover';
                        spawnTransactionPulse(-56.0, PAV_Y + 2.2, lv.stall.z);
                    }
                    animateHuman(lv.driver, stepDt, lv.timer > 1.2 ? 'inspect' : 'handover', false, lv.timer < 0.7, false);
                    if (lv.timer <= 0) {
                        lv.stall.phase = 'idle';
                        lv.driverWaypoints = buildStallToParkingPath(lv.stall, lv.doorX, lv.parkZ);
                        lv.driverWpIdx = 0;
                        lv.state = 'driver_to_vehicle';
                    }
                } else if (lv.state === 'driver_to_vehicle') {
                    const proxy = { human: lv.driver, wpIdx: lv.driverWpIdx };
                    const done = walkAlongWaypoints(proxy, lv.driverWaypoints, 2.9, stepDt);
                    lv.driverWpIdx = proxy.wpIdx;
                    const sy = computeSurfaceY(lv.driver.root.position.x, lv.driver.root.position.z);
                    lv.driver.root.position.y += (sy - lv.driver.root.position.y) * (1.0 - Math.exp(-12 * stepDt));
                    animateHuman(lv.driver, stepDt, 'walk', false, true, false);
                    if (done) {
                        lv.state = 'driver_loading';
                        lv.timer = 1.6;
                    }
                } else if (lv.state === 'driver_loading') {
                    lv.timer -= stepDt;
                    lv.driver.root.rotation.y = smoothTurn(lv.driver.root.rotation.y, -Math.PI / 2, 8.0, stepDt);
                    animateHuman(lv.driver, stepDt, 'stoop_lift', false, lv.timer > 0.7, false);
                    if (lv.timer <= 0) {
                        lv.driver.root.visible = false;
                        if (lv.rider) lv.rider.root.visible = true;
                        // After loading/unloading at market bay: empty trucks depart full of crates; full haulers depart empty!
                        if (lv.alternatesCrates && lv.mesh.userData.crateLoad) {
                            lv.mesh.userData.crateLoad.visible = (lv.tripCount % 2 === 0);
                        }
                        lv.wpIdx = 0; lv.curSpeed = 2.0;
                        lv.state = 'exiting';
                    }
                } else if (lv.state === 'exiting') {
                    const maxExitSpd = (lv.kind === 'hauler') ? 9.8 : 11.8;
                    if (driveVehicleSmooth(lv, lv.exitPath, maxExitSpd, stepDt)) {
                        lv.state = 'waiting_entry';
                        lv.timer = 4.5 + Math.random() * 5.0;
                    }
                }
            }

            // Animate bidirectional Entry & Exit Gate boom arms and steel gate wings
            const gateLerp = 1.0 - Math.exp(-5.0 * stepDt);
            entryGate.boomIn.rotation.x  = THREE.MathUtils.lerp(entryGate.boomIn.rotation.x,  entryGateOpen ? -1.28 : 0.0, gateLerp);
            entryGate.boomOut.rotation.x = THREE.MathUtils.lerp(entryGate.boomOut.rotation.x, entryGateOpen ?  1.28 : 0.0, gateLerp);
            entryGate.swingIn.rotation.y  = THREE.MathUtils.lerp(entryGate.swingIn.rotation.y,  entryGateOpen ? -1.52 : -0.22, gateLerp);
            entryGate.swingOut.rotation.y = THREE.MathUtils.lerp(entryGate.swingOut.rotation.y, entryGateOpen ?  1.52 :  0.22, gateLerp);

            exitGate.boomIn.rotation.x   = THREE.MathUtils.lerp(exitGate.boomIn.rotation.x,   exitGateOpen  ? -1.28 : 0.0, gateLerp);
            exitGate.boomOut.rotation.x  = THREE.MathUtils.lerp(exitGate.boomOut.rotation.x,  exitGateOpen  ?  1.28 : 0.0, gateLerp);
            exitGate.swingIn.rotation.y  = THREE.MathUtils.lerp(exitGate.swingIn.rotation.y,  exitGateOpen  ? -1.52 : -0.22, gateLerp);
            exitGate.swingOut.rotation.y = THREE.MathUtils.lerp(exitGate.swingOut.rotation.y, exitGateOpen  ?  1.52 :  0.22, gateLerp);

            // Animate Guardhouse Security Guards (waving traffic through when gate opens, scanning watch when idle)
            for (let gi = 0; gi < portGuards.length; gi++) {
                const pg = portGuards[gi];
                const isActiveGate = (pg.gate === 'north') ? entryGateOpen : exitGateOpen;
                if (pg.role === 'lane' && isActiveGate) {
                    pg.human.root.rotation.y = smoothTurn(pg.human.root.rotation.y, -0.85, 6.0, stepDt);
                    animateHuman(pg.human, stepDt, 'guard_wave', false, false, false);
                } else {
                    pg.human.root.rotation.y = smoothTurn(pg.human.root.rotation.y, pg.baseYaw, 4.0, stepDt);
                    animateHuman(pg.human, stepDt, 'guard_watch', false, false, false);
                }
            }

            // 5. Enforce NPC-to-NPC Personal Space & Static/Vehicle Obstacle Collisions
            const walkingHumans = [];
            for (let i = 0; i < porters.length; i++) walkingHumans.push(porters[i].human);
            for (let i = 0; i < buyers.length; i++) walkingHumans.push(buyers[i].human);
            walkingHumans.push(palutuanServer.human);
            for (let i = 0; i < liveVehicles.length; i++) {
                if (liveVehicles[i].driver && liveVehicles[i].driver.root.visible) walkingHumans.push(liveVehicles[i].driver);
            }
            resolveHumanCollisions(walkingHumans);
        };
    })();

    // -------------------------------------------------------------
    // 16. RENDER LOOP
    // -------------------------------------------------------------
    function render(time) {
        const deltaMs = time - lastTime;
        lastTime = time;
        const dt = Math.min(deltaMs / 1000, 0.08);
        const waveTime = time * 0.0014;

        waterUniforms.uTime.value = waveTime;

        if (isPlaying) {
            const totalSimDt = dt * timeScale;
            const subSteps = Math.max(1, Math.ceil(totalSimDt / 0.045));
            const stepDt = totalSimDt / subSteps;
            const stepHours = stepDt * 0.05; // 1x: 1 real sec = 3 sim min (20s = 1 sim hr)
            for (let s = 0; s < subSteps; s++) {
                updateSimulation(stepHours, stepDt, waveTime);
            }
            updateWorldWakeParticles(totalSimDt);
            LightRotorPivot.rotation.y += stepDt * 0.72 * subSteps;
        }
        updateGrillSmoke(dt * (isPlaying ? Math.min(3.0, timeScale) : 0.4));
        if (window.updateLivingPort) window.updateLivingPort(dt, isPlaying ? timeScale : 0);

        if (camAnim) {
            camAnim.t = Math.min(1.0, camAnim.t + dt * 1.45);
            const ease = 1.0 - Math.pow(1.0 - camAnim.t, 3);
            camera.position.lerpVectors(camAnim.startPos, camAnim.endPos, ease);
            controls.target.lerpVectors(camAnim.startTarget, camAnim.endTarget, ease);
            if (camAnim.t >= 1.0) camAnim = null;
        }

        controls.update();
        renderer.render(scene, camera);
        requestAnimationFrame(render);
    }
    requestAnimationFrame(render);

    // -------------------------------------------------------------
    // 17. RAYCASTING & VESSEL TOOLTIP
    // -------------------------------------------------------------
    const raycaster = new THREE.Raycaster();
    const mouse = new THREE.Vector2();
    const tooltip = document.getElementById('vessel-tooltip');

    window.addEventListener('mousemove', (e) => {
        if (document.body.classList.contains('hud-hidden')) return;
        mouse.x = (e.clientX / window.innerWidth) * 2 - 1;
        mouse.y = -(e.clientY / window.innerHeight) * 2 + 1;
        raycaster.setFromCamera(mouse, camera);

        const activeMeshes = [];
        vessels.forEach(v => { if (v.mesh.visible) activeMeshes.push(v.mesh); });
        bancas.forEach(b => { if (b.mesh.visible) activeMeshes.push(b.mesh); });

        const intersects = raycaster.intersectObjects(activeMeshes, true);
        if (intersects.length > 0) {
            let hitGroup = intersects[0].object;
            while (hitGroup.parent && hitGroup.parent !== scene) hitGroup = hitGroup.parent;

            const foundMedium = vessels.find(v => v.mesh === hitGroup);
            const foundBanca = bancas.find(b => b.mesh === hitGroup);
            const badge = document.getElementById('tt-vessel-badge');

            if (foundMedium) {
                document.getElementById('tt-vessel-name').textContent = foundMedium.name;
                document.getElementById('tt-vessel-type').textContent = foundMedium.type + ' · ' + foundMedium.tier;
                document.getElementById('tt-vessel-gt').textContent = foundMedium.gt + ' GT';
                document.getElementById('tt-vessel-draft').textContent = foundMedium.draft + 'm';
                document.getElementById('tt-vessel-cargo').textContent = Math.round(foundMedium.cargo) + ' / ' + foundMedium.maxCargo + ' banyeras';
                document.getElementById('tt-vessel-bar').style.width = Math.min(100, Math.round((foundMedium.cargo / Math.max(1, foundMedium.maxCargo)) * 100)) + '%';

                if (foundMedium.state === 'Unloading at Wharf') {
                    badge.textContent = 'Docked'; badge.style.color = 'var(--hud-emerald)';
                    document.getElementById('tt-vessel-state').textContent = foundMedium.assignedBerth ? foundMedium.assignedBerth.name : 'Wharf';
                    document.getElementById('tt-vessel-timer').textContent = Math.ceil(foundMedium.remainingSec) + 's left';
                } else if (foundMedium.state === 'Waiting at Anchorage') {
                    badge.textContent = 'Anchored'; badge.style.color = 'var(--hud-amber)';
                    document.getElementById('tt-vessel-state').textContent = foundMedium.servicedByBanca ? 'Lightering Active' : 'Outer Bay Hold';
                    document.getElementById('tt-vessel-timer').textContent = Math.round(foundMedium.cargo) + ' crates aboard';
                } else {
                    badge.textContent = 'Transit'; badge.style.color = 'var(--hud-accent)';
                    document.getElementById('tt-vessel-state').textContent = foundMedium.state;
                    document.getElementById('tt-vessel-timer').textContent = 'Underway';
                }

                tooltip.style.left = Math.min(window.innerWidth - 295, e.clientX) + 'px';
                tooltip.style.top = Math.min(window.innerHeight - 185, e.clientY) + 'px';
                tooltip.style.display = 'block';
                return;
            } else if (foundBanca) {
                document.getElementById('tt-vessel-name').textContent = foundBanca.name;
                document.getElementById('tt-vessel-type').textContent = foundBanca.type;
                document.getElementById('tt-vessel-gt').textContent = foundBanca.gt + ' GT';
                document.getElementById('tt-vessel-draft').textContent = foundBanca.draft + 'm';
                document.getElementById('tt-vessel-cargo').textContent = foundBanca.cargo + ' / ' + foundBanca.maxCargo + ' banyeras';
                document.getElementById('tt-vessel-bar').style.width = Math.min(100, Math.round((foundBanca.cargo / foundBanca.maxCargo) * 100)) + '%';
                badge.textContent = foundBanca.role === 'tender' ? 'Tender' : 'Banca';
                badge.style.color = 'var(--hud-accent)';
                document.getElementById('tt-vessel-state').textContent = foundBanca.state.replace(/_/g, ' ');
                document.getElementById('tt-vessel-timer').textContent = foundBanca.cargo + ' banyeras';

                tooltip.style.left = Math.min(window.innerWidth - 295, e.clientX) + 'px';
                tooltip.style.top = Math.min(window.innerHeight - 185, e.clientY) + 'px';
                tooltip.style.display = 'block';
                return;
            }
        }
        tooltip.style.display = 'none';
    });

    // -------------------------------------------------------------
    // 18. UI CONTROLS, THEME SWITCHER & NAVIGATION
    // -------------------------------------------------------------
    const btnPlay = document.getElementById('btn-play');
    btnPlay.addEventListener('click', () => {
        isPlaying = !isPlaying;
        btnPlay.textContent = isPlaying ? 'Pause' : 'Play';
        btnPlay.className = isPlaying ? 'hud-btn primary' : 'hud-btn';
    });

    const skyPresets = [5.6, 11.5, 17.8, 22.5];
    let skyPresetIdx = 0;
    document.getElementById('clock-cycle-btn').addEventListener('click', () => {
        skyPresetIdx = (skyPresetIdx + 1) % skyPresets.length;
        simTime = skyPresets[skyPresetIdx];
        updateAtmosphere(simTime);
    });

    document.querySelectorAll('.time-chip').forEach(btn => {
        btn.addEventListener('click', () => {
            simTime = parseFloat(btn.dataset.hour);
            updateAtmosphere(simTime);
        });
    });

    function setHudTheme(mode) {
        const isLight = mode === 'light';
        document.body.classList.toggle('light-hud', isLight);
        document.querySelectorAll('.theme-chip').forEach(c => {
            c.classList.toggle('active', c.dataset.theme === mode);
        });
    }

    document.getElementById('btn-theme-toggle').addEventListener('click', () => {
        setHudTheme(document.body.classList.contains('light-hud') ? 'dark' : 'light');
    });
    document.querySelectorAll('.theme-chip').forEach(btn => {
        btn.addEventListener('click', () => setHudTheme(btn.dataset.theme));
    });

    document.querySelectorAll('.cam-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.cam-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            flyToPreset(btn.dataset.cam);
        });
    });

    const helpPop = document.getElementById('controls-popover');
    document.getElementById('btn-help-controls').addEventListener('click', (e) => {
        e.stopPropagation();
        helpPop.classList.toggle('open');
    });
    window.addEventListener('click', () => helpPop.classList.remove('open'));

    document.getElementById('btn-reset').addEventListener('click', () => {
        simTime = 5.6;
        totalCratesLanded = 0;
        completedVesselCount = 0;
        updateAtmosphere(simTime);
        initFleet();
    });

    document.querySelectorAll('.speed-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.speed-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            timeScale = parseFloat(btn.dataset.speed);
        });
    });

    document.getElementById('btn-open-settings').addEventListener('click', () => {
        document.getElementById('modal-settings').style.display = 'flex';
    });
    document.getElementById('btn-open-analytics').addEventListener('click', () => {
        document.getElementById('modal-analytics').style.display = 'flex';
    });
    document.querySelectorAll('.modal-close').forEach(btn => {
        btn.addEventListener('click', () => {
            document.getElementById(btn.dataset.target).style.display = 'none';
        });
    });
    window.addEventListener('click', (e) => {
        if (e.target.classList.contains('modal-overlay')) e.target.style.display = 'none';
    });

    document.querySelectorAll('.modal-tab-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.modal-tab-btn').forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            btn.classList.add('active');
            document.getElementById(btn.dataset.tab).classList.add('active');
        });
    });

    const slMediumFleet = document.getElementById('sl-medium-fleet');
    slMediumFleet.addEventListener('input', (e) => {
        targetTotalMediumFleet = parseInt(e.target.value, 10);
        document.getElementById('val-medium-fleet').textContent = targetTotalMediumFleet + ' craft';
        initFleet();
    });

    const slBancasFleet = document.getElementById('sl-bancas-fleet');
    slBancasFleet.addEventListener('input', (e) => {
        targetTotalBancas = parseInt(e.target.value, 10);
        document.getElementById('val-bancas-fleet').textContent = targetTotalBancas + ' craft';
        initFleet();
    });

    const slUnloadScale = document.getElementById('sl-unload-scale');
    slUnloadScale.addEventListener('input', (e) => {
        unloadDurationScale = parseFloat(e.target.value);
        document.getElementById('val-unload-scale').textContent = (unloadDurationScale * 5).toFixed(0) + '–' + (unloadDurationScale * 12).toFixed(0) + 's';
    });

    const slBerths = document.getElementById('sl-berths');
    slBerths.addEventListener('input', (e) => {
        numBerths = parseInt(e.target.value, 10);
        document.getElementById('val-berths').textContent = numBerths + ' berths';
        initBerths();
        initFleet();
    });

    const slWaveScale = document.getElementById('sl-wave-scale');
    slWaveScale.addEventListener('input', (e) => {
        waveScale = parseFloat(e.target.value);
        waterUniforms.uWaveScale.value = waveScale;
        document.getElementById('val-wave-scale').textContent = waveScale.toFixed(1) + 'x';
    });

    const chkTide = document.getElementById('chk-tide');
    chkTide.addEventListener('change', (e) => { tideLockActive = e.target.checked; });

    document.querySelectorAll('.preset-card').forEach(card => {
        card.addEventListener('click', () => {
            document.querySelectorAll('.preset-card').forEach(c => c.classList.remove('active'));
            card.classList.add('active');
            const p = card.dataset.preset;
            const badge = document.getElementById('badge-scenario');

            if (p === 'baseline') {
                numBerths = 13; targetTotalMediumFleet = 12; targetTotalBancas = 8; unloadDurationScale = 3.0; tideLockActive = true; staggeredScheduleActive = false;
                badge.textContent = 'Baseline · 13 Berths';
            } else if (p === 'staggered') {
                numBerths = 13; targetTotalMediumFleet = 12; targetTotalBancas = 8; unloadDurationScale = 2.4; tideLockActive = true; staggeredScheduleActive = true;
                badge.textContent = 'Recommended · Staggered';
            } else if (p === 'expansion') {
                numBerths = 16; targetTotalMediumFleet = 12; targetTotalBancas = 8; unloadDurationScale = 3.0; tideLockActive = true; staggeredScheduleActive = false;
                badge.textContent = 'Capacity Option · 16 Berths';
            } else if (p === 'combined') {
                numBerths = 16; targetTotalMediumFleet = 12; targetTotalBancas = 8; unloadDurationScale = 2.4; tideLockActive = true; staggeredScheduleActive = true;
                badge.textContent = 'Combined · Staggered + 16';
            }
            slBerths.value = numBerths;
            document.getElementById('val-berths').textContent = numBerths + ' berths';
            slMediumFleet.value = targetTotalMediumFleet;
            document.getElementById('val-medium-fleet').textContent = targetTotalMediumFleet + ' craft';
            slBancasFleet.value = targetTotalBancas;
            document.getElementById('val-bancas-fleet').textContent = targetTotalBancas + ' craft';
            slUnloadScale.value = unloadDurationScale;
            document.getElementById('val-unload-scale').textContent = (unloadDurationScale * 5).toFixed(0) + '–' + (unloadDurationScale * 12).toFixed(0) + 's';
            chkTide.checked = tideLockActive;
            initBerths();
            initFleet();
        });
    });

    function setHudHidden(hidden) {
        document.body.classList.toggle('hud-hidden', hidden);
        if (hidden) tooltip.style.display = 'none';
    }
    document.getElementById('btn-hide-hud').addEventListener('click', () => setHudHidden(true));
    document.getElementById('btn-screenshot-mode').addEventListener('click', () => {
        document.getElementById('modal-analytics').style.display = 'none';
        setHudHidden(true);
    });
    document.getElementById('hud-restore-btn').addEventListener('click', () => setHudHidden(false));
    window.addEventListener('keydown', (e) => { if (e.key === 'Escape') setHudHidden(false); });

    document.getElementById('btn-open-full-report').addEventListener('click', () => {
        const btn = document.getElementById('btn-open-full-report');
        if (btn) btn.textContent = 'Opening SimPy Report...';

        // 1. Primary path: trigger native same-tab Streamlit navigation bridge on parent/top frame
        //    (avoids Chromium blocking window.top.location when sandbox omits allow-top-navigation)
        const hostFrames = [window.parent, window.top];
        for (let i = 0; i < hostFrames.length; i++) {
            try {
                const win = hostFrames[i];
                const hostDoc = win && win.document;
                if (!hostDoc) continue;
                const bridgeBtn = hostDoc.querySelector('.st-key-nav_report_bridge button')
                    || Array.from(hostDoc.querySelectorAll('button')).find(
                        b => (b.innerText || '').includes('Open Full SimPy Research Report')
                    );
                if (bridgeBtn) {
                    bridgeBtn.click();
                    return;
                }
            } catch (err) { /* Cross-origin host frame, try next */ }
        }

        // 2. Fallback: resolve host URL and open in a new tab (permitted by allow-popups-to-escape-sandbox)
        let targetUrl = '?view=report';
        for (let i = 0; i < hostFrames.length; i++) {
            try {
                const href = hostFrames[i] && hostFrames[i].location && hostFrames[i].location.href;
                if (href && !href.startsWith('about:') && !href.startsWith('blob:')) {
                    const url = new URL(href);
                    url.searchParams.set('view', 'report');
                    targetUrl = url.toString();
                    break;
                }
            } catch (err) { /* Cross-origin */ }
        }
        if (targetUrl === '?view=report' && document.referrer && !document.referrer.startsWith('about:')) {
            try {
                const url = new URL(document.referrer);
                url.searchParams.set('view', 'report');
                targetUrl = url.toString();
            } catch (err) {}
        }
        window.open(targetUrl, '_blank', 'noopener');
        if (btn) setTimeout(() => { btn.innerHTML = 'Open Full SimPy Research Report &rarr;'; }, 1200);
    });

    window.addEventListener('resize', () => {
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
    });
})();
</script>
</body>
</html>
"""
    return html_doc.replace("__POLICY_MATRIX_ROWS__", policy_tbody_html)