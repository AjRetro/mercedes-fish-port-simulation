MERCEDES FISH PORT SIMULATION — USER & INSTALLATION GUIDE
========================================================================

Quantitative Modeling and Simulation of Boat Traffic Flow and Congestion
at the Mercedes Fish Port, Mercedes, Camarines Norte
University of Camarines Norte (UCN) — College of Computing and Multimedia Studies (CCMS)

This software combines an interactive 3D WebGL Digital Twin (live boats,
bancas, wharf berths, Pandawan fish market, and vehicles) with a SimPy
Discrete-Event Simulation (DES) Research Suite that scientifically
measures waiting times, turnaround times, anchorage queue lengths, and
berth utilization across policy scenarios.

------------------------------------------------------------------------
QUICK OVERVIEW OF WHAT YOU NEED
------------------------------------------------------------------------

To run this simulation on a Windows computer for the first time, you only need:
1. Python (free download from python.org)
2. This project folder (downloaded and extracted from a .zip archive)
3. One terminal setup step (takes about 2 minutes with internet access)
4. A modern web browser (Google Chrome, Microsoft Edge, or Firefox)

IMPORTANT: Do NOT try to open or run files from inside the compressed
.zip file. Always extract the folder completely first.

------------------------------------------------------------------------
PART 1: DOWNLOAD & INSTALL PREREQUISITES (FIRST TIME ONLY)
------------------------------------------------------------------------

Step 1: Download and Install Python
1. Open your web browser and go to: https://www.python.org/downloads/
2. Click the yellow "Download Python" button (Python 3.10 or newer;
   tested on Python 3.14).
3. Double-click the downloaded .exe installer to open it.
4. VERY IMPORTANT: Before clicking "Install Now", look at the bottom
   of the installer window and check the box:
   [x] Add python.exe to PATH  (or "Add Python to PATH")
5. Click "Install Now", wait until it finishes, then click "Close".

Step 2: Download and Extract the Simulation Folder
If downloading from GitHub:
1. Open the repository page in your web browser.
2. Click the green "<> Code" button -> click "Download ZIP".
3. Wait for the .zip file to finish downloading.

Extract the ZIP file properly:
1. Right-click the downloaded .zip file -> select "Extract All..."
2. Choose a simple, easy-to-find location such as your Desktop
   (for example: Desktop\Mercedes_Port_Simulation).
3. Click "Extract".
4. Open the extracted folder until you see files named app.py,
   requirements.txt, and run_simulation.py directly inside it.

------------------------------------------------------------------------
PART 2: FIRST-TIME SETUP (INSTALLING REQUIRED LIBRARIES)
------------------------------------------------------------------------

Step 3: Open PowerShell Inside the Project Folder
1. Open the extracted project folder in Windows File Explorer
   (where app.py and requirements.txt are visible).
2. Click once on the empty space in the top folder address bar
   (where the folder path is displayed).
3. Type:  powershell
   and press Enter.
4. A terminal window will open already pointing inside your folder.

Step 4: Create a Virtual Environment & Install Packages
Copy and paste these commands into PowerShell one at a time
(right-click inside PowerShell to paste, then press Enter):

1. Create the local Python environment (venv):

   python -m venv venv

   (Wait 10 to 20 seconds until the command prompt returns.)

2. Upgrade pip and install all required libraries inside venv:

   .\venv\Scripts\python.exe -m pip install --upgrade pip
   .\venv\Scripts\python.exe -m pip install -r requirements.txt

   (Note: Running .\venv\Scripts\python.exe directly avoids Windows
   PowerShell "running scripts is disabled" permission errors.)

Wait until installation completes ("Successfully installed ...").
You only need to do Part 1 and Part 2 once per computer.

------------------------------------------------------------------------
PART 3: HOW TO LAUNCH THE SIMULATION EVERY TIME
------------------------------------------------------------------------

1. Open the project folder (Mercedes_Port_Simulation) in File Explorer.
2. Click the top address bar -> type:  powershell  -> press Enter.
3. Run this command:

   .\venv\Scripts\streamlit.exe run app.py

4. After a few seconds, PowerShell will display:

   Local URL: http://localhost:8501

   (Note: Headless mode is enabled for stability, so your browser may
   not pop up automatically.)

