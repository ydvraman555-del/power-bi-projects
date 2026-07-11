# Windows Task Scheduler Setup Guide

## Quick Setup (5 Minutes)

### Step 1: Open Task Scheduler
1. Press `Win + R` on keyboard
2. Type `taskschd.msc`
3. Press Enter

### Step 2: Create Basic Task
1. Click **Create Basic Task** on right panel
2. Name: `GitHub Analytics Daily`
3. Description: `Auto refresh GitHub data daily`
4. Click **Next**

### Step 3: Set Trigger (When to run)
1. Choose: **Daily**
2. Click **Next**
3. Set start date: Today
4. Set start time: `09:00:00 AM`
5. Recur every: `1 days`
6. Click **Next**

### Step 4: Set Action (What to run)
1. Choose: **Start a program**
2. Click **Next**
3. Program/script: Click **Browse**
4. Navigate to your project folder
5. Select: `scheduler/run_pipeline.bat`
6. Start in: Your project folder path
7. Click **Next**

### Step 5: Finish & Test
1. Check **Open Properties dialog when done**
2. Click **Finish**

### Step 6: Configure Advanced Settings
1. In Properties window go to **General** tab
2. Check **Run whether user is logged on or not**
3. Check **Run with highest privileges**
4. Click **OK**
5. Enter Windows password when asked

### Step 7: Add Backup Trigger
1. Right click your task
2. Properties -> Triggers tab
3. Click **New**
4. Daily at `03:00 PM`
5. Click **OK**

### Step 8: Test Manually
1. Right click task
2. Click **Run**
3. Wait 5-10 minutes
4. Check `logs/pipeline.log` for success

## Verify Automation Working

After 24 hours check:
- Task Scheduler history
- BigQuery row counts increased
- pipeline.log has new entries

## What Happens Daily

1. Power BI is closed if open to avoid locking files.
2. Fresh data is collected from the GitHub API.
3. Raw data is cleaned, validated, and computed.
4. Enriched metrics are appended to Google BigQuery.

## Troubleshooting

If pipeline fails:
1. Check `logs/pipeline.log` for errors
2. Verify GitHub token still valid
3. Verify BigQuery key file exists
4. Test manually: `python main.py`

If Task Scheduler not running:
1. Check task is enabled
2. Verify Windows password correct
3. Check "Run whether logged on or not"

## Important Notes

- Pipeline takes 10-15 minutes per run
- Uses about 200 GitHub API calls per run
- BigQuery free tier easily handles this
- Logs help debug any issues
- Power BI refreshes when you open it next
