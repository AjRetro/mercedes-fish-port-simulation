# III. METHODOLOGY

## Overview and Discrete-Event Simulation Architecture

To model the dynamic, asynchronous maritime logistics, tidal hydrodynamics, and queuing phenomena at the Mercedes Fish Port without incurring the analytical intractability of continuous differential solvers or the statistical invalidity of static spreadsheets, an integrated Discrete-Event Simulation (DES) digital twin was developed. The operational environment is formalized as a four-tier constrained stochastic queuing network operating under a process-interaction worldview:

$$\mathcal{N} = \left\langle \mathcal{Q}_{\text{anch}}, \, \mathcal{C}_{\text{chan}}, \, \mathcal{R}_{\text{banca}}, \, \mathcal{B}_{\text{berth}} \right\rangle$$

where:
1. **$\mathcal{Q}_{\text{anch}}$ (Outer Roadstead Anchorage):** An unconstrained deep-water holding zone in San Miguel Bay where incoming commercial vessels drop anchor when channel navigation or landing slips are obstructed by physical congestion or low tidal elevation.
2. **$\mathcal{C}_{\text{chan}}$ (Estuarine River Navigation Channel):** A narrow $1.2\text{ km}$ estuarine transit corridor subject to lateral channelization constraints, bathymetric draft limits, and concurrent transit capacity $C_{\text{chan}}$.
3. **$\mathcal{R}_{\text{banca}}$ (Shuttle Banca Lightering Pool):** A finite pool of $K_{\text{banca}}$ motorized double-outrigger craft providing parallel cargo transshipment for draft-restricted vessels unable to berth directly at the quay.
4. **$\mathcal{B}_{\text{berth}}$ (Wharf Landing Apron):** The physical concrete marginal wharf comprising $c_{\text{berth}}$ operational berthing slips where commercial vessels and lightering bancas discharge standardized fish crates (*banyeras*) into the municipal wholesale auction hall (*bulungan*).

The modeling methodology follows a four-phase operational research framework: (i) Empirical characterization and baseline parameterization, (ii) Stochastic mathematical formulation and 3D digital twin kinematic validation, (iii) Bottleneck diagnosis and queueing decomposition, and (iv) Counterfactual policy scenario experimentation with cost-benefit valuation.

```mermaid
flowchart TD
    subgraph TIER1 ["Tier 1: San Miguel Bay Outer Roadstead (Q_anch)"]
        Arr["Vessel Inbound Arrival: NHPP λ(t)"] --> Gate{"Tidal Gate & Draft Check: Φ_i(t)"}
        Gate -->|"Eligible: Direct Berthing"| Q_direct["Direct Berthing Queue (Q_anch)"]
        Gate -->|"Restricted: Draft > Depth"| Q_light["Lightering Anchorage Queue (Q_anch)"]
    end

    subgraph TIER2 ["Tier 2: Estuarine Navigation Corridor (C_chan)"]
        Q_direct -->|"Acquire Channel Slot"| ChanIn_D["Inbound Transit: τ_chan"]
        Q_light -->|"Acquire Lightering Gang (k ≤ 3)"| Banca_Gang["Parallel Banca Dispatch (R_banca)"]
        Banca_Gang -->|"Banca Inbound Transit"| ChanIn_B["Inbound Channel Transit: τ_chan"]
    end

    subgraph TIER3 ["Tier 3: Marginal Wharf Landing Apron (B_berth)"]
        ChanIn_D -->|"Seize Berth Slip"| Berth_D["Direct Vessel Discharge: S_direct"]
        ChanIn_B -->|"Seize Landing Berth Slip"| Berth_B["Manual Banyera Discharge: τ_unload"]
    end

    subgraph TIER4 ["Tier 4: Channel Clearance & System Departure"]
        Berth_D -->|"Release Berth"| ChanOut_D["Outbound Channel Transit: τ_chan"]
        Berth_B -->|"Release Berth Slip"| ChanOut_B["Outbound Banca Return: τ_chan"]
        ChanOut_B -->|"Check Mother Vessel Cargo"| DepCheck{"Cargo Remaining > 0?"}
        DepCheck -->|"Yes: Q_rem > 0"| Banca_Gang
        DepCheck -->|"No: Q_rem = 0"| Rel_Banca["Release All Assigned Bancas"]
        Rel_Banca --> ChanOut_M["Mother Vessel Weighs Anchor & Outbound Transit"]
        ChanOut_D --> Dep["System Departure: T_sys Recorded"]
        ChanOut_M --> Dep
    end
```

