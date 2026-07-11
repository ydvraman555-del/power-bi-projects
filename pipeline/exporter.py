# ============================================
# BIGQUERY DATA LOADER
# Loads all processed data into BigQuery
# ============================================

import os
import sys
import pandas as pd
from datetime import datetime, date
from colorama import Fore, Style, init

init(autoreset=True)

sys.path.append(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))

from pipeline.bigquery_handler import (
    get_bigquery_client,
    insert_dataframe,
    get_all_table_counts
)


# ============================================
# SECTION 1: DATAFRAME BUILDERS
# ============================================

def build_company_stats_df(companies):
    """
    Build DataFrame for company_stats table.
    Returns pandas DataFrame.
    """
    if not companies:
        print(Fore.YELLOW +
            "  [WARN] No company data to load")
        return None

    try:
        df = pd.DataFrame(companies)

        # Ensure correct column order
        columns = [
            "id",
            "company_name",
            "github_org",
            "category",
            "total_repos",
            "total_stars",
            "total_forks",
            "active_repos_30d",
            "total_commits_30d",
            "open_issues",
            "closed_issues_30d",
            "open_prs",
            "merged_prs_30d",
            "total_contributors",
            "top_language",
            "avg_issue_close_days",
            "newest_repo",
            "most_starred_repo",
            "activity_score",
            "activity_status",
            "engineering_maturity",
            "captured_date",
            "captured_at"
        ]

        # Add missing columns with defaults
        for col in columns:
            if col not in df.columns:
                df[col] = None

        # Remove extra columns
        df = df[columns]

        # Fix data types
        int_cols = [
            "total_repos", "total_stars",
            "total_forks", "active_repos_30d",
            "total_commits_30d", "open_issues",
            "closed_issues_30d", "open_prs",
            "merged_prs_30d", "total_contributors"
        ]
        for col in int_cols:
            df[col] = pd.to_numeric(
                df[col], errors="coerce"
            ).fillna(0).astype(int)

        float_cols = [
            "avg_issue_close_days",
            "activity_score",
            "engineering_maturity"
        ]
        for col in float_cols:
            df[col] = pd.to_numeric(
                df[col], errors="coerce"
            ).fillna(0.0).astype(float)

        # Fix date columns
        df["captured_date"] = pd.to_datetime(
            df["captured_date"]
        ).dt.date
        df["captured_at"] = pd.to_datetime(
            df["captured_at"]
        )

        # Fill string nulls
        str_cols = [
            "company_name", "github_org",
            "category", "top_language",
            "newest_repo", "most_starred_repo",
            "activity_status"
        ]
        for col in str_cols:
            df[col] = df[col].fillna(
                "Unknown"
            ).astype(str)

        print(Fore.GREEN +
            f"  [OK] Company stats DataFrame: "
            f"{len(df)} rows")
        return df

    except Exception as e:
        print(Fore.RED +
            f"  [FAIL] Company stats DF error: {e}")
        return None


def build_trending_repos_df(trending_repos):
    """
    Build DataFrame for trending_repos table.
    Returns pandas DataFrame.
    """
    if not trending_repos:
        print(Fore.YELLOW +
            "  [WARN] No trending repos to load")
        return None

    try:
        df = pd.DataFrame(trending_repos)

        columns = [
            "id",
            "repo_name",
            "owner",
            "description",
            "language",
            "stars",
            "forks",
            "open_issues",
            "watchers",
            "stars_7d",
            "stars_30d",
            "fork_ratio",
            "repo_age_days",
            "last_commit_days",
            "health_score",
            "health_status",
            "star_velocity",
            "velocity_status",
            "topics",
            "captured_date",
            "captured_at"
        ]

        for col in columns:
            if col not in df.columns:
                df[col] = None

        df = df[columns]

        # Fix data types
        int_cols = [
            "stars", "forks", "open_issues",
            "watchers", "stars_7d", "stars_30d",
            "repo_age_days", "last_commit_days"
        ]
        for col in int_cols:
            df[col] = pd.to_numeric(
                df[col], errors="coerce"
            ).fillna(0).astype(int)

        float_cols = [
            "fork_ratio", "health_score",
            "star_velocity"
        ]
        for col in float_cols:
            df[col] = pd.to_numeric(
                df[col], errors="coerce"
            ).fillna(0.0).astype(float)

        df["captured_date"] = pd.to_datetime(
            df["captured_date"]
        ).dt.date
        df["captured_at"] = pd.to_datetime(
            df["captured_at"]
        )

        str_cols = [
            "repo_name", "owner", "description",
            "language", "topics",
            "health_status", "velocity_status"
        ]
        for col in str_cols:
            df[col] = df[col].fillna(
                ""
            ).astype(str)

        print(Fore.GREEN +
            f"  [OK] Trending repos DataFrame: "
            f"{len(df)} rows")
        return df

    except Exception as e:
        print(Fore.RED +
            f"  [FAIL] Trending repos DF error: {e}")
        return None


