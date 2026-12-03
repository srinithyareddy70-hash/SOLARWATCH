# ☀️ SOLARWATCH
### Solar Activity & Space Weather Intelligence Dashboard

Monitor, analyze, and explore solar activity and space weather events using real-time data from NASA's DONKI (Database Of Notifications, Knowledge, Information).

SOLARWATCH is a Python-based interactive dashboard designed to visualize solar flares, coronal mass ejections (CMEs), and geomagnetic storms through analytics, data exploration, and space weather intelligence.

---

## 🚀 Project Overview

Space weather events can influence Earth's magnetosphere, satellites, communication systems, and other space-based technologies.

SOLARWATCH provides an interactive platform to explore solar activity data, identify patterns, visualize event distributions, and generate analytical reports.

## ✨ Key Features

- **Solar Activity Monitoring** – Track solar flares, CMEs, and geomagnetic storms.
- **Interactive Dashboard** – Explore space weather information through a Streamlit interface.
- **Data Analytics** – Analyze event distributions, trends, and temporal patterns.
- **Solar Flare Analysis** – Explore flare classifications and activity.
- **CME Intelligence** – Examine CME speeds, distributions, and potential threats.
- **Geomagnetic Storm Analysis** – Explore storm severity and Kp index information.
- **Correlation Analysis** – Investigate temporal relationships between solar flares and CMEs.
- **Data Visualization** – Interactive charts and analytical visualizations.
- **Report Generation** – Generate PDF intelligence reports.
- **CSV Export** – Export datasets for further analysis.
- **Date Filtering** – Explore solar activity across different analysis periods.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming |
| Streamlit | Interactive dashboard |
| Pandas | Data processing |
| NumPy | Numerical operations |
| Plotly | Data visualization |
| Requests | API communication |
| NASA DONKI API | Space weather data |

## 📁 Project Structure

```text
SOLARWATCH/
│
├── app.py
├── config.py
├── data_fetcher.py
├── data_processor.py
├── analytics.py
├── visualizations.py
├── utils.py
├── requirements.txt
├── README.md
└── .gitignore
```

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/srinithyareddy70-hash/SOLARWATCH.git
```

### 2. Navigate to the project directory

```bash
cd SOLARWATCH
```

### 3. Install dependencies

```bash
python3 -m pip install -r requirements.txt
```

### 4. Run the application

```bash
streamlit run app.py
```

### 5. Open the dashboard

Streamlit will provide a local URL, usually:

```text
http://localhost:8501
```

Open it in your browser to explore SOLARWATCH.

---

---

## 📸 SOLARWATCH Dashboard Preview

### 1. Main Dashboard
![Dashboard](screenshots/Dashboard.png)

### 2. Solar Activity Analytics
![Analytics](screenshots/Analytics.png)

### 3. Space Weather Intelligence
![Intelligence](screenshots/Intelligence.png)

### 4. Solar Flare and CME Correlation Insights
![Correlation Insights](screenshots/Correlation%20insight.png)

### 5. CME Speed Analytics
![Speed Analytics](screenshots/Speed%20Analytics.png)

---

## 🛰️ Data Source

This project uses NASA's Space Weather Database Of Notifications, Knowledge, Information (DONKI).

**Official API:** https://api.nasa.gov/

**Data provider:** NASA

## 🎯 Project Objectives

- Explore real-world space weather datasets.
- Apply Python-based data processing and analytics.
- Build interactive data visualization applications.
- Understand solar activity and space weather events.
- Develop a modular and maintainable software project.

## 🔮 Future Enhancements

- Advanced machine learning-based solar activity analysis.
- Improved space weather forecasting models.
- Additional NASA datasets and integrations.
- Deployment as a publicly accessible web application.

## ⚠️ Disclaimer

SOLARWATCH is an educational and analytical project. Its visualizations and analytical outputs are not official NASA forecasts or operational space weather warnings.

## 👩‍💻 Author

**Sri Nithya Reddy**

GitHub: [@srinithyareddy70-hash](https://github.com/srinithyareddy70-hash)

---

*Built with Python, Streamlit, and NASA space weather data. ☀️*