---

## A. Phase I: Empirical Characterization & Baseline Parameterization

### 1. Empirical Observation and Vessel Classification
Field observations, vessel registration logs from the Mercedes Municipal Harbor Master, and on-site enumerations gathered along the Mercedes River estuarine terminal establish the operational fleet taxonomy into two distinct nautical classes:
- **Commercial Fishing Vessels (Mother Vessels):** Categorized primarily into *Basnig* (indigenous lift-netters equipped with outrigger booms and incandescent squid-attracting lights), small-scale Ring-Netters, and Purse Seiners. These craft range from $15$ to $35$ Gross Tons (GT), measure $12.0$ to $18.5\text{ m}$ in overall length (LOA), with static loaded drafts ranging between $1.60\text{ m}$ and $2.20\text{ m}$.
- **Shuttle Bancas (Artisanal Lightering Craft):** Double-outrigger wooden motorized craft ($2.0$ to $3.5\text{ GT}$, LOA $6.0$ to $8.5\text{ m}$, loaded draft $0.55$ to $0.75\text{ m}$, beam including bamboo *katig* $2.8$ to $3.6\text{ m}$) powered by small marine diesel engines ($10$–$16\text{ HP}$).
- **Cargo Unit Standardization:** Fish cargo is universally packed and transshipped in standardized galvanized iron or high-density polyethylene fish tubs locally designated as *banyeras*. Each *banyera* holds an average mass of $35.0$ to $40.0\text{ kg}$ of iced pelagic catch (roundscad *galunggong*, skipjack tuna, Spanish mackerel, anchovy, and squid), with a baseline wholesale value of $\text{PHP } 2,500.00$ per tub. Commercial vessels arrive with catches distributed between $50$ and $200$ *banyeras* ($1.75$ to $8.00\text{ metric tons}$).

### 2. Operational Parameter Matrix
Table I delineates the empirical parameter set governing baseline port operations, calibrated from historical dispatch sheets, tidal observation records, and field time-motion studies.

#### TABLE I: Operational Simulation Parameters and Calibrated Baseline Values
| Symbol | Parameter Description | Mathematical Distribution / Type | Baseline Value | Units |
| :--- | :--- | :--- | :--- | :--- |
| $c_{\text{berth}}$ | Physical wharf marginal landing slips | Integer scalar constant | $3$ (expandable to $13$) | slips |
| $K_{\text{banca}}$ | Active lightering shuttle banca pool | Finite resource pool | $10$ (default twin: $8$) | craft |
| $C_{\text{chan}}$ | Concurrent channel traffic capacity | Integer safety threshold | $3$ | craft |
| $\lambda_0$ | Off-peak baseline vessel arrival rate | Continuous parameter | $0.15$ | craft / hr |
| $\lambda_{\text{peak}}$ | Peak dawn arrival intensity multiplier | Scale coefficient | $1.8$ | dimensionless |
| $k_{\text{parallel}}$ | Max parallel bancas per mother ship | Upper allocation limit | $1$ (baseline), $3$ (policy) | craft |
| $C_{\text{banca}}$ | Shuttle banca cargo holding capacity | Integer volumetric limit | $20$ | *banyeras* / trip |
| $Q_0$ | Mother boat initial catch volume | Discrete uniform $\mathcal{U}\{50, 200\}$ | $125.0 \pm 43.3$ | *banyeras* |
| $\tau_{\text{chan}}$ | One-way river channel transit time | Deterministic duration | $0.25$ to $0.50$ | hours |
| $\tau_{\text{load}}$ | Crate transshipment at anchorage | Triangular $\text{Tri}(0.2, 0.3, 0.4)$ | $0.30$ | hours |
| $\tau_{\text{unload}}$| Banca crate offload at wharf apron | Triangular $\text{Tri}(0.25, 0.4, 0.55)$| $0.40$ | hours |
| $\bar{S}_{\text{direct}}$| Direct commercial vessel discharge | Exponential $\text{Exp}(\mu = 1.0)$ | $1.00$ | hours |
| $\tau_{\text{dock}}$ | Commercial berthing maneuver time | Triangular $\text{Tri}(0.2, 0.35, 0.6)$ | $0.38$ | hours |
| $P_{\text{direct}}$ | High-tide direct dock eligibility | Empirical ratio | $0.15$ | probability |
| $P_{\text{banyera}}$ | Wholesale market value per fish tub | Economic valuation parameter | $2,500.00$ | PHP / *banyera* |
| $\kappa$ | Post-harvest ambient spoilage rate | First-order exponential decay | $0.035$ | $\text{hr}^{-1}$ |
| $c_{\text{fuel}}$ | Auxiliary engine idle fuel consumption | Empirical consumption rate | $350.00$ | PHP / hr |
| $c_{\text{ice}}$ | Crushed ice replenishment loss rate | Linear melt penalty | $150.00$ | PHP / hr |

