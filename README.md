# SQL-Driven Finance Dashboard

This project showcases an end-to-end workflow:

- A **Python** script creates a **SQLite** database with finance data.
- An **SQL query** (INNER JOIN, GROUP BY, HAVING, SUM, AVG) processes the data.
- The result is exported as `frontend/public/data/data_report.json`.
- A **React + Vite + Tailwind + Recharts** frontend consumes the JSON and renders a dashboard.
- **GitHub Actions** builds and deploys the app to **GitHub Pages**.
