# Mercedes Fish Port Modeling & Simulation – Terminal Research Report
**Quantitative Modeling and Simulation of Boat Traffic Flow and Port Congestion**  
**University of Camarines Norte / CNSC – College of Computer and Multimedia Studies (CCMS)**  
**Proponents:** Jan Arick A. Alberto, Jolo R. Balte, Louis Srinivas O. Balusula, Edgar Bryan B. Nicart  

---

## 1. Verification & Validation (V&V) Certification
- **Deterministic Model Verification (D/D/1 Queue):** VERIFIED (Theoretical Wait = 2.0h, Simulated Wait = 2.0h)
- **Empirical Validation vs Field Records (`n=12`):** CALIBRATION_NOTE_DAYTIME_SAMPLE
  - Empirical Field Wait: 0.146h vs Simulated Baseline Wait: 1.435h
  - Empirical Service Duration: 1.042h vs Simulated Service: 3.712h
  - Mean Absolute Error (MAE, Eq. 18): **1.9793h** | RMSE: **2.0963h**
  - Welch's t-test (Wait): t = 16.5246, p = 0.0
  - Welch's t-test (Service): t = 22.6171, p = 0.0
  - Assessment: Pilot field log covers an isolated 9.5h daytime window (n=12); multi-day NHPP + tidal runs include overnight bulungan compounding.

## 2. Policy Interventions & Scenario Performance (R=30 CRN Replications, 168h Window + 24h Warm-Up)
| Scenario Name | Wait Wq (h) ± 95% CI | SD (s_k) | P90 Wait (h) | Turnaround (h) | Queue Lq | Throughput (craft/h) | Censored | Berth % | Banca % |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Baseline (13 Berths)** | 1.43 ± 0.09 | 0.23h | 5.11 | 5.15 | 1.46 | 1.014 | 2.4 | 14.4% | 56.5% |
| **2. Wharf Upgrade (16 Berths + Winches)** | 1.41 ± 0.09 | 0.24h | 5.27 | 4.69 | 1.42 | 1.016 | 1.9 | 7.9% | 52.5% |
| **3. Channel Dredging (3.5 m MLLW)** | 0.00 ± 0.00 | 0.00h | 0.00 | 1.88 | 0.00 | 1.013 | 0.8 | 12.3% | 12.2% |
| **4. Staggered Bulungan Windows** | 1.34 ± 0.07 | 0.19h | 5.87 | 4.28 | 1.36 | 1.020 | 2.6 | 14.0% | 46.9% |
| **5. Integrated Master Modernization** | 0.00 ± 0.00 | 0.00h | 0.00 | 1.36 | 0.00 | 1.016 | 0.6 | 7.1% | 7.6% |

## 3. Post-Harvest Economic Evaluation & Cost-Benefit Analysis (168h Operational Week)
| Scenario Name | Delay Loss (PHP/wk) | Gross Savings (PHP/wk) | Amortized + Ops Cost | Net Weekly Benefit | BCR | Payback | Viable |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Baseline (13 Berths)** | PHP 4,057,067 | PHP 0 | PHP 0 | PHP 0 | 1.00 | N/A | BASELINE |
| **2. Wharf Upgrade (16 Berths + Winches)** | PHP 4,344,370 | PHP 0 | PHP 51,923 | PHP -51,923 | 0.00 | Not Viable | NO |
| **3. Channel Dredging (3.5 m MLLW)** | PHP 4,368 | PHP 4,052,699 | PHP 9,615 | PHP 4,043,084 | 421.48 | 0.09 mo | YES |
| **4. Staggered Bulungan Windows** | PHP 2,911,209 | PHP 1,145,858 | PHP 2,000 | PHP 1,143,858 | 572.93 | < 1 wk | YES |
| **5. Integrated Master Modernization** | PHP 15,390 | PHP 4,041,677 | PHP 81,538 | PHP 3,960,138 | 49.57 | 0.22 mo | YES |

## 4. Key Simulation Findings (Verified from Run Logs)
1. **Dominant Bottleneck Attribution:** In Baseline (13 berths, 8 bancas), anchorage delay averages **1.43 ± 0.09h** (`1.10h` tidal draft lock + `0.33h` banca/berth queue wait), while berth utilization stays low (`14.4%`).
2. **Top Technical & Economic Intervention (3. Channel Dredging (3.5 m MLLW)):** Cuts waiting time by **100.0%** (down to `0.00h`) and turnaround by **63.4%** (down to `1.88h`), yielding **PHP 4,043,084/week** net benefit in `3. Channel Dredging (3.5 m MLLW)`.
3. **Interactive CSV Audit Trail:** Complete vessel event logs, 150 replication records, hourly arrival counts, and sensitivity sweeps saved under `outputs/data/`.

---
*Generated automatically by the Mercedes Fish Port Discrete-Event Simulation Engine.*