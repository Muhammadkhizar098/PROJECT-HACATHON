# Banggood Product Data Pipeline & Analysis
This repository contains a complete pipeline scaffold for the *Banggood Product Data* hackathon:
- Scrape product data for selected categories from Banggood.com
- Clean & transform data using pandas
- Run exploratory analysis and save plots
- Load data into a SQL database (SQLite by default; optional SQL Server using pyodbc)
- Run example aggregated SQL queries

**Note about the provided PDF (assignment spec):**
The original assignment PDF was uploaded by the user and is available in the working directory at:
`/mnt/data/📄 Data Engineering HACKATHON – Batch 3.pdf`

## Structure
- `scraper.py` — Scrapes Banggood category pages (requests + BeautifulSoup) with pagination
- `cleaner.py` — Cleans scraped CSV and generates derived features
- `etl_sql.py` — Loads cleaned data into SQLite and optionally SQL Server
- `analysis.py` — Runs exploratory analyses and saves plots
- `sql_queries.sql` — Example aggregated queries
- `config.yaml` — Config for categories and limits
- `requirements.txt` — Python dependencies
- `run_all.sh` — Example run script to execute steps sequentially

## How to use
1. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate   # or venv\Scripts\activate on Windows
   pip install -r requirements.txt
   ```

2. Edit `config.yaml` to set categories, pages per category, or database connection details.

3. Run the full pipeline:
   ```bash
   bash run_all.sh
   ```

Notes:
- Scraping requires internet access and may be blocked by the site. Consider using Selenium if requests fail.
- For SQL Server, provide a valid ODBC connection string in `config.yaml` and ensure ODBC drivers are installed.

## Files inside the zip
All pipeline files, example SQL queries, and a sample README are included.