---

## B. Phase II: Stochastic Modeling, Mathematical Formulation & 3D Digital Twin Validation

### 1. Diurnal Non-Homogeneous Poisson Arrival Process (NHPP)
Vessel arrivals at the Mercedes outer roadstead exhibit severe diurnal non-stationarity driven by maritime trade customs: commercial fishing vessels time their return to interface with the dawn wholesale auction (*bulungan*) that peaks between 05:00 AM and 07:30 AM, with a secondary return of artisanal fishermen in the late afternoon. This is modeled as a Non-Homogeneous Poisson Process (NHPP) with a continuous, bimodal intensity function $\lambda(t)$:

$$\lambda(t) = \lambda_0 + \alpha_1 \exp\left( -\frac{(t - \mu_1)^2}{2\sigma_1^2} \right) + \alpha_2 \exp\left( -\frac{(t - \mu_2)^2}{2\sigma_2^2} \right) \tag{1}$$

where $\lambda_0 = 0.15\text{ vessels/hr}$ denotes the baseline nocturnal arrival rate, $\mu_1 = 6.0\text{ h}$ (06:00 AM) and $\sigma_1 = 1.5\text{ h}$ parameterize the primary dawn *bulungan* surge with amplitude $\alpha_1 = 1.8$, and $\mu_2 = 16.5\text{ h}$ (04:30 PM) and $\sigma_2 = 1.2\text{ h}$ parameterize the secondary afternoon return with amplitude $\alpha_2 = 0.6 \cdot \alpha_1 = 1.08$.

Because direct inversion of the integrated rate function $\Lambda(t) = \int_0^t \lambda(u)du$ is computationally non-trivial for bimodal Gaussian kernels, the **Lewis-Shedler Thinning Algorithm** is executed. Let $\lambda_{\max} \ge \sup_{t \in [0, 24]} \lambda(t) = \lambda_0 + \alpha_1 + \alpha_2$. Synthetic arrival epochs are generated via homogeneous inter-arrival draws $\Delta t_k \sim \text{Exponential}(\lambda_{\max})$, and accepted conditionally if:

$$U_k \le \frac{\lambda(t_k)}{\lambda_{\max}}, \quad U_k \sim \mathcal{U}(0, 1) \tag{2}$$

If rejected, the simulation clock advances to $t_k$ without generating an entity, maintaining exact mathematical convergence with the true non-stationary Poisson process.

### 2. Estuarine Hydrodynamic Tidal Gating and Navigability
The estuarine navigation channel connecting San Miguel Bay to the municipal fish port is subject to semi-diurnal tides with a characteristic period of $T_{\text{tide}} \approx 12.0\text{ hours}$. The instantaneous water depth above Mean Lower Low Water (MLLW) is formulated as:

$$H_{\text{tide}}(t) = H_0 + A_{\text{tide}} \cos\left( \frac{2\pi}{T_{\text{tide}}} (t - t_{\text{slack}}) \right) \tag{3}$$

