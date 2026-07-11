# GitHub Engineering Activity Analytics Dashboard

A professional data analytics pipeline that collects GitHub activity data from major tech companies and loads it into BigQuery for Power BI visualization.

## Project Structure

```
github_analytics_dashboard/
├── config/           # Configuration files (keep config.py secret!)
├── pipeline/         # Core data pipeline modules
├── scheduler/        # Windows Task Scheduler scripts
├── logs/             # Pipeline run logs
├── powerbi/          # Power BI report files
├── tests/            # Unit tests
├── main.py           # Entry point
└── requirements.txt  # Python dependencies
```

## Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Credentials
```bash
# Copy the template
cp config/config_template.py config/config.py

# Edit config.py with your real values:
# - GITHUB_TOKEN
# - BIGQUERY_PROJECT_ID
# - BIGQUERY_KEY_PATH
```

### 3. Run the Pipeline
```bash
python main.py
```

## Configuration

Edit `config/settings.py` to customize:
- Which companies/organizations to track
- Number of repos per org
- Activity and health score weights
- API rate limit settings

## Security

- `config/config.py` is in `.gitignore` — **never commit it**
- `config/bigquery_key.json` is in `.gitignore` — **never commit it**
- Use `config/config_template.py` as reference only

## Tracked Companies

**Big Tech:** Google, Microsoft, Meta, Netflix, Uber, Airbnb, Spotify, Twitter

**Indian Tech:** Razorpay, Swiggy, Flipkart, Zomato, Paytm, PhonePe, CRED, Zepto
