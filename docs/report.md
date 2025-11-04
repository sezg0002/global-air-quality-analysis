# Global Air Quality Data Analysis — Report

This document summarizes the results and findings from the automated air quality data pipeline.

## Summary
- **Data Source:** [OpenAQ API (v3)](https://docs.openaq.org/)
- **Records Collected:** ~55,000 (multi-city aggregation)
- **Main Parameters:** PM2.5, NO₂, O₃, CO
- **Geographic Coverage:** Los Angeles, Delhi, Beijing, São Paulo, London, Tokyo
- **Time Range:** Most recent hourly and daily measurements available per location
- **Processing:** Automated ETL using Python (Requests, Pandas), data stored as CSV and visualized in Power BI

## Key Insights
- **PM2.5** levels remain highest in **Delhi** and **Beijing**, often exceeding WHO thresholds.
- **NO₂** concentrations are strongly linked to urban density and traffic activity (notably in **Los Angeles** and **London**).
- **O₃** levels show inverse correlation with particulate matter, likely due to atmospheric chemical interactions.
- Variability patterns differ by hemisphere — southern cities like **São Paulo** show lower CO and PM2.5 despite large populations.
- The adaptive pipeline successfully handled API limitations (rate-limit, missing sensors) and ensured consistent data retrieval.

## Technical Highlights
- Dynamic API querying with automatic city selection and fallback to available sensors.
- Robust error handling for HTTP 401/404/422/429 responses.
- Modular ETL architecture: data fetching, cleaning, aggregation, and export for analytics.
- Supports both real-time updates and historical refresh scheduling.

## Next Steps
- Integrate external weather datasets (temperature, humidity, wind) for correlation analysis.
- Add machine-learning models to predict short-term pollution peaks.
- Deploy a scheduled version on a cloud function (e.g., Azure or AWS Lambda) for daily updates.
- Extend visualization dashboards to include temporal comparisons across continents.