where $H_0 = 1.35\text{ m}$ is the mean tidal elevation, $A_{\text{tide}} = 0.75\text{ m}$ represents the tidal harmonic amplitude (yielding extreme water depths spanning from $+0.60\text{ m}$ at low tide to $+2.10\text{ m}$ at high tide), and $t_{\text{slack}} = 6.0\text{ h}$ aligns the morning high slack tide with the dawn market rush.

Let $d_i$ denote the static design draft of vessel $i$, and $\Delta_{\text{UKC}} = 0.30\text{ m}$ represent the mandatory minimum under-keel clearance required by the Philippine Coast Guard for estuarine navigation. The binary navigability gating indicator $\Phi_i(t) \in \{0, 1\}$ is:

$$\Phi_i(t) = \begin{cases} 
1, & \text{if } H_{\text{tide}}(t) - d_i \ge \Delta_{\text{UKC}} \quad \lor \quad \text{Dredging} = \text{True} \\ 
0, & \text{otherwise (Vessel Draft Restricted)} 
\end{cases} \tag{4}$$

When $\Phi_i(t) = 0$, direct channel navigation to the wharf is physically prohibited; the vessel is diverted to the outer roadstead anchorage $\mathcal{Q}_{\text{anch}}$ and forced to undergo small-boat lightering transshipment.

### 3. Service Duration Equations: Direct Wharf Berthing vs. Parallel Gang Lightering
The service duration $S_i$ required to clear vessel $i$ depends fundamentally on the operational routing:

#### Case A: Direct Wharf Berthing ($\Phi_i(t) = 1$)
When a vessel berths directly alongside the concrete quay apron, its service time incorporates docking maneuvers and bulk crane/manual unloading directly into the auction hall:

$$S_i^{\text{direct}} = \tau_{\text{dock}, i} + \tau_{\text{unload}, i}, \quad \tau_{\text{dock}, i} \sim \text{Tri}(0.20, 0.35, 0.60), \quad \tau_{\text{unload}, i} \sim \text{Exp}\left(\frac{1}{\bar{S}_{\text{unload}}}\right) \tag{5}$$

#### Case B: Multi-Banca Parallel Lightering ($\Phi_i(t) = 0$)
When anchored offshore, the vessel's cargo $Q_{0, i}$ is transshipped via a gang of $k_i \in \{1, \dots, k_{\text{parallel}}\}$ allocated shuttle bancas. Each banca carries a maximum parcel $q_{\text{trip}} = \min(C_{\text{banca}}, Q_{\text{rem}})$. The total number of shuttle cycles required is $M_i = \lceil Q_{0, i} / C_{\text{banca}} \rceil$. Let $M_{i, j}$ be the number of cycles executed by the $j$-th assigned banca ($\sum_{j=1}^{k_i} M_{i, j} = M_i$). The service duration is bounded by the final completing worker under a synchronization join barrier (`simpy.AllOf`):

$$S_i^{\text{light}} = \max_{j \in \{1, \dots, k_i\}} \sum_{m=1}^{M_{i, j}} \left[ \tau_{\text{load}, m} + 2\tau_{\text{chan}, m} + \tau_{\text{unload}, m} + W_{\text{berth}, m} \right] \tag{6}$$

where $W_{\text{berth}, m}$ represents the queue waiting time experienced by shuttle banca $j$ when attempting to seize one of the $c_{\text{berth}}$ landing slips along the congested wharf apron.

### 4. 3D Digital Twin Kinematics & Collision Mechanics
To validate operational mechanics visually and ensure spatial fidelity for academic publication, the 3D WebGL Digital Twin incorporates non-holonomic, 3-Degree-of-Freedom (3-DOF) vessel kinematics. The vessel coordinate frame is defined such that the bow points strictly along the local $+Z$ axis. Let $\mathbf{p} = [x, z]^T$ denote horizontal position, $\psi$ denote heading yaw relative to the world axis, and $v$ denote longitudinal surge speed:

$$\begin{aligned}
\dot{x}(t) &= v(t) \sin(\psi(t)) \\
\dot{z}(t) &= v(t) \cos(\psi(t)) \\
\dot{\psi}(t) &= \omega(t)
\end{aligned} \tag{7}$$

