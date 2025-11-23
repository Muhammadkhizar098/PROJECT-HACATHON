#!/usr/bin/env bash
set -e
echo "Running scraper..."
python3 scraper.py
echo "Cleaning..."
python3 cleaner.py
echo "Loading into DB..."
python3 etl_sql.py
echo "Running analysis..."
python3 analysis.py
echo "Done. Check data/, outputs/, and data/banggood.db"