def build_language_trends_df(languages):
    """
    Build DataFrame for language_trends table.
    Returns pandas DataFrame.
    """
    if not languages:
        print(Fore.YELLOW +
            "  [WARN] No language data to load")
        return None

    try:
        df = pd.DataFrame(languages)

        columns = [
            "id",
            "language",
            "repo_count",
            "total_stars",
            "total_forks",
            "trending_repos",
            "growth_7d_pct",
            "growth_30d_pct",
            "momentum_score",
            "momentum_status",
            "top_repo",
            "captured_date",
            "captured_at"
        ]

        for col in columns:
            if col not in df.columns:
                df[col] = None

        df = df[columns]

        int_cols = [
            "repo_count", "total_stars",
            "total_forks", "trending_repos"
        ]
        for col in int_cols:
            df[col] = pd.to_numeric(
                df[col], errors="coerce"
            ).fillna(0).astype(int)

        float_cols = [
            "growth_7d_pct", "growth_30d_pct",
            "momentum_score"
        ]
        for col in float_cols:
            df[col] = pd.to_numeric(
                df[col], errors="coerce"
            ).fillna(0.0).astype(float)

        df["captured_date"] = pd.to_datetime(
            df["captured_date"]
        ).dt.date
        df["captured_at"] = pd.to_datetime(
            df["captured_at"]
        )

        str_cols = [
            "language", "top_repo",
            "momentum_status"
        ]
        for col in str_cols:
            df[col] = df[col].fillna(
                ""
            ).astype(str)

        print(Fore.GREEN +
            f"  [OK] Language trends DataFrame: "
            f"{len(df)} rows")
        return df

    except Exception as e:
        print(Fore.RED +
            f"  [FAIL] Language trends DF error: {e}")
        return None


def build_repo_health_df(health_records):
    """
    Build DataFrame for repo_health table.
    Returns pandas DataFrame.
    """
    if not health_records:
        print(Fore.YELLOW +
            "  [WARN] No health records to load")
        return None

    try:
        df = pd.DataFrame(health_records)

        columns = [
            "id",
            "repo_name",
            "owner",
            "company_name",
            "has_readme",
            "has_license",
            "has_ci",
            "commit_frequency",
            "issue_response_days",
            "pr_merge_rate_pct",
            "contributor_count",
            "release_frequency",
            "last_release_days",
            "health_score",
            "health_status",
            "captured_date",
            "captured_at"
        ]

        for col in columns:
            if col not in df.columns:
                df[col] = None

        df = df[columns]

        int_cols = [
            "has_readme", "has_license",
            "has_ci", "contributor_count",
            "last_release_days"
        ]
        for col in int_cols:
            df[col] = pd.to_numeric(
                df[col], errors="coerce"
            ).fillna(0).astype(int)

        float_cols = [
            "commit_frequency",
            "issue_response_days",
            "pr_merge_rate_pct",
            "release_frequency",
            "health_score"
        ]
        for col in float_cols:
            df[col] = pd.to_numeric(
                df[col], errors="coerce"
            ).fillna(0.0).astype(float)

        df["captured_date"] = pd.to_datetime(
            df["captured_date"]
        ).dt.date
        df["captured_at"] = pd.to_datetime(
            df["captured_at"]
        )

        str_cols = [
            "repo_name", "owner",
            "company_name", "health_status"
        ]
        for col in str_cols:
            df[col] = df[col].fillna(
                ""
            ).astype(str)

        print(Fore.GREEN +
            f"  [OK] Repo health DataFrame: "
            f"{len(df)} rows")
        return df

    except Exception as e:
        print(Fore.RED +
            f"  [FAIL] Repo health DF error: {e}")
        return None


def build_daily_snapshot_df(snapshot):
    """
    Build DataFrame for daily_snapshot table.
    Returns pandas DataFrame.
    """
    if not snapshot:
        print(Fore.YELLOW +
            "  [WARN] No snapshot data to load")
        return None

    try:
        df = pd.DataFrame([snapshot])

        columns = [
            "id",
            "snapshot_date",
            "total_orgs_tracked",
            "total_repos_tracked",
            "total_commits_today",
            "total_prs_merged_today",
            "total_issues_closed_today",
            "top_language_today",
            "most_active_company",
            "fastest_growing_repo",
            "new_trending_repos",
            "global_activity_index",
            "india_activity_index",
            "captured_at"
        ]

        for col in columns:
            if col not in df.columns:
                df[col] = None

        df = df[columns]

        int_cols = [
            "total_orgs_tracked",
            "total_repos_tracked",
            "total_commits_today",
            "total_prs_merged_today",
            "total_issues_closed_today",
            "new_trending_repos"
        ]
        for col in int_cols:
            df[col] = pd.to_numeric(
                df[col], errors="coerce"
            ).fillna(0).astype(int)

        float_cols = [
            "global_activity_index",
            "india_activity_index"
        ]
        for col in float_cols:
            df[col] = pd.to_numeric(
                df[col], errors="coerce"
            ).fillna(0.0).astype(float)

        df["snapshot_date"] = pd.to_datetime(
            df["snapshot_date"]
        ).dt.date
        df["captured_at"] = pd.to_datetime(
            df["captured_at"]
        )

        str_cols = [
            "top_language_today",
            "most_active_company",
            "fastest_growing_repo"
        ]
        for col in str_cols:
            df[col] = df[col].fillna(
                ""
            ).astype(str)

        print(Fore.GREEN +
            f"  [OK] Daily snapshot DataFrame: "
            f"{len(df)} rows")
        return df

    except Exception as e:
        print(Fore.RED +
            f"  [FAIL] Daily snapshot DF error: {e}")
        return None