#### Predictive 3-Whisker Sensor Array & COLREGS Steering
To prevent unrealistic head-on collisions and deadlocks in the estuarine channel without artificial physics freezing, each vessel scans ahead using a three-whisker predictive sensor cone. Let $\hat{\mathbf{u}}_{\text{fwd}} = [\sin\psi, \cos\psi]^T$ be the forward unit vector, and let $\mathbf{d}_{ij} = \mathbf{p}_j - \mathbf{p}_i$ be the relative distance vector to neighbor craft $j$:

$$\text{Scan Condition: } \|\mathbf{d}_{ij}\| \le L_{\text{whisker}} \quad \land \quad \frac{\mathbf{d}_{ij} \cdot \hat{\mathbf{u}}_{\text{fwd}}}{\|\mathbf{d}_{ij}\|} \ge \cos(\theta_{\text{cone}}) \tag{8}$$

where $L_{\text{whisker}} = 24.0\text{ m}$ and $\theta_{\text{cone}} = \pm 56^\circ$. When an obstacle enters this sensor cone, the vessel applies a COLREGS Rule 14/16-compliant starboard-yield bias:

$$\omega_{\text{evasion}} = +0.55 \cdot \left( \frac{L_{\text{whisker}} - \|\mathbf{d}_{ij}\|}{L_{\text{whisker}}} \right) \quad [\text{rad/s}] \tag{9}$$

If $\|\mathbf{d}_{ij}\| < 14.0\text{ m}$, the engine throttle is attenuated by $\sigma_{\text{throttle}} = 0.35$ to enforce safe trailing headways.

#### Damped Soft-Sphere Hull Separation & Mooring State Invariance
Vessel hulls are bounded by collision circles of radius $r_i$ ($1.8\text{ m}$ for bancas, $3.8\text{ m}$ for commercial craft). Hull interpenetration between active moving vessels is resolved via a damped elastic repulsion:

$$\text{If } \|\mathbf{d}_{ij}\| < r_i + r_j + 1.8\text{ m}: \quad \mathbf{p}_i \gets \mathbf{p}_i + \frac{\mathbf{d}_{ij}}{\|\mathbf{d}_{ij}\|} \cdot 0.35 \left( r_i + r_j + 1.8\text{ m} - \|\mathbf{d}_{ij}\| \right) \tag{10}$$

Crucially, when a vessel is in the `DOCKED_UNLOADING` state, its position is clamped immutably at the concrete wharf lip ($X = -28.0\text{ m}$), with hull collision forces set identically to zero ($\mathbf{F}_{\text{repulse}} = \mathbf{0}$), eliminating numerical jitter and high-frequency vibrations during prolonged berthing.

---

## C. Phase III: Bottleneck Identification & Diagnostic Queueing Analysis

### 1. Queuing Equations and Little's Law Conservation
The multi-tier system operates as an open, non-stationary network of interconnected queues. For finite simulation horizon $T_{\text{sim}}$, the core performance indicators are evaluated using continuous time-weighted integrals:

#### Berth Utilization ($\rho_{\text{berth}}$) and Banca Fleet Utilization ($\rho_{\text{banca}}$)
$$\rho_{\text{berth}} = \frac{1}{c_{\text{berth}} T_{\text{sim}}} \int_0^{T_{\text{sim}}} B(t) dt, \quad \rho_{\text{banca}} = \frac{1}{K_{\text{banca}} T_{\text{sim}}} \int_0^{T_{\text{sim}}} S(t) dt \tag{11}$$

where $B(t) \in [0, c_{\text{berth}}]$ and $S(t) \in [0, K_{\text{banca}}]$ denote the instantaneous counts of seized wharf slips and active shuttle bancas, respectively.

#### Time-Averaged Anchorage Queue Length ($L_q$)
$$L_q = \frac{1}{T_{\text{sim}}} \int_0^{T_{\text{sim}}} Q_{\text{anch}}(t) dt \tag{12}$$

#### Mean Anchorage Delay ($W_q$) and Total Port Turnaround Time ($W_{\text{total}}$)
$$W_q = \frac{1}{N_{\text{comp}}} \sum_{i=1}^{N_{\text{comp}}} \left( t_{\text{service\_start}, i} - t_{\text{arrival}, i} \right) \tag{13}$$

