# ============================================
# GITHUB ANALYTICS DASHBOARD - CONFIG TEMPLATE
# ============================================
# INSTRUCTIONS:
# 1. Copy this file
# 2. Rename the copy to config.py
# 3. Fill in your real values below
# 4. NEVER commit config.py to GitHub
# 5. config.py is already in .gitignore
# ============================================

# GitHub Personal Access Token
# Get from: github.com → Settings →
# Developer Settings → Personal Access Tokens
GITHUB_TOKEN = "your_github_token_here"

# Google Cloud BigQuery Settings
# Get from: console.cloud.google.com
BIGQUERY_PROJECT_ID = "your_gcp_project_id"
BIGQUERY_DATASET_ID = "github_analytics"
BIGQUERY_KEY_PATH = "config/bigquery_key.json"

# Do NOT change these below
LOG_LEVEL = "INFO"
