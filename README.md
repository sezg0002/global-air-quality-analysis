# Global Air Quality Data Analysis

A personal **Data Engineering project** exploring real-world air pollution trends using the **OpenAQ public API**.  
This repository demonstrates an end-to-end **ETL pipeline** — from automated data ingestion to cleaning, analysis, and visualization.

---

## Overview

**Objective**  
Develop a fully reproducible Python pipeline that collects, transforms, and analyzes global air quality measurements  
(e.g., PM2.5, NO₂, O₃, CO) to identify environmental and geographic pollution patterns.

**Tech Stack**
- **Python:** `pandas`, `requests`, `matplotlib`, `openpyxl`
- **API Source:** [OpenAQ v3](https://docs.openaq.org/)
- **Data Outputs:** CSV + Excel (`data/processed/`)
- **Visualization:** Power BI and matplotlib
- **Architecture:** Modular ETL design → `fetch → transform → analyze`

---

## Project Structure

```
├── src/
│   ├── main.py              # Main pipeline orchestration
│   ├── fetch_data.py        # Data ingestion from OpenAQ API
│   ├── transform_data.py    # Data cleaning and normalization
│   ├── analyze_data.py      # Data analysis and visualization
│   ├── utils.py             # Helper utilities
│   └── config.py            # Configuration and environment handling
│
├── data/
│   └── sample_air_quality.csv   # Small demo dataset (for quick tests)
│
├── docs/
│   └── pollution_chart.png      # Example output chart
│
├── requirements.txt
├── report.md                    # Technical summary and key insights
├── .env.example                 # Example environment file
└── README.md
```

---

## Example Output

Below is an excerpt from the processed dataset and the resulting visualization.

| City        | Parameter | Average Value | Unit   |
|--------------|------------|----------------|--------|
| Delhi        | PM2.5      | 245.6          | µg/m³  |
| Beijing      | PM2.5      | 25.0           | µg/m³  |
| London       | NO₂        | 11.5           | ppb    |
| Tokyo        | O₃         | 1.5            | ppm    |
| Los Angeles  | O₃         | 0.04           | ppm    |

![Pollution Chart](docs/pollution_chart.png)

---

## Quickstart

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/global-air-quality-analysis.git
cd global-air-quality-analysis

# 2. Set up dependencies
pip install -r requirements.txt

# 3. Create your environment file
cp .env.example .env
# Add your OpenAQ API key in .env

# 4. Run the pipeline
python -m src.main
```

---

## Key Features

- Automated data retrieval from **OpenAQ v3 API**
- Support for **multiple global cities**
- Intelligent fallback for unavailable sensors or parameters
- Cleans and exports standardized datasets (UTF-8 CSV & XLSX)
- Produces summary statistics and a visualization image
- Robust error handling and logging for production-grade execution

---

## Next Steps

- Integrate external weather data (temperature, humidity, wind speed)
- Add time-series forecasting (ARIMA, Prophet, LSTM)
- Deploy as a cloud function or containerized microservice
- Extend dashboarding with Power BI or Streamlit

---

## License

This project is open-source and available under the MIT License.