5. Open Google Chrome or Microsoft Edge, click the address bar, and go to:

   http://localhost:8501

6. Keep the PowerShell window open in the background while using the app.
   When you are completely done, return to PowerShell and press Ctrl + C
   to stop the server.

------------------------------------------------------------------------
PART 4: HOW TO USE THE 3D DIGITAL TWIN (?view=3d)
------------------------------------------------------------------------

By default, http://localhost:8501 opens directly in the 3D Digital Twin.

Mouse & Camera Controls:
- Rotate / Orbit Camera: Hold Left-Click and drag
- Move / Pan Across Harbor: Hold Right-Click and drag
- Zoom In / Out: Scroll the Mouse Wheel
- Inspect Any Boat or Banca: Hover your mouse over any vessel to see its
  name, type, catch tier, draft (m), cargo count (banyeras), and remaining
  unload timer
- Quick Camera Views (Bottom-Right Bar): Click Overview, Wharf, Market,
  Bay, or Beacon to glide smoothly to each zone

Top Control Bar:
- Clock Badge (Dawn / Day / Dusk / Night): Click to cycle between morning
  bulungan dawn (05:36 AM), noon, sunset, and night lighting
- Pause / Play: Freezes or resumes live port operations
- 1x / 2x / 5x: Speeds up or slows down boats, bancas, unloading timers,
  porters, vehicles, and clock together smoothly
- Reset Icon (Circular Arrow): Resets simulated time (05:36 AM) and zeros
  both Boats Landed and Banyeras Unloaded cleanly
- Theme Icon (Sun): Switches overlay panels between Dark and Light glass
- Settings Button:
  - Fleet & Infrastructure: Adjust commercial boats (12), shuttle bancas (8),
    wharf berths (13), unloading speed, or toggle the >1.8m Low-Tide Gate
  - Policy Scenarios: Switch live between:
    1. Baseline Port Operations (13 berths, tidal lock)
    2. Staggered Vessel Scheduling (Recommended Immediate Strategy)
    3. Wharf Expansion (16 Berths) (Capacity Option)
    4. Combined (Staggered + 16 Berths)
  - Atmosphere & UI: Jump to Dawn, Noon, Sunset, or Night, or adjust waves
- Analytics Button: Opens live counters (Live Queue Wait, Avg Berth Util,
  Boats Landed, Banyeras Unloaded) and the SimPy Scenario Comparison Table.
  - Click "Open Full SimPy Research Report ->" at the bottom-right of
    this modal to open the full statistical research dashboard.

------------------------------------------------------------------------
PART 5: HOW TO USE THE FULL SIMPY RESEARCH SUITE (?view=report)
------------------------------------------------------------------------

Open this dashboard by clicking "Open Full SimPy Research Report ->"
inside the 3D Analytics modal (or visiting http://localhost:8501/?view=report).
To return to the 3D view at any time, click "Launch 3D Digital Twin ->" at
the top-right.

Left Sidebar Settings:
1. Physical Harbor Topology: Check "Match Paper Config (13 Berths · 8 Bancas
   · Tide Gate)" to keep parameters aligned with the IEEE study. Adjust
   berths (13 vs 16), bancas (8), channel capacity, or uncheck the Tidal Gate
   to test unrestricted port access.
2. Maritime Demand & Arrivals: Adjust "Base Vessel Arrival Intensity"
   (default 2.60, matching congested ~80% baseline occupancy) and banca
   capacity.
3. Field Data & Simulation Engine: Optionally upload a field log .csv file,
   set Warm-Up Period (24 hrs, removes empty-port startup bias), Observation
   Window (168 hrs = 7 days), and Independent CRN Replications (5 default for
   speed; up to 30 max).

The 5 Research Tabs:
1. Operations & Telemetry:
   - Single-run 168-hour traffic telemetry: Mean Anchorage Wait (Wq),
     Turnaround Time (T_port), Queue Length (Lq), Little's Law Deviation
     (Lq = lambda × Wq), Berth Utilization (rho_b), Banca & Channel
     Utilization, and Mean Service Time (S).
   - Charts: Waiting time histogram, Direct vs. Lightering breakdown donut,
     and 24-hour diurnal bulungan rush vs. tidal depth curve.
2. Objective Scorecard:
   - Maps live simulation measurements directly to the 4 research
     objectives and Equations (1) to (7) of the IEEE paper.
