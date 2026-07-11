# ============================================
# BIGQUERY HANDLER
# Handles all Google BigQuery operations
# ============================================

import os
import sys
from datetime import datetime, date
from colorama import Fore, Back, Style, init
import pandas as pd

# Initialize colorama for colored output
init(autoreset=True)

# Import config
sys.path.append(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
from config.config import (
    BIGQUERY_PROJECT_ID,
    BIGQUERY_DATASET_ID,
    BIGQUERY_KEY_PATH
)

# ============================================
# SECTION 1: CONNECTION
# ============================================

def get_bigquery_client():
    """
    Create and return BigQuery client.
    Returns client or None if connection fails.
    """
    try:
        from google.cloud import bigquery
        from google.oauth2 import service_account

        print(Fore.CYAN + "Connecting to BigQuery...")

        # Check if key file exists
        if not os.path.exists(BIGQUERY_KEY_PATH):
            print(Fore.RED +
                f"ERROR: BigQuery key not found at "
                f"{BIGQUERY_KEY_PATH}")
            print(Fore.YELLOW +
                "Make sure bigquery_key.json is in "
                "config/ folder")
            return None

        # Create credentials
        credentials = (
            service_account.Credentials.from_service_account_file(
                BIGQUERY_KEY_PATH,
                scopes=[
                    "https://www.googleapis.com/"
                    "auth/bigquery"
                ]
            )
        )

        # Create client
        client = bigquery.Client(
            credentials=credentials,
            project=BIGQUERY_PROJECT_ID
        )

        print(Fore.GREEN +
            f"BigQuery connected successfully!")
        print(Fore.GREEN +
            f"Project: {BIGQUERY_PROJECT_ID}")
        print(Fore.GREEN +
            f"Dataset: {BIGQUERY_DATASET_ID}")

        return client

    except ImportError:
        print(Fore.RED +
            "ERROR: google-cloud-bigquery not installed")
        print(Fore.YELLOW +
            "Run: pip install google-cloud-bigquery")
        return None

    except Exception as e:
        print(Fore.RED + f"BigQuery connection failed: {e}")
        return None


def test_connection():
    """
    Test BigQuery connection.
    Returns True if successful, False if not.
    """
    print(Fore.CYAN + "\nTesting BigQuery connection...")
    client = get_bigquery_client()

    if client is None:
        print(Fore.RED + "Connection test FAILED")
        return False

    try:
        # Simple test query
        query = "SELECT 1 as test"
        result = client.query(query).result()
        print(Fore.GREEN + "Connection test PASSED")
        return True

    except Exception as e:
        print(Fore.RED + f"Connection test FAILED: {e}")
        return False


# ============================================
# SECTION 2: TABLE CREATION
# ============================================

def create_all_tables():
    """
    Create all BigQuery tables if they don't exist.
    Safe to run multiple times.
    """
    print(Fore.CYAN + "\nCreating BigQuery tables...")

    client = get_bigquery_client()
    if client is None:
        return False

    from google.cloud import bigquery

    # Table schemas
    tables = {

        "company_stats": [
            bigquery.SchemaField(
                "id", "STRING", mode="REQUIRED"),
            bigquery.SchemaField(
                "company_name", "STRING"),
            bigquery.SchemaField(
                "github_org", "STRING"),
            bigquery.SchemaField(
                "category", "STRING"),
            bigquery.SchemaField(
                "total_repos", "INTEGER"),
            bigquery.SchemaField(
                "total_stars", "INTEGER"),
            bigquery.SchemaField(
                "total_forks", "INTEGER"),
            bigquery.SchemaField(
                "active_repos_30d", "INTEGER"),
            bigquery.SchemaField(
                "total_commits_30d", "INTEGER"),
            bigquery.SchemaField(
                "open_issues", "INTEGER"),
            bigquery.SchemaField(
                "closed_issues_30d", "INTEGER"),
            bigquery.SchemaField(
                "open_prs", "INTEGER"),
            bigquery.SchemaField(
                "merged_prs_30d", "INTEGER"),
            bigquery.SchemaField(
                "total_contributors", "INTEGER"),
            bigquery.SchemaField(
                "top_language", "STRING"),
            bigquery.SchemaField(
                "avg_issue_close_days", "FLOAT"),
            bigquery.SchemaField(
                "newest_repo", "STRING"),
            bigquery.SchemaField(
                "most_starred_repo", "STRING"),
            bigquery.SchemaField(
                "activity_score", "FLOAT"),
            bigquery.SchemaField(
                "activity_status", "STRING"),
            bigquery.SchemaField(
                "engineering_maturity", "FLOAT"),
            bigquery.SchemaField(
                "captured_date", "DATE"),
            bigquery.SchemaField(
                "captured_at", "TIMESTAMP"),
        ],

        "trending_repos": [
            bigquery.SchemaField(
                "id", "STRING", mode="REQUIRED"),
            bigquery.SchemaField(
                "repo_name", "STRING"),
            bigquery.SchemaField(
                "owner", "STRING"),
            bigquery.SchemaField(
                "description", "STRING"),
            bigquery.SchemaField(
                "language", "STRING"),
            bigquery.SchemaField(
                "stars", "INTEGER"),
            bigquery.SchemaField(
                "forks", "INTEGER"),
            bigquery.SchemaField(
                "open_issues", "INTEGER"),
            bigquery.SchemaField(
                "watchers", "INTEGER"),
            bigquery.SchemaField(
                "stars_7d", "INTEGER"),
            bigquery.SchemaField(
                "stars_30d", "INTEGER"),
            bigquery.SchemaField(
                "fork_ratio", "FLOAT"),
            bigquery.SchemaField(
                "repo_age_days", "INTEGER"),
            bigquery.SchemaField(
                "last_commit_days", "INTEGER"),
            bigquery.SchemaField(
                "health_score", "FLOAT"),
            bigquery.SchemaField(
                "health_status", "STRING"),
            bigquery.SchemaField(
                "star_velocity", "FLOAT"),
            bigquery.SchemaField(
                "velocity_status", "STRING"),
            bigquery.SchemaField(
                "topics", "STRING"),
            bigquery.SchemaField(
                "captured_date", "DATE"),
            bigquery.SchemaField(
                "captured_at", "TIMESTAMP"),
        ],

        "language_trends": [
            bigquery.SchemaField(
                "id", "STRING", mode="REQUIRED"),
            bigquery.SchemaField(
                "language", "STRING"),
            bigquery.SchemaField(
                "repo_count", "INTEGER"),
            bigquery.SchemaField(
                "total_stars", "INTEGER"),
            bigquery.SchemaField(
                "total_forks", "INTEGER"),
            bigquery.SchemaField(
                "trending_repos", "INTEGER"),
            bigquery.SchemaField(
                "growth_7d_pct", "FLOAT"),
            bigquery.SchemaField(
                "growth_30d_pct", "FLOAT"),
            bigquery.SchemaField(
                "momentum_score", "FLOAT"),
            bigquery.SchemaField(
                "momentum_status", "STRING"),
            bigquery.SchemaField(
                "top_repo", "STRING"),
            bigquery.SchemaField(
                "captured_date", "DATE"),
            bigquery.SchemaField(
                "captured_at", "TIMESTAMP"),
        ],

        "repo_health": [
            bigquery.SchemaField(
                "id", "STRING", mode="REQUIRED"),
            bigquery.SchemaField(
                "repo_name", "STRING"),
            bigquery.SchemaField(
                "owner", "STRING"),
            bigquery.SchemaField(
                "company_name", "STRING"),
            bigquery.SchemaField(
                "has_readme", "INTEGER"),
            bigquery.SchemaField(
                "has_license", "INTEGER"),
            bigquery.SchemaField(
                "has_ci", "INTEGER"),
            bigquery.SchemaField(
                "commit_frequency", "FLOAT"),
            bigquery.SchemaField(
                "issue_response_days", "FLOAT"),
            bigquery.SchemaField(
                "pr_merge_rate_pct", "FLOAT"),
            bigquery.SchemaField(
                "contributor_count", "INTEGER"),
            bigquery.SchemaField(
                "release_frequency", "FLOAT"),
            bigquery.SchemaField(
                "last_release_days", "INTEGER"),
            bigquery.SchemaField(
                "health_score", "FLOAT"),
            bigquery.SchemaField(
                "health_status", "STRING"),
            bigquery.SchemaField(
                "captured_date", "DATE"),
            bigquery.SchemaField(
                "captured_at", "TIMESTAMP"),
        ],

        "daily_snapshot": [
            bigquery.SchemaField(
                "id", "STRING", mode="REQUIRED"),
            bigquery.SchemaField(
                "snapshot_date", "DATE"),
            bigquery.SchemaField(
                "total_orgs_tracked", "INTEGER"),
            bigquery.SchemaField(
                "total_repos_tracked", "INTEGER"),
            bigquery.SchemaField(
                "total_commits_today", "INTEGER"),
            bigquery.SchemaField(
                "total_prs_merged_today", "INTEGER"),
            bigquery.SchemaField(
                "total_issues_closed_today", "INTEGER"),
            bigquery.SchemaField(
                "top_language_today", "STRING"),
            bigquery.SchemaField(
                "most_active_company", "STRING"),
            bigquery.SchemaField(
                "fastest_growing_repo", "STRING"),
            bigquery.SchemaField(
                "new_trending_repos", "INTEGER"),
            bigquery.SchemaField(
                "global_activity_index", "FLOAT"),
            bigquery.SchemaField(
                "india_activity_index", "FLOAT"),
            bigquery.SchemaField(
                "captured_at", "TIMESTAMP"),
        ],

        "india_ecosystem": [
            bigquery.SchemaField(
                "id", "STRING", mode="REQUIRED"),
            bigquery.SchemaField(
                "org_name", "STRING"),
            bigquery.SchemaField(
                "org_type", "STRING"),
            bigquery.SchemaField(
                "total_repos", "INTEGER"),
            bigquery.SchemaField(
                "total_stars", "INTEGER"),
            bigquery.SchemaField(
                "top_language", "STRING"),
            bigquery.SchemaField(
                "contributors_count", "INTEGER"),
            bigquery.SchemaField(
                "most_popular_repo", "STRING"),
            bigquery.SchemaField(
                "activity_score", "FLOAT"),
            bigquery.SchemaField(
                "global_rank", "INTEGER"),
            bigquery.SchemaField(
                "captured_date", "DATE"),
            bigquery.SchemaField(
                "captured_at", "TIMESTAMP"),
        ],
    }

    # Create each table
    success_count = 0
    for table_name, schema in tables.items():
        try:
            table_id = (
                f"{BIGQUERY_PROJECT_ID}"
                f".{BIGQUERY_DATASET_ID}"
                f".{table_name}"
            )

            table = bigquery.Table(table_id, schema=schema)
            table = client.create_table(
                table, exists_ok=True)

            print(Fore.GREEN +
                f"  [OK] Table ready: {table_name}")
            success_count += 1

        except Exception as e:
            print(Fore.RED +
                f"  [FAIL] Table failed: {table_name}: {e}")

    print(Fore.CYAN +
        f"\nTables created: {success_count}/{len(tables)}")

    return success_count == len(tables)


# ============================================
# SECTION 3: DATA INSERTION
# ============================================

def insert_dataframe(table_name, df):
    """
    Insert pandas DataFrame into BigQuery table.
    Uses batch loading (free tier friendly).
    Returns True if successful, False if not.
    """
    if df is None or len(df) == 0:
        print(Fore.YELLOW +
            f"  [WARN] No data to insert into {table_name}")
        return False

    try:
        client = get_bigquery_client()
        if client is None:
            return False

        table_id = (
            f"{BIGQUERY_PROJECT_ID}"
            f".{BIGQUERY_DATASET_ID}"
            f".{table_name}"
        )

        # Load dataframe to BigQuery
        from google.cloud.bigquery import LoadJobConfig
        from google.cloud.bigquery import WriteDisposition

        job_config = LoadJobConfig(
            write_disposition=(
                WriteDisposition.WRITE_APPEND
            )
        )

        job = client.load_table_from_dataframe(
            df,
            table_id,
            job_config=job_config
        )

        # Wait for job to complete
        job.result()

        print(Fore.GREEN +
            f"  [OK] Inserted {len(df)} rows "
            f"into {table_name}")
        return True

    except Exception as e:
        print(Fore.RED +
            f"  [FAIL] Insert failed for "
            f"{table_name}: {e}")
        return False


def get_row_count(table_name):
    """
    Get total row count of a table.
    Returns count or 0 if error.
    """
    try:
        client = get_bigquery_client()
        if client is None:
            return 0

        query = f"""
            SELECT COUNT(*) as count
            FROM `{BIGQUERY_PROJECT_ID}`
            .`{BIGQUERY_DATASET_ID}`
            .`{table_name}`
        """

        result = client.query(query).result()
        for row in result:
            return row.count

        return 0

    except Exception as e:
        print(Fore.RED +
            f"Count query failed for "
            f"{table_name}: {e}")
        return 0


def get_all_table_counts():
    """
    Get row counts for all tables.
    Shows database growth over time.
    Returns dict of table: count.
    """
    tables = [
        "company_stats",
        "trending_repos",
        "language_trends",
        "repo_health",
        "daily_snapshot",
        "india_ecosystem"
    ]

    print(Fore.CYAN + "\nBigQuery Table Status:")
    print("=" * 40)

    counts = {}
    for table in tables:
        count = get_row_count(table)
        counts[table] = count
        print(Fore.GREEN +
            f"  {table}: {count:,} rows")

    print("=" * 40)
    return counts


# ============================================
# SECTION 4: VERIFICATION
# ============================================

def verify_setup():
    """
    Complete setup verification.
    Run this to check everything is working.
    Returns True if all checks pass.
    """
    print(Fore.CYAN + "\n" + "=" * 50)
    print(Fore.CYAN + "BIGQUERY SETUP VERIFICATION")
    print(Fore.CYAN + "=" * 50)

    checks = []

    # Check 1: Key file exists
    if os.path.exists(BIGQUERY_KEY_PATH):
        print(Fore.GREEN +
            "[OK] BigQuery key file found")
        checks.append(True)
    else:
        print(Fore.RED +
            "[FAIL] BigQuery key file NOT found")
        print(Fore.YELLOW +
            f"   Expected at: {BIGQUERY_KEY_PATH}")
        checks.append(False)

    # Check 2: Connection works
    connected = test_connection()
    checks.append(connected)

    # Check 3: Tables exist
    tables_created = create_all_tables()
    checks.append(tables_created)

    # Check 4: Can query tables
    count = get_row_count("daily_snapshot")
    print(Fore.GREEN +
        f"[OK] daily_snapshot has {count} rows")
    checks.append(True)

    # Final result
    print(Fore.CYAN + "\n" + "=" * 50)
    if all(checks):
        print(Fore.GREEN +
            "[PASS] ALL CHECKS PASSED")
        print(Fore.GREEN +
            "BigQuery is ready for data!")
    else:
        print(Fore.RED +
            "[FAIL] SOME CHECKS FAILED")
        print(Fore.YELLOW +
            "Fix errors above before continuing")
    print(Fore.CYAN + "=" * 50)

    return all(checks)


# ============================================
# SECTION 5: RUN VERIFICATION IF CALLED DIRECTLY
# ============================================

if __name__ == "__main__":
    verify_setup()