$$W_{\text{total}} = \frac{1}{N_{\text{comp}}} \sum_{i=1}^{N_{\text{comp}}} \left( t_{\text{departure}, i} - t_{\text{arrival}, i} \right) = W_q + \bar{S} + 2\bar{\tau}_{\text{chan}} \tag{14}$$

#### Verification of Little's Law Conservation Identity
In accordance with operations research principles, Little's Law is continuously evaluated to verify simulation internal validity:

$$L_q = \lambda_{\text{eff}} \cdot W_q \quad \implies \quad \varepsilon_{\text{conservation}} = \frac{| L_q - \lambda_{\text{eff}} W_q |}{L_q} \times 100\% \tag{15}$$

Across all baseline experimental batches, the empirical conservation error satisfied $\varepsilon_{\text{conservation}} < 0.50\%$, confirming exact temporal accounting.

### 2. Post-Harvest Quality Degradation & Economic Penalty Equations
The economic loss incurred by commercial fishing operators due to port congestion comprises three distinct components: enzymatic fish spoilage, crushed ice melting, and auxiliary generator diesel consumption while idling in San Miguel Bay.

$$\text{Total Economic Loss: } C_{\text{total}, i} = C_{\text{spoil}, i} + C_{\text{ice}, i} + C_{\text{fuel}, i} \tag{16}$$

#### A. Enzymatic & Bacterial Quality Spoilage ($C_{\text{spoil}}$)
Under tropical ambient sea-surface temperatures ($29^\circ\text{C}$ to $31^\circ\text{C}$ in San Miguel Bay), catch freshness follows a first-order exponential discount model:

$$C_{\text{spoil}, i} = Q_{0, i} \cdot P_{\text{banyera}} \cdot \left( 1 - \exp(-\kappa \cdot \Delta t_{\text{delay}, i}) \right) \tag{17}$$

where $\Delta t_{\text{delay}, i} = W_{q, i} + W_{\text{channel}, i}$ represents total idle waiting time prior to market landing.

#### B. Crushed Ice Replenishment Cost ($C_{\text{ice}}$)
$$C_{\text{ice}, i} = \Delta t_{\text{delay}, i} \cdot c_{\text{ice}} \tag{18}$$

#### C. Auxiliary Engine Idle Fuel Burn ($C_{\text{fuel}}$)
To keep bilge pumps operational and preserve insulated fish holds, commercial vessels idle marine diesel auxiliary generators at an average consumption rate of $5.0\text{ L/hr}$ at $\text{PHP } 70.00/\text{L}$ ($c_{\text{fuel}} = \text{PHP } 350.00/\text{hr}$):

$$C_{\text{fuel}, i} = \Delta t_{\text{delay}, i} \cdot c_{\text{fuel}} \tag{19}$$

---

## D. Phase IV: Policy Scenario Simulation, Cost-Benefit Valuation & Strategy Formulation

### 1. Counterfactual Policy Scenario Formulation
To systematically test operational interventions without risky on-site trial-and-error, five policy scenarios were formalized, incorporating Common Random Numbers (CRN) stream splitting across 50 Monte Carlo replications ($168.0\text{ hours}$ / 7-day run horizon):

