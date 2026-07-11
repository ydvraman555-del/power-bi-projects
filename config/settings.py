# ============================================
# ALL PROJECT SETTINGS
# Change values here to customize project
# ============================================

# Companies to track
COMPANIES = {
    "big_tech": [
        {"name": "Google",    "org": "google"},
        {"name": "Microsoft", "org": "microsoft"},
        {"name": "Meta",      "org": "facebook"},
        {"name": "Netflix",   "org": "netflix"},
        {"name": "Uber",      "org": "uber"},
        {"name": "Airbnb",    "org": "airbnb"},
        {"name": "Spotify",   "org": "spotify"},
        {"name": "Twitter",   "org": "twitter"}
    ],
    "indian_tech": [
        {"name": "Razorpay",  "org": "razorpay"},
        {"name": "Swiggy",    "org": "swiggy"},
        {"name": "Flipkart",  "org": "flipkart"},
        {"name": "Zomato",    "org": "zomato"},
        {"name": "Paytm",     "org": "paytm"},
        {"name": "PhonePe",   "org": "PhonePe"},
        {"name": "CRED",      "org": "CRED-CLUB"},
        {"name": "Zepto",     "org": "zepto-dev"}
    ]
}

# Pipeline settings
MAX_REPOS_PER_ORG = 100
TRENDING_REPOS_COUNT = 50
DAYS_FOR_ACTIVE_CHECK = 30
API_RETRY_ATTEMPTS = 3
API_RETRY_DELAY = 5
API_SLEEP_BETWEEN_CALLS = 0.15

# BigQuery settings
BIGQUERY_LOCATION = "US"
BATCH_SIZE = 1000

# Activity score weights
ACTIVITY_WEIGHTS = {
    "commits_30d": 0.35,
    "active_repos_30d": 0.25,
    "total_contributors": 0.20,
    "merged_prs_30d": 0.15,
    "closed_issues_30d": 0.05
}

# Health score weights  
HEALTH_WEIGHTS = {
    "has_readme": 15,
    "has_license": 10,
    "has_ci": 15,
    "commit_frequency": 25,
    "issue_response": 20,
    "contributors": 15
}

# Status thresholds
ACTIVITY_THRESHOLDS = {
    "EXCELLENT": 80,
    "ACTIVE": 60,
    "MODERATE": 40,
    "LOW": 0
}

HEALTH_THRESHOLDS = {
    "EXCELLENT": 80,
    "GOOD": 60,
    "FAIR": 40,
    "POOR": 0
}

VELOCITY_THRESHOLDS = {
    "VIRAL": 5,
    "RISING": 2,
    "STABLE": 0,
    "DECLINING": -999
}
