SOLARWATCH — PROFESSIONAL DASHBOARD EDITION

WHAT'S INCLUDED
- app.py: redesigned dark space-tech dashboard with four navigation tabs
- app_backup.py: original dashboard preserved as a backup
- config.py, data_fetcher.py, data_processor.py, analytics.py,
  visualizations.py, utils.py: original supporting modules
- requirements.txt: project dependencies

DASHBOARD NAVIGATION
1. Overview & Event Explorers
2. Analytics
3. Intelligence
4. Reports & Downloads

The existing NASA DONKI data workflow, charts, event explorers,
intelligence analysis, CSV exports, and PDF report code are retained.

RUN ON macOS
1. Unzip this folder.
2. Open the solarwatch_modular folder in VS Code.
3. Open Terminal in that folder.
4. (Recommended) Create and activate a virtual environment:
   python3 -m venv .venv
   source .venv/bin/activate
5. Install dependencies:
   python3 -m pip install -r requirements.txt
6. Start the dashboard:
   streamlit run app.py

If your virtual environment is already active, skip step 4.
To restore the original dashboard, rename app_backup.py to app.py
(after saving the redesigned app.py under another name).

DATA NOTE
The app retrieves event data from NASA DONKI over the internet.
An internet connection is required for live data retrieval.