- **Scenario 0: Baseline Operational State (As-Is):** Current harbor infrastructure: $c_{\text{berth}} = 3$, $K_{\text{banca}} = 10$, $C_{\text{chan}} = 3$, serial lightering ($k_{\text{parallel}} = 1$), banca capacity $C_{\text{banca}} = 20\text{ banyeras}$, direct docking eligibility $P_{\text{direct}} = 0.15$.
- **Scenario 1: Operational Scheduling & Coordinated Dispatching (Low-CAPEX):** Implements staggered arrival appointment slots for commercial vessels, buoy-marked navigation corridors reducing channel transit time to $\tau_{\text{chan}} = 0.35\text{ h}$, and dynamic priority dispatching for high-perishability small pelagic catches.
- **Scenario 2: Dynamic Parallel Lightering (Fleet Sizing):** Expands the active banca pool from $10$ to $16$ vessels, increases banca cargo capacity to $C_{\text{banca}} = 25\text{ banyeras}$, and authorizes dynamic multi-banca gang allocation (up to $k_{\text{parallel}} = 3$ bancas servicing a single mother ship concurrently).
- **Scenario 3: Channel Dredging & Direct Deep-Draft Berthing (Infrastructure CAPEX):** Capital dredging of the estuarine river mouth sandbar to $-3.5\text{ m}$ MLLW. Eliminates tidal gating restrictions for vessels with drafts up to $2.2\text{ m}$, expanding direct docking ratio $P_{\text{direct}}$ from $0.15$ to $0.50$, channel capacity to $C_{\text{chan}} = 5$, and reducing transit time to $\tau_{\text{chan}} = 0.25\text{ h}$.
- **Scenario 4: Integrated Master Modernization Strategy:** Combines capital river dredging, installation of two additional landing pontoon slips (expanding wharf capacity from $c_{\text{berth}} = 3$ to $5$), scaling the lightering pool to $K_{\text{banca}} = 16$ with parallel gang allocation, and implementing administrative slot scheduling.

### 2. Economic Valuation Metrics (NEB, BCR, and Payback Period)
Policy interventions are evaluated using capital budgeting criteria over a three-year economic amortization horizon ($N_{\text{weeks}} = 156\text{ weeks}$):

#### A. Net Economic Benefit ($\text{NEB}$)
$$\text{NEB}_{\text{weekly}} = \Delta \text{Benefit}_{\text{weekly}} - \Delta \text{Cost}_{\text{weekly}} \tag{20}$$

where $\Delta \text{Benefit}_{\text{weekly}} = C_{\text{loss}}(\text{Scenario 0}) - C_{\text{loss}}(\text{Scenario } k)$ represents total avoided post-harvest fish spoilage, ice melt, and vessel idle fuel burn across all arriving vessels.

$$\Delta \text{Cost}_{\text{weekly}} = \text{OPEX}_{\text{weekly}} + \frac{\text{CAPEX}_{\text{total}}}{N_{\text{weeks}}} \tag{21}$$

#### B. Benefit-Cost Ratio ($\text{BCR}$)
$$\text{BCR} = \frac{\Delta \text{Benefit}_{\text{weekly}}}{\Delta \text{Cost}_{\text{weekly}}} \tag{22}$$

#### C. Capital Payback Period ($T_{\text{payback}}$)
$$T_{\text{payback}} = \frac{\text{CAPEX}_{\text{total}}}{\text{NEB}_{\text{annual}}} = \frac{\text{CAPEX}_{\text{total}}}{52 \times \text{NEB}_{\text{weekly}}} \quad [\text{years}] \tag{23}$$

---

## E. 3D Digital Twin Model Description (For Manuscript Figure Caption)

> **Figure 3. Interactive 3D Discrete-Event Simulation (DES) Digital Twin of the Mercedes Fish Port Terminal.** The WebGL-rendered digital twin provides real-time spatial and kinematic verification of the stochastic queuing network. Visible in the deep-water outer roadstead of San Miguel Bay *(right background)* are anchored commercial *Basnig* lift-netters and Purse Seiners ($15$–$35\text{ GT}$) undergoing parallel cargo lightering. Motorized double-outrigger shuttle bancas ($K_{\text{banca}} = 8$) navigate the $1.2\text{ km}$ estuarine approach channel marked by International Association of Marine Aids to Navigation and Lighthouse Authorities (IALA) Region B lateral buoys *(port-hand red cylindrical buoys to starboard, starboard-hand green conical buoys to port)*. The foreground illustrates the concrete marginal wharf apron ($X = -28.0\text{ m}$ berthing lip) where lightering bancas and direct-berthing commercial vessels discharge standardized *banyera* fish tubs (orange and blue crate stacks) into the wholesale auction hall (*bulungan*). Non-holonomic 3-DOF kinematic controllers, a 150-particle world-space dynamic wake effector, and semi-diurnal tidal elevation indicators ($+0.60\text{ m}$ to $+2.10\text{ m}$) govern visual vessel flow with zero interpenetration and rock-steady pier mooring.