3. Scenario Matrix & Traffic Impact:
   - Runs Common Random Numbers (CRN) experiments comparing Baseline (13
     Berths), Staggered Scheduling (Recommended First), Wharf Expansion (16
     Berths), and Combined (Staggered + 16 Berths).
   - Click "Run Arrival Traffic Intensity Sweep" to graph how rising boat
     traffic pushes berth occupancy past ~80% and triggers nonlinear queues.
4. Stochastic PRNG Engine:
   - Displays the Lehmer Multiplicative Congruential Generator
     (M31 = 2^31 - 1, a = 16,807) primitive-root proof and 2D Spectral Lattice
     uniformity scatter plot.
5. Validation & Paper Export:
   - Shows Deterministic D/D/1 Benchmark (VERIFIED), empirical field
     validation metrics (Welch's t-test, MAE, RMSE), and three one-click
     downloads:
     - Research Report (.pdf)
     - Scenario & Diurnal Tables (.xlsx)
     - Raw Vessel Event Log (.csv)

------------------------------------------------------------------------
PART 6: OPTIONAL COMMAND-LINE VERIFICATION & BATCH REPORTS
------------------------------------------------------------------------

With PowerShell open inside the project folder:

- Run all unit tests (verifies math, PRNG, tidal gate, scenarios, 3D HTML):

  .\venv\Scripts\python.exe -m unittest tests\test_simulation.py -v

- Run the full 30-replication batch suite (~2.5 to 3 minutes):

  .\venv\Scripts\python.exe run_simulation.py

  Generates updated 300-DPI figures in outputs/figures/, full CSV logs in
  outputs/data/, and summary reports in outputs/reports/.

------------------------------------------------------------------------
PART 7: INCLUDED GUIDES & FOLDER STRUCTURE
------------------------------------------------------------------------

- app.py
  Main Streamlit entry point (?view=3d and ?view=report)

- run_simulation.py
  Batch script for 30-replication CRN runs, CSV exports, and 300-DPI figures

- requirements.txt
  Exact list of Python packages required to run the project

- src/
  Core modules (model.py, scenarios.py, resources.py, stats.py, prng.py,
  port_3d_engine.py, interactive_charts.py, etc.)

- outputs/reports/
  PDF & Excel guides: Presenter_Guide_and_Notes.pdf,
  Full_SimPy_Research_Guide.pdf, Oct14_Field_Observation_Sheets_v2.xlsx,
  and generated Markdown packs

- outputs/data/
  Exported .csv datasets (120 replication records, baseline event log,
  diurnal profile, sensitivity sweep)

- outputs/figures/
  High-resolution 300-DPI .png charts for thesis and IEEE publication

- tests/
  Automated verification test suite (test_simulation.py)

------------------------------------------------------------------------
TROUBLESHOOTING (COMMON ISSUES & EASY FIXES)
------------------------------------------------------------------------

1. "'python' is not recognized as an internal or external command"
   Python was installed without checking "Add python.exe to PATH".
   Re-run the Python installer, choose Modify (or reinstall), and make
   sure "Add python.exe to PATH" is checked.

2. PowerShell says "running scripts is disabled on this system"
   Do not run .\venv\Scripts\activate. Instead, always run commands
   directly using .\venv\Scripts\python.exe and .\venv\Scripts\streamlit.exe.

3. Browser shows "This site can't be reached (localhost:8501)"
   Make sure PowerShell is still open and shows "Local URL:
   http://localhost:8501". Do not close PowerShell while using the app.

4. "Port 8501 is already in use" or another app opens instead
   Run on a different port:
   .\venv\Scripts\streamlit.exe run app.py --server.port 8502
   Then open http://localhost:8502 in your browser.

5. 3D harbor screen appears black or slow
   Ensure Hardware Acceleration / WebGL is enabled in Chrome or Edge
   (chrome://settings/system -> "Use graphics acceleration when available").
   An active internet connection is also needed on first load for Three.js
   CDN assets.

6. "Open Full SimPy Research Report ->" shows a brief loading spinner
   On the first load of Tab 1 or Tab 3, SimPy runs multi-day replications
   (5 to 15 seconds). Keep the tab open until the charts appear; subsequent
   views load instantly from cache.