def build_india_ecosystem_df(india_data):
    """
    Build DataFrame for india_ecosystem table.
    Returns pandas DataFrame.
    """
    if not india_data:
        print(Fore.YELLOW +
            "  [WARN] No India ecosystem data")
        return None

    try:
        df = pd.DataFrame(india_data)

        columns = [
            "id",
            "org_name",
            "org_type",
            "total_repos",
            "total_stars",
            "top_language",
            "contributors_count",
            "most_popular_repo",
            "activity_score",
            "global_rank",
            "captured_date",
            "captured_at"
        ]

        for col in columns:
            if col not in df.columns:
                df[col] = None

        df = df[columns]

        int_cols = [
            "total_repos", "total_stars",
            "contributors_count", "global_rank"
        ]
        for col in int_cols:
            df[col] = pd.to_numeric(
                df[col], errors="coerce"
            ).fillna(0).astype(int)

        df["activity_score"] = pd.to_numeric(
            df["activity_score"],
            errors="coerce"
        ).fillna(0.0).astype(float)

        df["captured_date"] = pd.to_datetime(
            df["captured_date"]
        ).dt.date
        df["captured_at"] = pd.to_datetime(
            df["captured_at"]
        )

        str_cols = [
            "org_name", "org_type",
            "top_language", "most_popular_repo"
        ]
        for col in str_cols:
            df[col] = df[col].fillna(
                ""
            ).astype(str)

        print(Fore.GREEN +
            f"  [OK] India ecosystem DataFrame: "
            f"{len(df)} rows")
        return df

    except Exception as e:
        print(Fore.RED +
            f"  [FAIL] India ecosystem DF error: {e}")
        return None


# ============================================
# SECTION 2: MAIN LOAD FUNCTION
# ============================================

def load_all_to_bigquery(enriched_data):
    """
    Load all enriched data into BigQuery.
    Main function called by pipeline.
    Returns dict with load results.
    """
    print(Fore.CYAN + "\n" + "=" * 60)
    print(Fore.CYAN +
        "LOADING DATA INTO BIGQUERY")
    print(Fore.CYAN + "=" * 60)

    if enriched_data is None:
        print(Fore.RED +
            "No data to load into BigQuery!")
        return None

    results = {}

    # Load company stats
    print(Fore.CYAN +
        "\nLoading company stats...")
    df = build_company_stats_df(
        enriched_data.get("companies", []))
    if df is not None:
        success = insert_dataframe(
            "company_stats", df)
        results["company_stats"] = success

    # Load trending repos
    print(Fore.CYAN +
        "\nLoading trending repos...")
    df = build_trending_repos_df(
        enriched_data.get("trending_repos", []))
    if df is not None:
        success = insert_dataframe(
            "trending_repos", df)
        results["trending_repos"] = success

    # Load language trends
    print(Fore.CYAN +
        "\nLoading language trends...")
    df = build_language_trends_df(
        enriched_data.get("languages", []))
    if df is not None:
        success = insert_dataframe(
            "language_trends", df)
        results["language_trends"] = success

    # Load repo health
    print(Fore.CYAN +
        "\nLoading repo health...")
    df = build_repo_health_df(
        enriched_data.get("repo_health", []))
    if df is not None:
        success = insert_dataframe(
            "repo_health", df)
        results["repo_health"] = success

    # Load daily snapshot
    print(Fore.CYAN +
        "\nLoading daily snapshot...")
    df = build_daily_snapshot_df(
        enriched_data.get("daily_snapshot"))
    if df is not None:
        success = insert_dataframe(
            "daily_snapshot", df)
        results["daily_snapshot"] = success

    # Load India ecosystem
    print(Fore.CYAN +
        "\nLoading India ecosystem...")
    df = build_india_ecosystem_df(
        enriched_data.get("india_ecosystem", []))
    if df is not None:
        success = insert_dataframe(
            "india_ecosystem", df)
        results["india_ecosystem"] = success

    # Show final table counts
    print(Fore.CYAN +
        "\nFinal BigQuery table counts:")
    get_all_table_counts()

    # Summary
    successful = sum(
        1 for v in results.values() if v)
    total = len(results)

    print(Fore.CYAN + "\n" + "=" * 60)
    if successful == total:
        print(Fore.GREEN +
            f"[OK] ALL DATA LOADED SUCCESSFULLY")
        print(Fore.GREEN +
            f"   Tables updated: "
            f"{successful}/{total}")
    else:
        print(Fore.YELLOW +
            f"[WARN] PARTIAL LOAD: "
            f"{successful}/{total} tables")
    print(Fore.CYAN + "=" * 60)

    return results


if __name__ == "__main__":
    print(Fore.CYAN +
        "Exporter module loaded [OK]")
    print(Fore.GREEN +
        "All loader functions ready")
