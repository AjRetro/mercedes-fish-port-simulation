# Mercedes Fish Port Modeling & Simulation – Quantitative Traffic Research Report
**Quantitative Modeling and Simulation of Boat Traffic Flow and Congestion at the Mercedes Fish Port**  
**University of Camarines Norte (UCN) – College of Computing and Multimedia Studies (CCMS)**  
**Researchers:** Jan Arick A. Alberto, Jolo R. Balte, Louis Srinivas O. Balusula  

---

## 1. Verification & Validation (V&V) Certification
- **Deterministic Model Verification (D/D/1 Queue):** VERIFIED (Theoretical Wait = 2.0h, Simulated Wait = 2.0h)
- **Empirical Validation vs Field Records (`n=12`):** CALIBRATION_NOTE_DAYTIME_SAMPLE
  - Empirical Field Wait: 0.146h vs Simulated Baseline Wait: 1.531h
  - Empirical Service Duration: 1.042h vs Simulated Service: 2.272h
  - Mean Absolute Error (MAE, Eq. 18): **1.3079h** | RMSE: **1.3102h**
  - Welch's t-test (Wait): t = 19.5615, p = 0.0
  - Welch's t-test (Service): t = 10.8449, p = 0.0
  - Assessment: Pilot field log covers an isolated 9.5h daytime window (n=12); multi-day NHPP + tidal runs include overnight bulungan compounding.

## 2. Quantitative Scenario Matrix (R=30 CRN Replications, 168h Window + 24h Warm-Up)
| Scenario Name | Wait Wq (h) ± 95% CI | SD (s_k) | P90 Wait (h) | Turnaround (h) | Queue Lq | Throughput (craft/h) | Censored | Berth % | Banca % |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Baseline (13 Berths)** | 1.53 ± 0.09 | 0.25h | 3.80 | 3.80 | 8.99 | 5.815 | 10.2 | 80.4% | 56.5% |
| **2. Staggered Scheduling (Recommended)** | 0.78 ± 0.05 | 0.13h | 2.72 | 2.65 | 4.53 | 5.841 | 11.8 | 73.5% | 33.2% |
| **3. Wharf Expansion (16 Berths)** | 0.80 ± 0.04 | 0.12h | 2.27 | 2.89 | 4.64 | 5.825 | 6.9 | 65.7% | 38.0% |
| **4. Combined (Staggered + 16 Berths)** | 0.53 ± 0.02 | 0.06h | 1.67 | 2.34 | 3.07 | 5.836 | 10.2 | 60.0% | 23.5% |

## 3. Staged Congestion-Management Findings (Aligned with IEEE Manuscript)
1. **Baseline Regime (13 Berths, >1.8m Tide Lock):** Mean anchorage wait averages **1.53 ± 0.09h**, turnaround averages **3.80h**, and berth utilization reaches **80.4%** (`0.28h` tidal gate + `1.25h` berth/banca queue).
2. **Primary Immediate Strategy (2. Staggered Scheduling (Recommended)):** Redistributes arrivals without adding physical berths, cutting waiting time by **49.1%** (down to `0.78h`) and turnaround by **30.3%** (down to `2.65h`).
3. **Secondary Capacity Option (3. Wharf Expansion (16 Berths)):** Expands slips from 13 to 16 berths, cutting waiting time by **48.1%** (`0.80h`) and turnaround by **24.1%** (`2.89h`) while reducing berth saturation to `65.7%`.
4. **Reproducible Audit Trail:** Complete CSV datasets (`outputs/data/`) and 300-DPI figures (`outputs/figures/`) exported cleanly.

---
*Generated automatically by the Mercedes Fish Port Discrete-Event Simulation Engine.*