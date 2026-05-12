# Springer Capital - Data Engineering Assessment
**Author:** Sameer Ahammad Khan Patan

## Project Overview
This project builds a data pipeline to process referral program data, detect potential fraud, and generate a validation report using Python and Docker.

## Objective
- Load and profile 7 CSV data sources
- Clean and join tables
- Apply business logic to validate referral rewards
- Output a fraud detection report

## Project Structure
```
PythonProject/
├── main.py                    # Main pipeline script
├── Dockerfile                 # Docker configuration
├── requirements.txt           # Python dependencies
├── README.md                  # This file
├── data_profiling_report.csv  # Output: profiling results
├── referral_report.csv        # Output: final report (46 rows)
├── lead_log.csv               # Input data
├── paid_transactions.csv      # Input data
├── referral_rewards.csv       # Input data
├── user_logs.csv              # Input data
├── user_referral_logs.csv     # Input data
├── user_referral_statuses.csv # Input data
└── user_referrals.csv         # Input data
```

## Requirements
- Python 3.11+
- pandas 2.2.0
- openpyxl 3.1.2
- Docker Desktop

## How to Run Locally

### Step 1: Install dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run the pipeline
```bash
python main.py
```

## How to Run with Docker

### Step 1: Build Docker image
```bash
docker build -t springer_capital_de .
```

### Step 2: Run Docker container
```bash
docker run -v $(pwd)/output:/output springer_capital_de
```

## Output Files
| File | Description |
|------|-------------|
| referral_report.csv | Final report with 46 rows showing valid/invalid referrals |
| data_profiling_report.csv | Profiling report for all 7 tables |

## Business Logic Summary
- **Valid referral:** reward > 0, status Berhasil, transaction PAID/NEW, transaction after referral, same month, membership active
- **Invalid referral:** reward mismatch, missing transaction, expired membership, deleted account

## Pipeline Steps
1. Load all CSV files
2. Profile all tables
3. Clean and convert data types
4. Join all 7 tables
5. Apply fraud detection logic
6. Export final report