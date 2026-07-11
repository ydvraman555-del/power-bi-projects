# GitHub Engineering Activity Analytics Dashboard: Brain & System Map

This document serves as a persistent brain, memory, and map of the **GitHub Engineering Activity Analytics Dashboard** project. It outlines the project's purpose, architecture, codebase structure, configurations, and operational workflows.

---

## 1. Project Overview

A professional data analytics pipeline that collects GitHub activity and engineering health data from major global tech companies and prominent Indian startups, processes and calculates key metrics, and loads the structured data into Google BigQuery for reporting and Power BI visualization.

### Key Target Audiences & Segments
- **Big Tech:** Google, Microsoft, Meta (Facebook), Netflix, Uber, Airbnb, Spotify, Twitter.
- **Indian Tech:** Razorpay, Swiggy, Flipkart, Zomato, Paytm, PhonePe, CRED, Zepto.

---

## 2. Technical Architecture & Data Flow

The project is structured as a 5-step ETL/ELT pipeline executed sequentially in [main.py](file:///c:/Users/HP/Downloads/github_analytics_dashboard/main.py):

```mermaid
graph TD
    A[Start Pipeline] --> B[Step 1: Verify BigQuery Connection & Tables]
    B --> C[Step 2: Collect GitHub API Data]
    C --> D[Step 3: Clean & Validate Data]
    D --> E[Step 4: Calculate KPI Metrics & Scores]
    E --> F[Step 5: Load Structured Data to BigQuery]
    F --> G[End / Trigger Power BI Refresh]
```

### Steps Breakdown
1. **Verification (`pipeline/bigquery_handler.py`):**
   - Connects to Google BigQuery using a service account key file (`config/bigquery_key.json`).
   - Ensures target tables (`companies`, `trending_repos`, `languages`, `repo_health`, `india_ecosystem`) exist; if not, creates them with the predefined schemas.
2. **Collection (`pipeline/collector.py`):**
   - Interacts with GitHub REST API via `requests` and authentication tokens (`GITHUB_TOKEN`).
   - Tracks rate limits dynamically and backs off if limits are approaching.
   - Fetches repository-level and organization-level statistics.
3. **Cleaning (`pipeline/cleaner.py`):**
   - Sanitizes and validates data types (safe casting for `int`, `float`, `string`, `date`).
   - Handles nulls and formatting issues from API payloads.
4. **Metrics Calculation (`pipeline/calculator.py`):**
   - Calculates **Activity Score**, **Health Score**, **Velocity Status**, and **Momentum Status** using weighted rules based on configurations in [settings.py](file:///c:/Users/HP/Downloads/github_analytics_dashboard/config/settings.py).
5. **Loading (`pipeline/exporter.py`):**
   - Appends enriched and calculated records into Google BigQuery in batches.

---

## 3. Directory & File Reference

- **[config/](file:///c:/Users/HP/Downloads/github_analytics_dashboard/config/)**: Core configuration directory
  - [config.py](file:///c:/Users/HP/Downloads/github_analytics_dashboard/config/config.py): Contains runtime secrets (e.g. GitHub API token and BigQuery Project ID). *Excluded from git.*
  - [config_template.py](file:///c:/Users/HP/Downloads/github_analytics_dashboard/config/config_template.py): Safe template for credentials.
  - [settings.py](file:///c:/Users/HP/Downloads/github_analytics_dashboard/config/settings.py): Centralized pipeline settings, organization tracking lists, scoring weights, and status thresholds.
- **[pipeline/](file:///c:/Users/HP/Downloads/github_analytics_dashboard/pipeline/)**: Data processing components
  - [bigquery_handler.py](file:///c:/Users/HP/Downloads/github_analytics_dashboard/pipeline/bigquery_handler.py): BigQuery schema creation, connection testing, and setup verification.
  - [collector.py](file:///c:/Users/HP/Downloads/github_analytics_dashboard/pipeline/collector.py): Fetches live repository metadata from the GitHub API.
  - [cleaner.py](file:///c:/Users/HP/Downloads/github_analytics_dashboard/pipeline/cleaner.py): Standardizes datatypes and handles validation.
  - [calculator.py](file:///c:/Users/HP/Downloads/github_analytics_dashboard/pipeline/calculator.py): Evaluates KPIs, activity scores, health scores, and velocity trends.
  - [exporter.py](file:///c:/Users/HP/Downloads/github_analytics_dashboard/pipeline/exporter.py): Exporter code to push processed metrics to BigQuery.
- **[scheduler/](file:///c:/Users/HP/Downloads/github_analytics_dashboard/scheduler/)**: Automation and scheduling
  - [run_pipeline.bat](file:///c:/Users/HP/Downloads/github_analytics_dashboard/scheduler/run_pipeline.bat): Daily batch script that shuts down open Power BI instances (to prevent locking), runs `main.py`, and logs execution outcomes.
  - [setup_instructions.md](file:///c:/Users/HP/Downloads/github_analytics_dashboard/scheduler/setup_instructions.md): Guide for configuring the daily task in Windows Task Scheduler.
- **[tests/](file:///c:/Users/HP/Downloads/github_analytics_dashboard/tests/)**: Automated checks
  - [test_pipeline.py](file:///c:/Users/HP/Downloads/github_analytics_dashboard/tests/test_pipeline.py): Comprehensive test suite verifying configurations, API connectivity, cleaning, calculations, and BigQuery exporters.
- **[logs/](file:///c:/Users/HP/Downloads/github_analytics_dashboard/logs/)**: Output log files.
  - `pipeline.log`: Standard log containing debug information, warnings, and error traces.

---

## 4. Key Metrics and Logic

### Weighted Calculations
* **Activity Score (Weight-based):**
  - Commits (last 30 days): **35%**
  - Active Repositories (last 30 days): **25%**
  - Total Contributors: **20%**
  - Merged PRs (last 30 days): **15%**
  - Closed Issues (last 30 days): **5%**

* **Health Score (Out of 100 max points):**
  - Has `README.md`: **15 pts**
  - Has License: **10 pts**
  - Has Continuous Integration (CI): **15 pts**
  - Commit Frequency (Recency): **25 pts**
  - Issue Response Rate: **20 pts**
  - Contributor Count: **15 pts**

### Status Thresholds
* **Activity Status:** `EXCELLENT` (>=80), `ACTIVE` (>=60), `MODERATE` (>=40), `LOW` (<40)
* **Health Status:** `EXCELLENT` (>=80), `GOOD` (>=60), `FAIR` (>=40), `POOR` (<40)
* **Velocity Status:** `VIRAL` (>=5), `RISING` (>=2), `STABLE` (>=0), `DECLINING` (<0)

---

## 5. Operations & Troubleshooting

### Daily Executions
1. Power BI Desktop (`PBIDesktop.exe`) is killed if open to release locks on exported resources.
2. Code fetches latest records from GitHub API (typically takes 10-15 minutes, using ~200 API calls).
3. Enriched records are validated and uploaded to Google BigQuery.

### Manual Running & Verification
* Run Pipeline:
  ```bash
  python main.py
  ```
* Run Tests:
  ```bash
  python tests/test_pipeline.py
  ```
* Logs Check:
  Always check [logs/pipeline.log](file:///c:/Users/HP/Downloads/github_analytics_dashboard/logs/pipeline.log) for verbose execution steps and errors.
