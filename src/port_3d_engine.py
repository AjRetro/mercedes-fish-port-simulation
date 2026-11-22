# src/port_3d_engine.py
"""
Interactive 3D Discrete-Event Simulation (DES) Digital Twin Engine
for Mercedes Fish Port (Pandawan Port), Mercedes, Camarines Norte.

Visual & Architectural Fidelity Edition:
- Authentic Pandawan Fish Market Pavilion (blue roof, maroon/cream two-tone columns,
  exposed timber trusses, hanging red weighing scales, insulated coolers, banyera basins)
- Waterfront Seafood Grilling Station & Kainan (charcoal ihawan, exhaust hood, rising smoke)
- Customer Parking Lot, Delivery Truck Loading Bay, Wheel Stops, Yellow A-Frame Barricade,
  Orange Tire-Base Rope Stanchions, and Port Entry / Exit Guard Gates with Access Road
- Zero changes to DES queueing math, 3-DOF non-holonomic kinematics, half-space collisions,
  tidal depth gating, or fleet behavior
"""


def generate_3d_digital_twin_html() -> str:
    """Generates the self-contained, 100% full-screen 3D WebGL Digital Twin HTML page."""
    return r"""<!DOCTYPE html>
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
        <span class="dock-label">Banyera Landed</span>
        <div class="dock-main">
            <span id="kpi-crates-count" class="dock-val" style="color:var(--hud-emerald);">1,420</span>
        </div>
        <span class="dock-sub"><span id="kpi-quality-score">96.4</span>% freshness</span>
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
                        <div class="preset-desc">13 medium berths, 12 commercial vessels, 8 shuttle bancas, and 1.8m low-tide draft lock.</div>
                    </div>

                    <div class="preset-card" data-preset="interventionA">
                        <span class="preset-tag" style="color:var(--hud-emerald);">Intervention A</span>
                        <div class="preset-name">2. Wharf Expansion &amp; Winches</div>
                        <div class="preset-desc">Expands capacity to 16 berths and adds mechanical offloading winches (+50% faster discharge).</div>
                    </div>

                    <div class="preset-card" data-preset="interventionB">
                        <span class="preset-tag" style="color:var(--hud-amber);">Intervention B</span>
                        <div class="preset-name">3. Estuarine Channel Dredging</div>
                        <div class="preset-desc">Deepens channel bathymetry to 3.5m, removing low-tide draft restrictions for direct berthing.</div>
                    </div>

                    <div class="preset-card" data-preset="interventionC">
                        <span class="preset-tag" style="color:#A78BFA;">Intervention C</span>
                        <div class="preset-name">4. Staggered Bulungan Windows</div>
                        <div class="preset-desc">Distributes morning auction landing schedules to smooth peak vessel arrivals.</div>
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
                    <div class="live-box-label">Berth Occupancy</div>
                    <div id="live-util" class="live-box-val">0.0%</div>
                </div>
                <div class="live-box">
                    <div class="live-box-label">Banyeras Landed</div>
                    <div id="live-crates" class="live-box-val" style="color:var(--hud-emerald);">1,420</div>
                </div>
                <div class="live-box">
                    <div class="live-box-label">Catch Freshness</div>
                    <div id="live-fresh" class="live-box-val">96.4%</div>
                </div>
            </div>

            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>Scenario Architecture</th>
                            <th class="num">Mean Wait (Wq)</th>
                            <th class="num">Turnaround</th>
                            <th class="num">Berth Util (&rho;)</th>
                            <th class="num">Weekly Spoilage</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td style="font-weight:600; color:var(--hud-text);">1. Baseline Port Operations</td>
                            <td class="num" style="color:var(--hud-amber);">1.85 &plusmn; 0.18h</td>
                            <td class="num">3.80 hrs</td>
                            <td class="num">78.4%</td>
                            <td class="num" style="color:var(--hud-rose);">PHP 740,000</td>
                        </tr>
                        <tr>
                            <td style="font-weight:600; color:var(--hud-emerald);">2. Wharf Expansion (16 Berths)</td>
                            <td class="num">0.72 &plusmn; 0.08h</td>
                            <td class="num">2.10 hrs</td>
                            <td class="num">52.1%</td>
                            <td class="num" style="color:var(--hud-emerald);">PHP 240,000</td>
                        </tr>
                        <tr>
                            <td style="font-weight:600; color:var(--hud-amber);">3. Channel Dredging (3.5m)</td>
                            <td class="num">0.45 &plusmn; 0.05h</td>
                            <td class="num">1.75 hrs</td>
                            <td class="num">46.2%</td>
                            <td class="num" style="color:var(--hud-emerald);">PHP 160,000</td>
                        </tr>
                        <tr>
                            <td style="font-weight:600; color:#A78BFA;">4. Staggered Bulungan Schedule</td>
                            <td class="num">0.98 &plusmn; 0.11h</td>
                            <td class="num">2.50 hrs</td>
                            <td class="num">61.5%</td>
                            <td class="num" style="color:var(--hud-emerald);">PHP 310,000</td>
                        </tr>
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
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.75));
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
        wharf:      { pos: new THREE.Vector3(36, 40, 74),    target: new THREE.Vector3(-42, 6, -6) },
        market:     { pos: new THREE.Vector3(-118, 28, 96),  target: new THREE.Vector3(-64, 8, 22) },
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
    sunLight.shadow.mapSize.width = 2048;
    sunLight.shadow.mapSize.height = 2048;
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

    const waterGeo = new THREE.PlaneGeometry(1500, 1500, 100, 100);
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

    // Wharf edge pilings & yellow safety curb along X = -35.0
    const fenderMat = new THREE.MeshStandardMaterial({ color: 0x0F172A, roughness: 0.9 });
    const pilingGeo = new THREE.CylinderGeometry(0.65, 0.65, 6.2, 8);
    for (let pz = -124; pz <= 124; pz += 12) {
        const piling = new THREE.Mesh(pilingGeo, fenderMat);
        piling.position.set(-34.7, 2.4, pz);
        scene.add(piling);
    }
    const hazardLip = new THREE.Mesh(
        new THREE.BoxGeometry(0.8, 0.22, 260),
        new THREE.MeshStandardMaterial({ color: 0xEAB308, roughness: 0.6 })
    );
    hazardLip.position.set(-35.4, DECK_Y + 0.11, 0);
    scene.add(hazardLip);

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

            const mLight = new THREE.PointLight(0xFDE68A, 1.5, 44, 1.6);
            mLight.position.set(0, 5.8, cz);
            pavilionGroup.add(mLight);
            harborFloodLights.push(mLight);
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

    // Interior Fish Market Props: Insulated Coolers (Orange, Red, Teal, Styro), Banyera Basins, Hanging Scales & Traders
    const coolerOrange = new THREE.MeshStandardMaterial({ color: 0xF97316, roughness: 0.55 });
    const coolerBrick  = new THREE.MeshStandardMaterial({ color: 0xB91C1C, roughness: 0.6 });
    const coolerTeal   = new THREE.MeshStandardMaterial({ color: 0x0F766E, roughness: 0.55 });
    const coolerWhite  = new THREE.MeshStandardMaterial({ color: 0xF1F5F9, roughness: 0.85 });
    const basinRed     = new THREE.MeshStandardMaterial({ color: 0xDC2626, roughness: 0.45 });
    const basinBlue    = new THREE.MeshStandardMaterial({ color: 0x2563EB, roughness: 0.45 });
    const fishSilver   = new THREE.MeshStandardMaterial({ color: 0xCBD5E1, metalness: 0.65, roughness: 0.25 });
    const scaleDialMat = new THREE.MeshBasicMaterial({ color: 0xF8FAFC });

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

        // Hanging red circular spring weighing scale every second bay
        if (Math.abs(iz) % 22 === 0) {
            const chain = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 3.8, 4), fenderMat);
            chain.position.set(3.6, 5.6, iz);
            pavilionGroup.add(chain);

            const scaleBody = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.24, 12), basinRed);
            scaleBody.rotation.z = Math.PI / 2;
            scaleBody.position.set(3.6, 3.5, iz);
            pavilionGroup.add(scaleBody);

            const dial = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.26, 12), scaleDialMat);
            dial.rotation.z = Math.PI / 2;
            dial.position.set(3.6, 3.5, iz);
            pavilionGroup.add(dial);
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

    for (let pi = 0; pi < 18; pi++) {
        const px = -2.2 + (pi % 4) * 3.2;
        const pz = -58 + pi * 6.8;
        addPerson(pavilionGroup, px, 0.65, pz, shirtPalette[pi % shirtPalette.length], pi * 1.1);
    }

    // Concrete wheel stops lining the parking side of the Pandawan Pavilion (from photo)
    const wheelStopGeo = new THREE.BoxGeometry(0.75, 0.42, 2.2);
    for (let wz = -70; wz <= 68; wz += 5.5) {
        const ws = new THREE.Mesh(wheelStopGeo, concreteMat);
        ws.position.set(-73.5, DECK_Y + 0.21, -16 + wz);
        scene.add(ws);
    }

    // --- 7C. WATERFRONT SEAFOOD GRILLING STATION & KAINAN ("MANANG'S KAINAN / IHAWAN") ---
    // Positioned at Southern Wharf End beside Small Boat Landing (matching satellite view!)
    const kainanGroup = new THREE.Group();
    kainanGroup.position.set(-60, DECK_Y, 96);
    scene.add(kainanGroup);

    const kainanDeck = new THREE.Mesh(new THREE.BoxGeometry(26, 0.5, 34), new THREE.MeshStandardMaterial({ color: 0x78716C, roughness: 0.85 }));
    kainanDeck.position.set(0, 0.25, 0);
    kainanDeck.receiveShadow = true;
    kainanGroup.add(kainanDeck);

    // Warm tropical dining roof (terracotta/rust coastal roofing)
    const kainanRoofMat = new THREE.MeshStandardMaterial({ color: 0x9A3412, roughness: 0.55, metalness: 0.25 });
    const kainanRoof = new THREE.Mesh(new THREE.BoxGeometry(27, 0.4, 35), kainanRoofMat);
    kainanRoof.position.set(0, 6.2, 0);
    kainanRoof.rotation.z = -0.09;
    kainanRoof.castShadow = true;
    kainanGroup.add(kainanRoof);

    // Timber posts supporting the Kainan roof
    const kPostGeo = new THREE.CylinderGeometry(0.24, 0.26, 6.0, 6);
    for (const kx of [-11.5, 0, 11.5]) {
        for (const kz of [-15, 0, 15]) {
            if (kx === 0 && kz === 0) continue;
            const post = new THREE.Mesh(kPostGeo, timberMat);
            post.position.set(kx, 3.1, kz);
            post.castShadow = true;
            kainanGroup.add(post);
        }
    }

    // Back Kitchen Counter & Display Glass
    const counterBase = new THREE.Mesh(new THREE.BoxGeometry(3.2, 1.6, 18), creamMat);
    counterBase.position.set(-9.5, 1.05, -2);
    kainanGroup.add(counterBase);
    const counterTop = new THREE.Mesh(new THREE.BoxGeometry(3.5, 0.16, 18.2), maroonMat);
    counterTop.position.set(-9.5, 1.9, -2);
    kainanGroup.add(counterTop);

    // Dedicated Charcoal Grilling Station (Ihawan) with Glowing Embers & Chimney Hood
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

    // Exhaust Hood & Vertical Metal Chimney Flue
    const hood = new THREE.Mesh(new THREE.ConeGeometry(2.8, 1.8, 4), steelMat);
    hood.rotation.y = Math.PI / 4;
    hood.position.y = 4.2;
    grillGroup.add(hood);

    const chimney = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.48, 4.6, 8), steelMat);
    chimney.position.y = 6.9;
    grillGroup.add(chimney);

    const grillGlow = new THREE.PointLight(0xFB923C, 2.2, 26, 1.6);
    grillGlow.position.set(0, 2.4, 0);
    grillGroup.add(grillGlow);
    harborFloodLights.push(grillGlow);

    // Waterfront Wooden Dining Tables & Benches + Diners
    const woodTableMat = new THREE.MeshStandardMaterial({ color: 0x92400E, roughness: 0.75 });
    const dTableGeo = new THREE.BoxGeometry(2.6, 0.16, 4.2);
    const dBenchGeo = new THREE.BoxGeometry(0.65, 0.14, 4.0);
    [[-1.5, -9], [5.8, -9], [-1.5, 0], [5.8, 0], [-1.5, 9]].forEach((pos, idx) => {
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
        if (idx % 2 === 0) addPerson(kainanGroup, pos[0] + 1.85, 0.5, pos[1], shirtPalette[(idx + 2) % 6], -Math.PI / 2);
    });

    // Kainan Warm Dining Lantern & Signboard
    const kainanLight = new THREE.PointLight(0xFBBF24, 2.4, 52, 1.4);
    kainanLight.position.set(0, 5.2, 0);
    kainanGroup.add(kainanLight);
    harborFloodLights.push(kainanLight);

    const kainanSignTex = createSignTexture('PALUTO & IHAWAN', 'FRESH GRILL · KAINAN', '#7C2D12', '#FBBF24', '#FEF3C7');
    const kainanSign = new THREE.Mesh(new THREE.PlaneGeometry(11.5, 2.6), new THREE.MeshBasicMaterial({ map: kainanSignTex }));
    kainanSign.rotation.y = Math.PI / 2;
    kainanSign.position.set(13.2, 5.4, 0);
    kainanGroup.add(kainanSign);

    const kainanSignBack = new THREE.Mesh(new THREE.PlaneGeometry(11.5, 2.6), new THREE.MeshBasicMaterial({ map: kainanSignTex }));
    kainanSignBack.rotation.y = -Math.PI / 2;
    kainanSignBack.position.set(-13.2, 5.4, 0);
    kainanGroup.add(kainanSignBack);

    // Rising Grill Smoke Particle Pool (soft drifting charcoal smoke above the ihawan chimney)
    const smokeOrigin = new THREE.Vector3(-52.5, DECK_Y + 9.8, 107.5);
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

    function addDeliveryTruck(x, z, rotY, cabHex) {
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

    function addTricycle(x, z, rotY, colorHex) {
        const g = new THREE.Group();
        g.position.set(x, DECK_Y, z);
        g.rotation.y = rotY;
        const sidecar = new THREE.Mesh(new THREE.BoxGeometry(1.2, 1.45, 2.1), new THREE.MeshStandardMaterial({ color: colorHex, roughness: 0.45 }));
        sidecar.position.set(0.6, 1.05, 0);
        sidecar.castShadow = true;
        g.add(sidecar);
        const moto = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.85, 2.1), wheelMat);
        moto.position.set(-0.45, 0.75, 0);
        g.add(moto);
        scene.add(g);
    }

    // Delivery trucks staged near Pandawan fish market loading bay
    addDeliveryTruck(-82, -32, -Math.PI / 2, 0x0284C7);
    addDeliveryTruck(-82, -10, -Math.PI / 2, 0xDC2626);
    addDeliveryTruck(-82, 12,  -Math.PI / 2, 0x1E293B);

    // Customer cars & local tricycles parked neatly in customer parking stalls
    addCustomerCar(-106, -65, Math.PI / 2, 0xE2E8F0);
    addCustomerCar(-106, -48, Math.PI / 2, 0x334155);
    addCustomerCar(-106, -22, Math.PI / 2, 0x1D4ED8);
    addCustomerCar(-106, 4,   Math.PI / 2, 0xB91C1C);
    addCustomerCar(-106, 21,  Math.PI / 2, 0xCBD5E1);
    addCustomerCar(-106, 46,  Math.PI / 2, 0x0F766E);
    addCustomerCar(-106, 63,  Math.PI / 2, 0x475569);

    addTricycle(-106, 72, Math.PI / 2, 0xEAB308);
    addTricycle(-106, 78, Math.PI / 2, 0x0284C7);
    addTricycle(-83,  72, 0.2,         0x10B981);
    addTricycle(-83,  80, -0.1,        0xF97316);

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

    // Build Port Entry & Exit Gate Arches with Guardhouses & Striped Boom Barriers
    function addPortGate(x, z, title, accentHex) {
        const g = new THREE.Group();
        g.position.set(x, DECK_Y, z);

        // Two concrete gate pillars
        for (const gz of [-7.8, 7.8]) {
            const pBot = new THREE.Mesh(new THREE.BoxGeometry(1.5, 2.4, 1.5), maroonMat);
            pBot.position.set(0, 1.2, gz); g.add(pBot);
            const pTop = new THREE.Mesh(new THREE.BoxGeometry(1.4, 4.4, 1.4), creamMat);
            pTop.position.set(0, 4.6, gz); g.add(pTop);
        }

        // Overhead Steel Arch Beam + Readable Signboard
        const beam = new THREE.Mesh(new THREE.BoxGeometry(1.2, 1.8, 17.5), steelMat);
        beam.position.set(0, 7.2, 0);
        beam.castShadow = true;
        g.add(beam);

        const sTex = createSignTexture(title, 'MERCEDES FISH PORT', '#0F172A', accentHex, '#F8FAFC');
        const sMat = new THREE.MeshBasicMaterial({ map: sTex });
        const sOut = new THREE.Mesh(new THREE.PlaneGeometry(11.5, 2.2), sMat);
        sOut.rotation.y = -Math.PI / 2; sOut.position.set(-0.65, 7.2, 0); g.add(sOut);
        const sIn = new THREE.Mesh(new THREE.PlaneGeometry(11.5, 2.2), sMat);
        sIn.rotation.y = Math.PI / 2; sIn.position.set(0.65, 7.2, 0); g.add(sIn);

        // Guardhouse Booth
        const guard = new THREE.Mesh(new THREE.BoxGeometry(3.2, 3.2, 3.2), creamMat);
        guard.position.set(0, 1.6, -10.4);
        guard.castShadow = true;
        g.add(guard);
        const gRoof = new THREE.Mesh(new THREE.BoxGeometry(3.8, 0.35, 3.8), marketRoofMat);
        gRoof.position.set(0, 3.35, -10.4);
        g.add(gRoof);

        // Raised Striped Boom Barrier
        const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 6.2, 6), towerRedMat);
        boom.position.set(0, 3.2, -5.2);
        boom.rotation.x = 0.65;
        g.add(boom);

        scene.add(g);
    }

    addPortGate(-118, -96, 'PORT ENTRY', '#34D399');
    addPortGate(-118, 96,  'PORT EXIT',  '#F59E0B');

    // Perimeter Concrete Security Fence separating Port Compound from Town Road
    const fenceMat = new THREE.MeshStandardMaterial({ color: 0x94A3B8, roughness: 0.8 });
    const fenceMid = new THREE.Mesh(new THREE.BoxGeometry(0.6, 2.4, 168), fenceMat);
    fenceMid.position.set(-118, DECK_Y + 1.2, 0);
    scene.add(fenceMid);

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

        const pLight = new THREE.PointLight(0xFBBF24, 2.0, 82, 1.4);
        pLight.position.set(3.2 * armDirX, 13.4, 0);
        mast.add(pLight);
        harborFloodLights.push(pLight);

        const sprite = new THREE.Sprite(new THREE.SpriteMaterial({
            map: warmLampGlowTex, color: 0xFDE68A, transparent: true, opacity: 0.7,
            blending: THREE.AdditiveBlending, depthWrite: false
        }));
        sprite.position.set(2.8 * armDirX, 13.9, 0);
        sprite.scale.set(9.0, 9.0, 1);
        mast.add(sprite);
        harborLampSprites.push(sprite);

        scene.add(mast);
    }

    [-92, -46, 0, 46, 98].forEach(zPos => addHarborLightMast(-38.5, zPos, 1));
    [-70, 10, 78].forEach(zPos => addHarborLightMast(-114, zPos, 1));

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

        const minZ = -110.0, maxZ = 76.0;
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
    const sharedWhiteMat    = new THREE.MeshStandardMaterial({ color: 0xF8FAFC, roughness: 0.38 });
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

    function updateAtmosphere(hour) {
        const sunAngle = ((hour - 6.0) / 12.0) * Math.PI;
        const elev = Math.sin(sunAngle);
        const azim = Math.cos(sunAngle);

        const sunVec = new THREE.Vector3(azim * 0.92, Math.max(-0.25, elev * 0.88), -0.36).normalize();
        skyUniforms.uSunDir.value.copy(sunVec);
        waterUniforms.uSunDir.value.copy(sunVec);
        sunLight.position.copy(sunVec).multiplyScalar(280);

        const topCol = new THREE.Color(), horCol = new THREE.Color(), sunCol = new THREE.Color();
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
    let totalCratesLanded = 1420;
    let targetTotalMediumFleet = 12;
    let targetTotalBancas = 8;
    let unloadDurationScale = 3.0;

    const vessels = [], bancas = [];

    function rollCatchLoad() {
        const r = Math.random();
        let banyeras, durationSec, tier;
        if (r < 0.35) { banyeras = Math.floor(30 + Math.random() * 61); durationSec = 13 + Math.random() * 3; tier = 'Light Catch'; }
        else if (r < 0.75) { banyeras = Math.floor(100 + Math.random() * 101); durationSec = 22 + Math.random() * 5; tier = 'Medium Catch'; }
        else { banyeras = Math.floor(210 + Math.random() * 171); durationSec = 32 + Math.random() * 7; tier = 'Heavy Catch'; }
        durationSec *= (unloadDurationScale / 3.0);
        return { banyeras: banyeras, maxCargo: banyeras, targetSec: durationSec, tier: tier };
    }

    function computeFishingDuration(hour) {
        if (hour >= 4.0 && hour <= 9.5) return 22 + Math.random() * 28;
        if (hour >= 11.0 && hour <= 16.0) return 75 + Math.random() * 65;
        return 40 + Math.random() * 40;
    }

    function initFleet() {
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

        const initialDockedCount = Math.min(4, Math.floor(numBerths * 0.35), targetTotalMediumFleet);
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
                deepSeaTargetX: 290, deepSeaTargetZ: 0, holdX: 115, holdZ: 0, wakeTimer: 0, spawnScale: 1.0
            };

            if (i < initialDockedCount) {
                const bIdx = Math.min(BERTH_SLOTS.length - 1, Math.floor((i + 0.5) * (BERTH_SLOTS.length / initialDockedCount)));
                const b = BERTH_SLOTS[bIdx];
                b.occupiedBy = v.name;
                v.assignedBerth = b;
                v.isDocked = true;
                v.state = 'Unloading at Wharf';
                v.mesh.position.set(b.dockX, 0, b.z);
                const initProg = 0.2 + (i / Math.max(1, initialDockedCount)) * 0.65;
                v.unloadTimer = v.totalUnloadSec * (1.0 - initProg);
                v.cargo = Math.round(v.maxCargo * (1.0 - initProg));
                v.remainingSec = v.unloadTimer;
                v.departureDelay = 1.5 + Math.random() * 2.5;
                updateVesselCrateVisuals(v);
            } else if (i < initialDockedCount + 3) {
                const k = i - initialDockedCount;
                v.state = 'Waiting at Anchorage';
                v.holdX = 108 + k * 18;
                v.holdZ = -48 + k * 48;
                v.mesh.position.set(v.holdX, 0, v.holdZ);
                v.baseAnchorHeading = -Math.PI / 2 + (k - 1) * 0.15;
                v.heading = v.baseAnchorHeading;
                v.mesh.rotation.y = v.heading;
                v.wait = 0.4 + k * 0.5;
                updateVesselCrateVisuals(v);
            } else {
                v.state = 'AT_SEA_FISHING';
                v.mesh.visible = false;
                v.fishingTimer = 4.0 + (i - initialDockedCount - 3) * 9.0;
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
                mesh: bMesh, state: isTender ? 'patrolling' : 'to_wharf', targetBoat: null,
                landingSlotIdx: i % BANCA_LANDING_SPOTS.length,
                patrolTargetX: 95 + Math.random() * 55, patrolTargetZ: -55 + Math.random() * 110,
                cargo: isTender ? 0 : Math.floor(15 + Math.random() * 20), maxCargo: 40,
                heading: -Math.PI / 2, turnRate: 0, speed: 3.5, maxSpeed: 17.5, acceleration: 3.6, brakingDistance: 12.0,
                isSmallBoat: true, isDocked: false, bobOffset: Math.random() * Math.PI * 2,
                laneOffset: (Math.random() - 0.5) * 8.0, transferTimer: 0, unloadTimer: 0,
                castOffTargetX: -12, castOffTargetZ: 90, seaTimer: 0, wakeTimer: 0
            };

            if (i < 2) {
                const slot = BANCA_LANDING_SPOTS[i % BANCA_LANDING_SPOTS.length];
                b.mesh.position.set(slot.x, 0, slot.z);
                b.isDocked = true;
                b.heading = 0;
                b.state = 'unloading_at_wharf';
                b.unloadTimer = 6.0 + i * 4.5;
                b.cargo = 22;
            } else if (i < 5) {
                const k = i - 2;
                b.state = 'patrolling';
                b.mesh.position.set(95 + k * 18, 0, -45 + k * 42);
                b.mesh.rotation.y = b.heading;
            } else {
                b.mesh.position.set(205 + ((i - 5) % 5) * 8, 0, -45 + ((i - 5) % 6) * 18);
                b.mesh.rotation.y = b.heading;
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
    function updateSimulation(deltaHours, dt, waveTime) {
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
                v.fishingTimer -= dt * timeScale;
                if (v.fishingTimer <= 0) {
                    const rushHour = (simTime >= 3.5 && simTime <= 8.5);
                    if (Math.random() < (rushHour ? 0.90 : 0.48)) {
                        const catchData = rollCatchLoad();
                        v.cargo = catchData.banyeras; v.maxCargo = catchData.maxCargo;
                        v.targetSec = catchData.targetSec; v.tier = catchData.tier;
                        v.totalUnloadSec = catchData.targetSec; v.unloadTimer = catchData.targetSec;
                        v.remainingSec = catchData.targetSec; v.isDocked = false;
                        v.spawnScale = 0.05; v.mesh.scale.setScalar(0.05);
                        v.mesh.position.set(248, 0, -95 + Math.random() * 190);
                        v.heading = -Math.PI / 2; v.mesh.rotation.y = v.heading; v.mesh.visible = true;
                        v.holdX = 108 + Math.random() * 42; v.holdZ = -65 + Math.random() * 130;
                        v.state = 'Arriving';
                        updateVesselCrateVisuals(v);
                    } else {
                        v.fishingTimer = 20 + Math.random() * 30;
                    }
                }
            }
        });

        let waitingCount = 0, occupiedCount = 0;

        vessels.forEach(v => {
            if (!v.mesh.visible) return;
            if (v.spawnScale < 1.0) {
                v.spawnScale = Math.min(1.0, v.spawnScale + dt * 0.7);
                v.mesh.scale.setScalar(v.spawnScale);
            }
            applyWaveBuoyancy(v, waveTime, tideOffsetY, v.isDocked);

            const bowWake = v.mesh.getObjectByName('bowWake');
            if (bowWake) bowWake.material.opacity = THREE.MathUtils.lerp(bowWake.material.opacity, Math.min(0.6, (Math.abs(v.speed) / v.maxSpeed) * 0.6), 0.14);

            if (Math.abs(v.speed) > 1.2) {
                v.wakeTimer += dt;
                if (v.wakeTimer > 0.11) {
                    v.wakeTimer = 0;
                    spawnWorldWake(v.mesh.position.x - Math.sin(v.heading) * 5.6, v.mesh.position.z - Math.cos(v.heading) * 5.6, 1.5, Math.min(1.0, Math.abs(v.speed) / v.maxSpeed), v.mesh.position.y);
                }
            }

            if (v.state === 'Arriving') {
                if (updateVesselKinematics(v, v.holdX, v.holdZ + v.laneOffset, dt) < 7.0) {
                    const freeBerth = BERTH_SLOTS.find(b => b.occupiedBy === null);
                    const canPassTide = !tideLockActive || tide >= 1.6 || v.draft <= 1.8;
                    if (freeBerth && canPassTide && Math.random() < 0.62) {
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
                    if (v.assignedBerth) { v.assignedBerth.occupiedBy = null; v.assignedBerth = null; }
                    v.state = 'Departing'; v.departStep = 2; v.deepSeaTargetX = 290; v.deepSeaTargetZ = -115 + Math.random() * 230;
                } else if (!v.servicedByBanca) {
                    const canPassTide = !tideLockActive || tide >= 1.6 || v.draft <= 1.8;
                    const freeBerth = BERTH_SLOTS.find(b => b.occupiedBy === null);
                    if (canPassTide && freeBerth && Math.random() < 0.025) {
                        freeBerth.occupiedBy = v.name; v.assignedBerth = freeBerth; v.state = 'Navigating Channel'; v.channelStep = 1;
                    }
                }
            } else if (v.state === 'Navigating Channel') {
                if (v.channelStep === 1) {
                    if (updateVesselKinematics(v, 110, (v.assignedBerth.z * 0.25) + (v.laneOffset * 0.3), dt) < 13.0) v.channelStep = 2;
                } else if (v.channelStep === 2) {
                    if (updateVesselKinematics(v, -4, v.assignedBerth.z + (v.laneOffset * 0.15), dt) < 9.0) v.channelStep = 3;
                } else if (updateVesselKinematics(v, v.assignedBerth.dockX, v.assignedBerth.z, dt) < 3.0) {
                    v.mesh.position.x = v.assignedBerth.dockX; v.mesh.position.z = v.assignedBerth.z;
                    v.heading = 0; v.mesh.rotation.y = 0; v.speed = 0; v.turnRate = 0;
                    v.isDocked = true; v.state = 'Unloading at Wharf';
                    v.totalUnloadSec = v.targetSec; v.unloadTimer = v.targetSec; v.departureDelay = 1.2 + Math.random() * 2.2;
                }
            } else if (v.state === 'Unloading at Wharf') {
                occupiedCount++; v.isDocked = true; v.speed = 0; v.heading = 0; v.mesh.rotation.y = 0;
                v.mesh.position.x = v.assignedBerth.dockX; v.mesh.position.z = v.assignedBerth.z;

                v.unloadTimer -= dt * timeScale;
                const progress = Math.min(1.0, Math.max(0, 1.0 - (v.unloadTimer / Math.max(0.1, v.totalUnloadSec))));
                const prevCargo = v.cargo;
                v.cargo = Math.max(0, Math.round(v.maxCargo * (1.0 - progress)));
                totalCratesLanded += Math.max(0, prevCargo - v.cargo);
                v.remainingSec = Math.max(0, v.unloadTimer);
                updateVesselCrateVisuals(v);

                if (v.unloadTimer <= 0) {
                    v.departureDelay -= dt * timeScale;
                    if (v.departureDelay <= 0) {
                        const berthZ = v.assignedBerth ? v.assignedBerth.z : v.mesh.position.z;
                        if (v.assignedBerth) { v.assignedBerth.occupiedBy = null; v.assignedBerth = null; }
                        v.isDocked = false; v.heading = 0.65; v.mesh.rotation.y = v.heading;
                        v.castOffTargetX = -4; v.castOffTargetZ = THREE.MathUtils.clamp(berthZ + 14, -95, 75);
                        v.state = 'Casting Off';
                    }
                }
            } else if (v.state === 'Casting Off') {
                if (updateVesselKinematics(v, v.castOffTargetX, v.castOffTargetZ, dt) < 7.0 || v.mesh.position.x >= -8) {
                    v.state = 'Departing'; v.departStep = 1; v.deepSeaTargetX = 290; v.deepSeaTargetZ = -115 + Math.random() * 230;
                }
            } else if (v.state === 'Departing') {
                if (v.departStep === 1) {
                    if (updateVesselKinematics(v, 52, (v.mesh.position.z * 0.45) + v.laneOffset, dt) < 13.0) v.departStep = 2;
                } else if (v.departStep === 2) {
                    if (updateVesselKinematics(v, 175, 8 + v.laneOffset, dt) < 16.0) v.departStep = 3;
                } else {
                    updateVesselKinematics(v, v.deepSeaTargetX, v.deepSeaTargetZ, dt);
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
                    b.wakeTimer += dt;
                    if (b.wakeTimer > 0.13) {
                        b.wakeTimer = 0;
                        spawnWorldWake(b.mesh.position.x - Math.sin(b.heading) * 2.5, b.mesh.position.z - Math.cos(b.heading) * 2.5, 0.72, Math.min(1.0, Math.abs(b.speed) / b.maxSpeed), b.mesh.position.y);
                    }
                }
            }

            if (b.role === 'tender') {
                if (b.state === 'patrolling') {
                    if (updateVesselKinematics(b, b.patrolTargetX, b.patrolTargetZ, dt) < 8.0) {
                        b.patrolTargetX = 95 + Math.random() * 55; b.patrolTargetZ = -55 + Math.random() * 110;
                    }
                    const targetMB = vessels.find(v => v.mesh.visible && v.state === 'Waiting at Anchorage' && v.cargo > 0 && !v.servicedByBanca);
                    if (targetMB) { targetMB.servicedByBanca = b.id; b.targetBoat = targetMB; b.state = 'to_anchorage'; }
                } else if (b.state === 'to_anchorage') {
                    activeBancas++;
                    if (!b.targetBoat || b.targetBoat.cargo <= 0 || !b.targetBoat.mesh.visible) { b.state = 'patrolling'; b.targetBoat = null; return; }
                    if (updateVesselKinematics(b, b.targetBoat.mesh.position.x - 4.8, b.targetBoat.mesh.position.z, dt) < 4.0) {
                        b.state = 'transferring'; b.transferTimer = 6.0 + Math.random() * 3.0; b.speed = 0;
                    }
                } else if (b.state === 'transferring') {
                    activeBancas++; b.speed = 0; b.transferTimer -= dt * timeScale;
                    if (b.transferTimer <= 0) {
                        const take = Math.min(b.maxCargo, b.targetBoat ? b.targetBoat.cargo : 0);
                        b.cargo = take;
                        if (b.targetBoat) {
                            b.targetBoat.cargo -= take; b.targetBoat.servicedByBanca = null; updateVesselCrateVisuals(b.targetBoat);
                            if (b.targetBoat.cargo <= 0) {
                                b.targetBoat.state = 'Departing'; b.targetBoat.departStep = 2;
                                b.targetBoat.deepSeaTargetX = 290; b.targetBoat.deepSeaTargetZ = -115 + Math.random() * 230;
                            }
                        }
                        updateBancaCrateVisuals(b); b.targetBoat = null; b.state = 'to_wharf';
                    }
                } else if (b.state === 'to_wharf') {
                    activeBancas++;
                    const landing = BANCA_LANDING_SPOTS[b.landingSlotIdx % BANCA_LANDING_SPOTS.length];
                    if (updateVesselKinematics(b, landing.x, landing.z, dt) < 3.2) {
                        b.mesh.position.x = landing.x; b.mesh.position.z = landing.z; b.heading = 0; b.mesh.rotation.y = 0;
                        b.speed = 0; b.isDocked = true; b.state = 'unloading_at_wharf'; b.unloadTimer = 7.5 + Math.random() * 3.5;
                    }
                } else if (b.state === 'unloading_at_wharf') {
                    activeBancas++; b.isDocked = true; b.speed = 0; b.unloadTimer -= dt * timeScale;
                    if (b.unloadTimer <= 0) {
                        totalCratesLanded += b.cargo; b.cargo = 0; updateBancaCrateVisuals(b);
                        b.isDocked = false; b.heading = 0.85; b.mesh.rotation.y = b.heading;
                        b.castOffTargetX = -6; b.castOffTargetZ = b.mesh.position.z - 6; b.state = 'casting_off';
                    }
                } else if (b.state === 'casting_off') {
                    activeBancas++;
                    if (updateVesselKinematics(b, b.castOffTargetX, b.castOffTargetZ, dt) < 6.0 || b.mesh.position.x >= -10) {
                        b.state = 'patrolling'; b.patrolTargetX = 95 + Math.random() * 55; b.patrolTargetZ = -55 + Math.random() * 110;
                    }
                }
            } else {
                if (b.state === 'to_wharf') {
                    activeBancas++;
                    const landing = BANCA_LANDING_SPOTS[b.landingSlotIdx % BANCA_LANDING_SPOTS.length];
                    if (updateVesselKinematics(b, landing.x, landing.z, dt) < 3.2) {
                        b.mesh.position.x = landing.x; b.mesh.position.z = landing.z; b.heading = 0; b.mesh.rotation.y = 0;
                        b.speed = 0; b.isDocked = true; b.state = 'unloading_at_wharf'; b.unloadTimer = 9.0 + Math.random() * 4.0;
                    }
                } else if (b.state === 'unloading_at_wharf') {
                    activeBancas++; b.isDocked = true; b.speed = 0; b.unloadTimer -= dt * timeScale;
                    if (b.unloadTimer <= 0) {
                        totalCratesLanded += b.cargo; b.cargo = 0; updateBancaCrateVisuals(b);
                        b.isDocked = false; b.heading = 0.85; b.mesh.rotation.y = b.heading;
                        b.castOffTargetX = -6; b.castOffTargetZ = b.mesh.position.z - 6; b.state = 'casting_off';
                    }
                } else if (b.state === 'casting_off') {
                    activeBancas++;
                    if (updateVesselKinematics(b, b.castOffTargetX, b.castOffTargetZ, dt) < 6.0 || b.mesh.position.x >= -10) {
                        b.state = 'to_sea'; b.patrolTargetX = 250; b.patrolTargetZ = -75 + Math.random() * 150;
                    }
                } else if (b.state === 'to_sea') {
                    activeBancas++;
                    if (updateVesselKinematics(b, b.patrolTargetX, b.patrolTargetZ, dt) < 10 || b.mesh.position.x >= 238) {
                        b.state = 'at_sea_fishing'; b.seaTimer = 18.0 + Math.random() * 22.0; b.mesh.visible = false;
                    }
                } else if (b.state === 'at_sea_fishing') {
                    b.seaTimer -= dt * timeScale;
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

        const waitVal = waitingCount > 0 ? (1.2 + waitingCount * 0.45).toFixed(2) : '0.00';
        const utilVal = ((occupiedCount / numBerths) * 100).toFixed(1);
        const cratesStr = Math.round(totalCratesLanded).toLocaleString();
        const freshVal = Math.max(75, 100 * Math.exp(-0.028 * (waitingCount * 0.45))).toFixed(1);

        document.getElementById('kpi-queue-count').textContent = waitingCount;
        document.getElementById('kpi-wait-time').textContent = waitVal;
        document.getElementById('kpi-berth-util').textContent = utilVal;
        document.getElementById('kpi-berth-occ').textContent = occupiedCount;
        document.getElementById('kpi-berth-total').textContent = numBerths;
        document.getElementById('kpi-at-sea-count').textContent = atSeaCount;
        document.getElementById('kpi-bancas-active').textContent = activeBancas;
        document.getElementById('kpi-bancas-moored').textContent = Math.max(0, bancas.length - activeBancas);
        document.getElementById('kpi-crates-count').textContent = cratesStr;
        document.getElementById('kpi-quality-score').textContent = freshVal;

        document.getElementById('live-wait').textContent = waitVal + ' hrs';
        document.getElementById('live-util').textContent = utilVal + '%';
        document.getElementById('live-crates').textContent = cratesStr;
        document.getElementById('live-fresh').textContent = freshVal + '%';
    }

    updateAtmosphere(simTime);

    // -------------------------------------------------------------
    // 16. RENDER LOOP
    // -------------------------------------------------------------
    function render(time) {
        const deltaMs = time - lastTime;
        lastTime = time;
        const dt = Math.min(deltaMs / 1000, 0.08);
        const waveTime = time * 0.0014;

        waterUniforms.uTime.value = waveTime;

        if (isPlaying) updateSimulation(dt * (timeScale * 0.14), dt, waveTime);
        updateWorldWakeParticles(dt);
        updateGrillSmoke(dt);

        if (camAnim) {
            camAnim.t = Math.min(1.0, camAnim.t + dt * 1.45);
            const ease = 1.0 - Math.pow(1.0 - camAnim.t, 3);
            camera.position.lerpVectors(camAnim.startPos, camAnim.endPos, ease);
            controls.target.lerpVectors(camAnim.startTarget, camAnim.endTarget, ease);
            if (camAnim.t >= 1.0) camAnim = null;
        }

        LightRotorPivot.rotation.y += dt * 0.72;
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
        totalCratesLanded = 1420;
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
                numBerths = 13; targetTotalMediumFleet = 12; targetTotalBancas = 8; unloadDurationScale = 3.0; tideLockActive = true;
                badge.textContent = 'Baseline · 13 Berths';
            } else if (p === 'interventionA') {
                numBerths = 16; targetTotalMediumFleet = 18; targetTotalBancas = 12; unloadDurationScale = 1.8; tideLockActive = true;
                badge.textContent = 'Intervention A · 16 Berths';
            } else if (p === 'interventionB') {
                numBerths = 13; targetTotalMediumFleet = 12; targetTotalBancas = 8; unloadDurationScale = 3.0; tideLockActive = false;
                badge.textContent = 'Intervention B · Dredged';
            } else if (p === 'interventionC') {
                numBerths = 13; targetTotalMediumFleet = 12; targetTotalBancas = 8; unloadDurationScale = 2.6; tideLockActive = true;
                badge.textContent = 'Intervention C · Staggered';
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
        try {
            const topUrl = new URL(window.top.location.href);
            topUrl.searchParams.set('view', 'report');
            window.top.location.href = topUrl.toString();
        } catch (err) {
            window.open('?view=report', '_top');
        }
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